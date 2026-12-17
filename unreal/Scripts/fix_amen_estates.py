"""amen_estates (SWARM.md job 295, label prefix amesx_, folder City/Amenities/Estates):
The Estates: infinity and swim-up pools on the mansion lots, a private beach club lagoon with
slides in the estate park. Apartment amenities (jobs 290-299), add-only.

SWARM.md job table, row 295, word for word:
"| 295 | `amen_estates` | Apartment amenities (add-only): The Estates: infinity and swim-up pools on the mansion lots, a private beach club lagoon with slides in the estate park | `amesx_` | `City/Amenities/Estates` | 193, 264 (PC order) | open |"

SWARM.md, "295 `amen_estates`", word for word:
"- **295 `amen_estates`** (`amen_estates.py`): The Estates: infinity and swim-up pools on the mansion lots, a private beach club lagoon with slides in the estate park."

Ryan (Dec 13, apartment rule at the top of SWARM.md, word for word):
"Apartments can't be normal apartments... they have to be fucking awesome to explore and have absurd
amenities like lagunas/wave pools with beaches and water parks (that the user can actually go on). all
the ridiculous amenities of the top societies in the world. And everything beautiful! LFG"

Rules that bind this job (SWARM.md "Apartment amenities (290-299)" and the hangout layer it carries):
additions only, destroy only your own prefix, Clearance, no people, no real brands, logs, self-review
passes, no final pass. Water that reads as water: the city's water material, tiled or stone pool edges,
steps and ledges you can see at the surface, sand beaches that slope into the water, wet-edge darkening.
Never water hidden inside a solid deck (the lesson of fix 264 on r3_estates.py, whose pool deck and
coping are perimeter strips round an open basin: this script does the same on every pool it builds).
Bright slide colours on steel towers with stairs to the top and a splash pool at each exit (here the
lagoon is the splash pool). Rooftop pools only on flat free roofs 15 m x 15 m found the way
city_rooftops.py finds them: this job builds none (the mansion lots are ground lots with existing
estx_ pools, and Clearance keeps this script off the houses themselves).
Rides (for job 290): for every slide, the centreline is written to
unreal/Content/Rides/<prefix><n>.json (points in cm along the middle of the water channel, flume
width, `top` and `exit` points) and an actor labelled `<prefix>ride_<n>` tagged WurkRide stands at
the top. This script writes those json files and markers at run time (their z values come from the
traced ground, so they cannot be written ahead of the run); a re-run first removes its own old
amesx_*.json files. The geometry is this job's; making it rideable is the PC's (job 290).

Where (the Estates blocks, district_plan.theme_blocks("estates"): H-K x N8-N9, eight 90 m blocks).
Which block is the estate park is worked out at run time with the same seeded assignment
r3_estates.py (job 193, as fixed by 264) uses, so this script looks for the lagoon on the same block
the park stands on; Clearance is still the authority on every footprint:
  mansion / gatehouse blocks (the gatehouse block's mansion stands behind its entry court):
    - an infinity-edge pool on the rear lawn behind the house (lot-local centre lx 350, ly -3250,
      fallbacks ly -3080 and lx -150): a raised stone terrace, water to a lowered weir lip on the
      rear edge, a dark catch gutter, a thin water sheet down the terrace face into a catch trough,
      entry steps, loungers under a parasol, topiary planters, bollards, a lit plaque.
    - a swim-up pool on the side lawn opposite the existing estx_ pool (lot-local centre lx -3200):
      open basin with stone coping and entry steps, a bar counter built into the pool edge with
      stools standing in the water, a bottle back-bar under a slatted pergola with a lit sign,
      loungers and a parasol on the far deck, a planter bed, corner bollards.
    Each pool is one checked-and-claimed footprint (all overlapping parts checked first, then the
    combined footprint claimed, per fix 263); a pool whose ground is missing, too steep (over
    OP.SLOPE_BUILD across its deck) or blocked is skipped and logged, and the next candidate tries.
  estate_park block:
    - a private beach club lagoon in one quadrant lawn (quadrants tried NE, NW, SE, SW): a stone
      plinth deck with entry steps on the park-facing edges, a sand ellipse sloping to open water
      (no coping on the beach arc facing the park centre, with a dark wet-sand band at the waterline),
      a palm island, water jets and edge lights, a steel slide tower (glass rails, canopy, lit club
      sign, switchback-style stair flights with handrails) carrying two bright flume slides (coral
      and blue) that curve down into the lagoon, a swim-up bar with stools in the water and a lit
      bottle back-bar under a pergola, a lifeguard stand, two curtained cabanas, daybeds on the sand,
      a fire-pit lounge with string lights, palm planters and a lit lagoon name sign.
  country_club block: no mansion lots and no park lagoon in this job's row, so nothing is built there
    (logged). Greens and clubhouse are jobs 193 and 284.
Every structure stands on a plinth from under the lowest sampled ground to a deck above the highest,
so nothing floats or sinks on the ungraded ring 3 land; the water surface of every pool sits above
the highest sampled ground under it, so the terrain cannot slice across it (fix 264 again). Nothing
is hidden, moved or deleted except this script's own amesx_* actors (and its own amesx_*.json ride
files) from a previous run. Existing materials only (loaded, and checked to exist, before anything
is destroyed); no new assets.

PHOTOREAL PASS 485 note: same prefix amesx_, same folder, same footprints and no rng draw added or
removed, so every seeded piece keeps its spot (the palm lean/frond draws and the planter-bed jitter
draws are still made when the real meshes are used). What the pass fixed and raised:
- Datum bugs: the lagoon wet-sand ring floated 5 cm above the sand and clear of the water edge, and
  the coping ring floated 3 cm above the deck (both now sit on what they ring, the wet band as three
  descending sand terraces to the waterline); the slide-tower landing glass had no posts or top rail
  (added, with a bottom shoe on the platform glass); the second stair flight stopped 24 cm short of
  the platform (extended to meet it, logged below); the swim-up footrail was buried inside the coping
  (now on the counter face with brackets) and its stools sat 44 cm above the water (lowered to just
  above the surface, same spots); the back-bar bottles glowed like bulbs (now teal/glass/blue glass);
  the trough under the infinity weir sheet had no floor (added) and the sheet stopped mid-face (raised
  to the rim); the planter and palm-planter lips were solid slabs hiding their soil (now hollow walls
  with a lip ring and visible soil); cabana curtains ran through their corner posts (shortened to hang
  between them, with post pads and a fascia roof); lifeguard steps gapped off the platform (pulled in);
  the two-ball topiary's stem ended short of its upper ball (extended through both balls).
  The two flume exits dropped from 30 to 19 cm local so the lip skims the lagoon surface (same plan
  spots, logged below).
- Real meshes instead of engine shapes, where the project kit has one: palms are SM_ext_palm scaled
  from its own bounds (the segmented trunk and ellipsoid fronds are the fallback), planter-bed and
  island shrubs are SM_ext_shrub, and topiary balls and beds gain SM_Lifex_LeafA/B leaf-card clusters
  over a smaller core (the ellipsoid is the fallback). Every mesh is loaded before anything is
  destroyed and falls back to the old built piece.
- Real thickness and detail: hollow planters with lips and soil, cushion-material lounger and daybed
  pads with side rails, pillows, bolsters and towels (the pale stone pads read as concrete slabs),
  a framed bollard with a glow band and cap instead of a glowing cube head, parasol ribs and hub,
  pool ladder rungs, slide flume lip rails and support base plates, cone flames over dark coals and
  charred logs instead of glowing eggs and brown soil.
- No browns, no people: the catch gutter, wet-sand band, coals and logs are dark stone/black now
  (soil remains only inside planters, under the plants); nothing here is a person.
Model: Muse Ember 1.1 Free (photoreal pass 485); the original amen_estates.py (job 295) was by
Muse Ember, so this is the same family SWARM.md asks to avoid for a pass: the runner assigned it
here, flagged in the hand-in (the same note amen_campus.py's pass 434 carries).

Run in the live editor (PC session only, after jobs 193 and 264):
    py "Scripts/amen_estates.py"
Log: amen_estates.txt next to this script. Safe to re-run.
Fix (SWARM.md job 1194 `use_existing_rides`, the "Everything works" contract of rows 1162-1196):
the rides this script builds are now tagged for the ride system. The last section of this
copy gives every WurkRide marker its `ride:<id>`, adds a typed WurkRideStation where riders
start and finish and WurkRideCar cars, and turns the centreline this script writes to
Content/Rides into a WurkRidePoint chain every 2-5 m (`i:<n>`, banked on the curves). Row 1194
has no label prefix of its own (its prefix column is "-"), so the fix works inside this
script's own prefix and puts its new actors in City/Attractions/Use/Rides. Nothing is moved,
hidden or deleted and the build above is unchanged: geometry, materials, sizes and placements
are exactly as before. Its log lands next to this copy (fix_<script>.txt).
Model: SubQ Savant 1.4.
"""
import json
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

P = "amesx_"
FOLDER = "City/Amenities/Estates"
THEME = "estates"
SOUTH = 180.0          # mansion lots face south, as in r3_estates.py (local +ly is world -y there)
RIDES_DIR = os.path.join(HERE, "..", "Content", "Rides")

# Existing materials only, first choice first (all verified under unreal/Content on this branch).
# A key with no loadable path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "white": ["/Game/City/RealBuildings/M_RBT_Render"],
    "granite": ["/Game/City/RealBuildings/M_RB_PathGranite"],
    "glass": ["/Game/City/Storefronts/M_SF_Glass", "/Game/City/RealBuildings/M_RB_Glass"],
    "black": ["/Game/City/StreetLife/M_Lifex_Black", "/Game/City/Storefronts/M_SF_BlackMetal"],
    "dark_metal": ["/Game/City/Storefronts/M_SF_BlackMetal", "/Game/City/Rooftops/M_Roof_DarkMetal"],
    "steel": ["/Game/City/StreetLife/M_Lifex_BrushedSteel", "/Game/City/RealBuildings/M_RB_LightMetal"],
    "stone": ["/Game/City/Storefronts/M_SF_Stone", "/Game/City/Plazas/M_PLZ_Stone"],
    "stone_pale": ["/Game/City/Storefronts/M_SF_PaleStone", "/Game/City/Plazas/M_PLZ_White"],
    "leaf": ["/Game/City/StreetLife/M_Lifex_LeafA", "/Game/City/Plazas/M_PLZ_LeafA"],
    "leaf2": ["/Game/City/StreetLife/M_Lifex_LeafB", "/Game/City/Plazas/M_PLZ_LeafA"],
    "bark": ["/Game/City/StreetLife/M_Lifex_Bark"],
    "planter": ["/Game/City/StreetLife/M_Lifex_PlanterStone"],
    "soil": ["/Game/City/StreetLife/M_Lifex_Soil", "/Game/City/Plazas/M_PLZ_Soil"],
    "umbrella": ["/Game/City/StreetLife/M_Lifex_UmbCream"],
    "water": ["/Game/City/Plazas/M_PLZ_Water", "/Game/Bay/M_Bay_Water"],
    "jet": ["/Game/City/Plazas/M_PLZ_Jet", "/Game/City/Plazas/M_PLZ_Water"],
    "glow": ["/Game/City/Signage/M_SGN_GlowWhite"],
    "bulb": ["/Game/City/StreetLife/M_Lifex_BulbWarm"],
    "sand": ["/Game/Bay/M_Bay_Sand", "/Game/City/Storefronts/M_SF_Sand"],
    "pool_tile": ["/Game/Bay/MI_Bay_GlassTeal"],
    "slide_red": ["/Game/City/Traffic/M_Traf_Paint_rosso"],
    "slide_blue": ["/Game/City/Traffic/M_Traf_Paint_blue"],
    "stone_dark": ["/Game/City/Plazas/M_PLZ_StoneDark", "/Game/City/Storefronts/M_SF_BlackMetal"],
    "cushion": ["/Game/City/StreetLife/M_Lifex_UmbCream", "/Game/City/Storefronts/M_SF_PaleStone"],
    "sand_wet": ["/Game/City/Plazas/M_PLZ_StoneDark", "/Game/Bay/M_Bay_Sand"],
}

# Real kit meshes for the photoreal pass, when they load (each has its built fallback, loaded before
# anything is destroyed like the materials). Every path verified under unreal/Content on this branch.
MESH = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",            # pivot at the base, height read from bounds
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",          # ~1 m strap-leaf shrub, pivot at the soil
    "leaf_a": "/Game/City/StreetLife/SM_Lifex_LeafA",      # crossed leaf cards, ~100 cm across at scale 1
    "leaf_b": "/Game/City/StreetLife/SM_Lifex_LeafB",
}
PALM_H = [950.0]        # SM_ext_palm height at scale 1, read from its bounds in load_meshes

# ================================================================== shared kit (after r3_estates.py)
LOG = []
COUNT = {}
SKIPPED = []
M = {}            # material key -> loaded existing material (load_materials)
MS = {}           # mesh key -> loaded existing static mesh (load_meshes), empty when it did not load
_TXT_N = [0]
_LGT_N = [0]
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
CONE = "/Engine/BasicShapes/Cone"

RIM = 150.0            # a plinth runs this far past its footprint on every side (cm)
PLINTH_BELOW = 100.0   # a plinth starts this far under the lowest ground, so nothing floats (cm)
LINE_KEEP = 60.0       # (kept for parity with r3_estates; used by the block-edge arithmetic below)
INNER = 6000.0         # the block's buildable square: 90 m less EDGE_KEEP each side
HALF = INNER / 2.0
EDGE = HALF + OP.EDGE_KEEP - LINE_KEEP


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A key with nothing loadable stops the run before anything
    is destroyed (RULES checklist item 8)."""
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


def load_meshes():
    """The photoreal kit meshes that exist (loaded before anything is destroyed, so a missing mesh only
    loses its upgrade, never the old build). The palm's height comes from its own bounds."""
    for key, path in MESH.items():
        if not eal.does_asset_exist(path):
            log(f"mesh {key}: {path} missing, the built fallback is used")
            continue
        sm = unreal.load_asset(path)
        if sm is None:
            log(f"mesh {key}: {path} did not load, the built fallback is used")
            continue
        MS[key] = sm
        if key == "palm":
            try:
                bb = sm.get_bounding_box()
                PALM_H[0] = max(bb.max.z - bb.min.z, 1.0)
            except Exception as e:  # noqa: BLE001
                log(f"  note: palm bounds not read ({e}); assuming {PALM_H[0]:.0f} cm")
    log(f"meshes: {len(MS)} of {len(MESH)} real kit meshes loaded ({', '.join(sorted(MS)) or 'none'})"
        + (f"; palm {PALM_H[0]:.0f} cm tall at scale 1" if "palm" in MS else ""))


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent).
    mat None keeps the mesh's own material slots (real kit meshes carry their own look)."""
    sm = unreal.load_asset(mesh) if isinstance(mesh, str) else mesh
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves an amesx_ actor to clean up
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
    for m_ in comp.get_materials():                                  # Map Check: ISM use flagged on each base material
        base = m_.get_base_material() if m_ is not None and hasattr(m_, "get_base_material") else None
        if base is None or base.get_path_name() in _flagged:
            continue
        _flagged.add(base.get_path_name())
        try:
            mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        except Exception as e:  # noqa: BLE001
            log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "warm", "water", "bulb", "lantern", "downlight", "jet", "glass")  # material keys that never cast shadows


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them.
    flush() makes one ISM actor per queue. A structure builds into its own Batch, merged only if it succeeds."""

    def __init__(self):
        self.q = {}
        self.qm = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def mesh(self, label, key, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, s=1.0, sy=None, sz=None, mk=None):
        """A real kit mesh from MS (no-op when it did not load: the caller builds the fallback then).
        mk None keeps the mesh's own material slots; a material key overrides slot 0."""
        if key not in MS:
            return
        sy = s if sy is None else sy
        sz = s if sz is None else sz
        self.qm.setdefault((label, key, mk), []).append(xform(x, y, z, yaw, pitch, roll, s, sy, sz))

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

    def seg(self, label, mk, a, b, width, thick, extend=14.0):
        """A box from world point a to world point b (3-tuples): centred between them, length along a->b
        (extended at both ends so joints stay closed), width across, thick up. Positive pitch raises the
        +x (b) end, so pitch = atan2(dz, horizontal) follows the slope either way."""
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        horiz = math.hypot(dx, dy)
        ln = math.sqrt(horiz * horiz + dz * dz)
        if ln < 1.0 or min(width, thick) < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.atan2(dz, horiz)) if horiz > 1.0 else 0.0
        self.box(label, mk, (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0, (a[2] + b[2]) / 2.0,
                 ln + extend, width, thick, yaw=yaw, pitch=pitch)

    def text(self, label, text, x, y, z, yaw, size, rgb):
        _TXT_N[0] += 1
        self.texts.append((f"{label}_{_TXT_N[0]}", text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        _LGT_N[0] += 1
        self.lights.append((f"{label}_{_LGT_N[0]}", x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        for k, ts in other.qm.items():
            self.qm.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def count(self):
        return sum(len(ts) for ts in self.q.values()) + sum(len(ts) for ts in self.qm.values())

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, M[mk], ts, shadow)
            n += len(ts)
        nm = 0
        for (label, key, mk), ts in sorted(self.qm.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] or "")):
            ism_actor(f"{label}_{key}_{mk}" if mk else f"{label}_{key}", MESH[key], M[mk] if mk else None, ts, True)
            nm += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} engine-shape pieces in {len(self.q)} actors, {nm} real-mesh pieces in "
            f"{len(self.qm)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.qm, self.texts, self.lights = {}, {}, [], []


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


def dir_of(yaw_deg):
    r = math.radians(yaw_deg)
    return math.cos(r), math.sin(r)


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (bottom and top) unless named *c."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def world3(self, lx, ly, lz):
        x, y = self.world(lx, ly)
        return (x, y, self.oz + lz)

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

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw, pitch, roll)

    def mesh(self, label, key, lx, ly, lz, yaw=0.0, pitch=0.0, roll=0.0, s=1.0, sy=None, sz=None, mk=None):
        """A real kit mesh in this frame at local height lz (its pivot datum: base for palm/shrub, centre
        for the leaf cards). No-op when the mesh did not load."""
        x, y = self.world(lx, ly)
        self.b.mesh(label, key, x, y, self.oz + lz, self.yaw + yaw, pitch, roll, s, sy, sz, mk)

    def seg(self, label, mk, p0, p1, width, thick, extend=14.0):
        """A box between local 3D points p0 and p1 (lx, ly, lz) in this frame."""
        self.b.seg(label, mk, self.world3(*p0), self.world3(*p1), width, thick, extend)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        """A frame at a local spot, turned yaw degrees more (z is a local height above this frame's oz)."""
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


# ------------------------------------------------------------------ ground, lots, signs
def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def sample_ground(clear, cx, cy, w, d, yaw=0.0, n=5):
    """(lowest, highest) ground over an n x n grid across a w x d rectangle, or None if any sample has no ground."""
    zs = []
    for i in range(n):
        for j in range(n):
            x, y = rel(cx, cy, yaw, (i / (n - 1.0) - 0.5) * w, (j / (n - 1.0) - 0.5) * d)
            z = clear.ground(x, y)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


def sign_board(b, label, text, cx, cy, cz, facing_deg, width, size, rgb=(255, 225, 180), h=40.0):
    """A dark sign board in world space at (cx, cy, cz) facing facing_deg, with a warm glow strip low on its
    face and lit text just in front of the face (never inside the board)."""
    fx, fy = dir_of(facing_deg)
    b.box(label + "_board", "dark_metal", cx, cy, cz, width, 7.0, h, yaw=facing_deg + 90.0)
    b.box(label + "_trim", "glow", cx + fx * 5.0, cy + fy * 5.0, cz - h / 2.0 + 5.0,
          width - 30.0, 3.0, 5.0, yaw=facing_deg + 90.0)
    b.text(label + "_text", text, cx + fx * 11.0, cy + fy * 11.0, cz, facing_deg, size, rgb)


def sign_in_frame(b, f, label, text, lx, ly, lz, facing_local_deg, width, size, rgb=(255, 225, 180), h=40.0):
    wx, wy = f.world(lx, ly)
    sign_board(b, label, text, wx, wy, f.oz + lz, f.yaw + facing_local_deg, width, size, rgb, h)


# ------------------------------------------------------------------ small parts (all in a Frame)
def rect_ring(f, label, mk, cx, cy, w, d, z0, z1, t):
    """Four walls round a rectangle (w x d at cx, cy), t thick, z0..z1: a hollow planter, never a solid block."""
    f.box(label, mk, cx, cy - (d - t) / 2.0, z0, z1, w, t)
    f.box(label, mk, cx, cy + (d - t) / 2.0, z0, z1, w, t)
    f.box(label, mk, cx - (w - t) / 2.0, cy, z0, z1, t, d - 2.0 * t)
    f.box(label, mk, cx + (w - t) / 2.0, cy, z0, z1, t, d - 2.0 * t)


def leaf_clump(f, lx, ly, zc, rx, ry, rz):
    """A leafy clump about 2*rx wide, centred at (lx, ly, zc): the SM_Lifex_LeafA/B crossed leaf cards when
    they load (the A/B choice and turn come from the spot, not the rng, so later pieces keep their draws),
    else a leaf ellipsoid core."""
    wx, wy = f.world(lx, ly)
    key = "leaf_a" if int(abs(wx * 3.0 + wy * 7.0)) % 2 else "leaf_b"
    if key not in MS:
        other = "leaf_b" if key == "leaf_a" else "leaf_a"
        if other in MS:
            key = other
    if key in MS:
        f.mesh("leaf_clump", key, lx, ly, zc, yaw=(wx * 5.0 + wy * 11.0) % 360.0,
               s=2.0 * rx / 100.0, sy=2.0 * ry / 100.0, sz=2.0 * rz / 100.0)
        bump("leaf clumps real")
    else:
        f.ell("leaf_clump", "leaf", lx, ly, zc, rx, ry, rz)
        bump("leaf clumps fallback")


def shrub(f, lx, ly, z0, scale=1.0):
    """One shrub on soil at (lx, ly, z0): the real SM_ext_shrub (pivot at the soil) when it loads, else a
    small leaf ellipsoid. The turn comes from the spot, not the rng."""
    if "shrub" in MS:
        wx, wy = f.world(lx, ly)
        f.mesh("shrub", "shrub", lx, ly, z0 - 2.0, yaw=(wx * 7.0 + wy * 3.0) % 360.0, s=scale)
        bump("shrubs real")
        return
    f.ell("shrub", "leaf", lx, ly, z0 + 32.0 * scale, 44.0 * scale, 44.0 * scale, 34.0 * scale)
    bump("shrubs fallback")


def topiary(f, lx, ly, z0, kind=0, size=1.0):
    """A carved stone planter (plinth slab, hollow walled body, lip ring round visible soil) with a clipped
    topiary: a ball, a cone or a two-ball stack. The foliage is a smaller leaf core under a leaf-card
    cluster when the cards load (the plain ellipsoid/cone is the fallback)."""
    s = 80.0 * size
    f.box("planter_base", "planter", lx, ly, z0 - 2.0, z0 + 12.0, s + 16.0, s + 16.0)
    rect_ring(f, "planter_body", "planter", lx, ly, s, s, z0 + 12.0, z0 + 72.0 * size, 10.0)
    rect_ring(f, "planter_lip", "planter", lx, ly, s + 12.0, s + 12.0, z0 + 72.0 * size, z0 + 82.0 * size, 12.0)
    f.box("planter_soil", "soil", lx, ly, z0 + 64.0 * size, z0 + 70.0 * size, s - 16.0, s - 16.0)
    top = z0 + 80.0 * size
    if kind == 0:
        f.ell("topiary_core", "leaf", lx, ly, top + 48.0 * size, 46.0 * size, 46.0 * size, 46.0 * size)
        leaf_clump(f, lx, ly, top + 48.0 * size, 50.0 * size, 50.0 * size, 50.0 * size)
    elif kind == 1:
        f.cone("topiary_core", "leaf", lx, ly, top - 5.0, top + 150.0 * size, 34.0 * size)
        leaf_clump(f, lx, ly, top + 28.0 * size, 32.0 * size, 32.0 * size, 34.0 * size)
        leaf_clump(f, lx, ly, top + 82.0 * size, 23.0 * size, 23.0 * size, 30.0 * size)
        leaf_clump(f, lx, ly, top + 128.0 * size, 14.0 * size, 14.0 * size, 24.0 * size)
    else:
        f.cyl("topiary_stem", "bark", lx, ly, top - 5.0, top + 102.0 * size, 3.0)
        f.ell("topiary_core", "leaf", lx, ly, top + 40.0 * size, 27.0 * size, 27.0 * size, 27.0 * size)
        leaf_clump(f, lx, ly, top + 40.0 * size, 34.0 * size, 34.0 * size, 34.0 * size)
        f.ell("topiary_core", "leaf", lx, ly, top + 115.0 * size, 20.0 * size, 20.0 * size, 20.0 * size)
        leaf_clump(f, lx, ly, top + 115.0 * size, 26.0 * size, 26.0 * size, 26.0 * size)
    bump("topiaries")


def planter_bed(f, rng, lx, ly, z0, length, width, flowers="leaf"):
    """A long low stone planter with a coping lip, soil and real shrubs (built along the frame's lx).
    The per-shrub jitter draw is unchanged, so later pieces keep their seeds."""
    f.box("bed_wall", "planter", lx, ly, z0 - 2.0, z0 + 45.0, length, width)
    for sgn in (-1.0, 1.0):
        f.box("bed_lip", "stone_pale", lx, ly + sgn * (width / 2.0 - 3.0), z0 + 45.0, z0 + 50.0, length, 7.0)
    f.box("bed_soil", "soil", lx, ly, z0 + 40.0, z0 + 44.0, length - 16.0, width - 16.0)
    n = max(2, int(length / 70.0))
    for i in range(n):
        x = lx - length / 2.0 + 35.0 + (length - 70.0) * i / max(1, n - 1)
        jy = rng.uniform(-8.0, 8.0)
        if "shrub" in MS:
            shrub(f, x, ly + jy, z0 + 44.0, scale=max(0.6, min(1.1, width / 120.0)))
        else:
            f.ell("bed_shrub", flowers, x, ly + jy, z0 + 72.0, 38.0, width * 0.36, 34.0)
    bump("planter beds")


def bollard(f, lx, ly, z0, h=90.0):
    """A low dark deck bollard: base disc, body, a warm glow band and a cap (never a glowing cube)."""
    f.cyl("bollard_base", "black", lx, ly, z0 - 2.0, z0 + 4.0, 11.0)
    f.cyl("bollard_body", "black", lx, ly, z0 + 2.0, z0 + h - 14.0, 7.5)
    f.cyl("bollard_glow", "bulb", lx, ly, z0 + h - 15.0, z0 + h - 7.0, 6.8)
    f.cyl("bollard_cap", "black", lx, ly, z0 + h - 8.0, z0 + h, 9.0)
    bump("bollards")


def lounger_set(f, rng, lx, ly, z0, yaw, umbrella=True):
    """Two pool loungers with fabric cushions (side rails, a head pillow and a folded towel) and a tilted
    four-panel parasol on steel ribs between them (r3_estates' set, same spots). The loungers face local
    +lx of their turn (`yaw` in the frame); the parasol jitter draws are unchanged."""
    for sy in (-110.0, 110.0):
        lf = f.sub(lx, ly + sy, yaw, z0)
        lf.box("lounger_frame", "steel", 0.0, 0.0, 18.0, 26.0, 170.0, 60.0)
        for sgn in (-1.0, 1.0):
            lf.box("lounger_rail", "steel", 0.0, sgn * 31.0, 16.0, 23.0, 180.0, 5.0)
        lf.box("lounger_pad", "cushion", 0.0, 0.0, 25.0, 36.0, 165.0, 56.0)
        lf.box("lounger_back", "cushion", -78.0, 0.0, 34.0, 78.0, 40.0, 56.0, pitch=28.0)
        lf.box("lounger_pillow", "umbrella", -58.0, 0.0, 36.0, 45.0, 28.0, 46.0)
        lf.box("lounger_towel", "umbrella", 42.0, 0.0, 36.0, 39.0, 66.0, 42.0)
        for dx, dy in ((-70.0, -24.0), (-70.0, 24.0), (70.0, -24.0), (70.0, 24.0)):
            lf.box("lounger_leg", "black", dx, dy, 0.0, 19.0, 4.0, 4.0)
    if umbrella:
        f.cyl("umb_pole", "steel", lx, ly, z0, z0 + 240.0, 3.0)
        f.cyl("umb_hub", "steel", lx, ly, z0 + 216.0, z0 + 238.0, 6.0)
        for k in range(4):
            a = k * 90.0 + rng.uniform(-6.0, 6.0)
            px, py = rel(lx, ly, a, 85.0, 0.0)
            uf = f.sub(px, py, yaw=a, z=z0 + 222.0)   # frame-relative height: sits on the pole at any f.oz
            uf.box("umb_panel", "umbrella", 0.0, 0.0, -1.5, 1.5, 150.0, 220.0, pitch=-14.0)
            ox, oy = rel(lx, ly, a, 158.0, 0.0)
            f.seg("umb_rib", "steel", (lx, ly, z0 + 228.0), (ox, oy, z0 + 206.0), 3.0, 3.0, extend=0.0)
        f.cyl("umb_finial", "steel", lx, ly, z0 + 244.0, z0 + 258.0, 4.0)
    bump("loungers")


def palm(f, rng, lx, ly, z0, h):
    """A poolside palm in frame f: the real SM_ext_palm mesh scaled to h above the soil when it loads,
    else a leaning segmented trunk and a crown of drooping fronds. The lean and frond draws are made
    either way, so every later rng piece keeps its seed (lean_a becomes the mesh's turn)."""
    lean_a = rng.uniform(0.0, 360.0)
    lean = h * rng.uniform(0.08, 0.16)
    fr = [rng.uniform(-9.0, 9.0) for _ in range(9)]
    if "palm" in MS:
        s = h / PALM_H[0]
        f.mesh("palm", "palm", lx, ly, z0 - 3.0, yaw=lean_a + fr[0], s=s, sz=s * (1.0 + lean / 300.0))
        bump("palms")
        return
    dx, dy = rel(0.0, 0.0, lean_a, lean, 0.0)
    steps = 5
    for i in range(steps):
        t0, t1 = i / steps, (i + 1) / steps
        r = 15.0 - 6.0 * t0
        f.cyl("palm_trunk", "bark", lx + dx * (t0 + t1) / 2.0, ly + dy * (t0 + t1) / 2.0,
              z0 - 10.0 + h * t0, z0 + h * t1 + 2.0, r)
    cx, cy, cz = lx + dx, ly + dy, z0 + h
    for k in range(9):
        a = k * 40.0 + fr[k]
        ux, uy = dir_of(a)
        f.ell("palm_frond", "leaf", cx + ux * 105.0, cy + uy * 105.0, cz + 28.0,
              125.0, 17.0, 6.0, yaw=a, pitch=-24.0)
    for a in (30.0, 160.0, 285.0):
        ux, uy = dir_of(a)
        f.ell("palm_frond", "leaf2", cx + ux * 70.0, cy + uy * 70.0, cz + 48.0,
              95.0, 14.0, 5.0, yaw=a, pitch=-8.0)
    bump("palms")


def palm_planter(f, rng, lx, ly, z0, h=560.0):
    """A hollow stone deck planter (walled body, lip ring, visible soil) with a palm."""
    rect_ring(f, "palm_planter", "planter", lx, ly, 170.0, 170.0, z0 - 2.0, z0 + 52.0, 14.0)
    rect_ring(f, "palm_planter_lip", "planter", lx, ly, 188.0, 188.0, z0 + 52.0, z0 + 62.0, 16.0)
    f.box("palm_soil", "soil", lx, ly, z0 + 54.0, z0 + 58.0, 150.0, 150.0)
    palm(f, rng, lx, ly, z0 + 58.0, h)
    bump("palm planters")


def daybed(f, lx, ly, z0, yaw):
    """A poolside daybed at (lx, ly) facing `yaw` in the frame: dark frame, a fabric cushion pad with
    side bolsters and a head pillow, a headboard with a top rail, and a white towel."""
    df = f.sub(lx, ly, yaw, z0)
    for dx in (-80.0, 80.0):
        for dy in (-42.0, 42.0):
            df.box("daybed_leg", "black", dx, dy, 0.0, 30.0, 8.0, 8.0)
    df.box("daybed_frame", "dark_metal", 0.0, 0.0, 28.0, 40.0, 200.0, 105.0)
    df.box("daybed_pad", "cushion", 5.0, 0.0, 38.0, 52.0, 195.0, 100.0)
    df.box("daybed_head", "dark_metal", -98.0, 0.0, 30.0, 105.0, 10.0, 105.0)
    df.rod("daybed_headrail", "steel", -98.0, 0.0, 103.0, 112.0, 4.0, yaw=90.0, pitch=90.0)
    for sgn in (-1.0, 1.0):
        df.rod("daybed_bolster", "cushion", -35.0, sgn * 36.0, 58.0, 120.0, 13.0, yaw=0.0, pitch=90.0)
    df.box("daybed_pillow", "umbrella", -68.0, 0.0, 52.0, 62.0, 30.0, 64.0)
    df.box("daybed_towel", "umbrella", 45.0, 0.0, 51.0, 55.0, 90.0, 60.0)
    bump("daybeds")


def cabana(f, rng, lx, ly, z0, yaw):
    """A curtained cabana in a sub-frame at (lx, ly) facing `yaw` (the open side faces the water): posts
    on stone pads, a pale roof slab with a dark drip fascia, and curtains hung between the posts (never
    through them)."""
    cf = f.sub(lx, ly, yaw, z0)
    for dx in (-105.0, 105.0):
        for dy in (-125.0, 125.0):
            cf.box("cabana_pad", "granite", dx, dy, -2.0, 5.0, 22.0, 22.0)
            cf.cyl("cabana_post", "white", dx, dy, -2.0, 255.0, 7.0)
    cf.box("cabana_beam", "white", 0.0, -125.0, 248.0, 260.0, 240.0, 12.0)
    cf.box("cabana_beam", "white", 0.0, 125.0, 248.0, 260.0, 240.0, 12.0)
    cf.box("cabana_roof", "stone_pale", 0.0, 0.0, 260.0, 274.0, 265.0, 305.0)
    for (fx, fy, sx, sy) in ((0.0, -152.0, 271.0, 6.0), (0.0, 152.0, 271.0, 6.0),
                             (-132.0, 0.0, 6.0, 305.0), (132.0, 0.0, 6.0, 305.0)):
        cf.box("cabana_fascia", "dark_metal", fx, fy, 252.0, 272.0, sx, sy)
    for k in range(7):      # back curtain as hanging folds, between the posts
        cf.box("cabana_curtain", "umbrella", -105.0 + (2.0 if k % 2 else -2.0), -96.0 + k * 32.0,
               34.0, 248.0, 7.0, 30.0)
    for sy in (-1.0, 1.0):
        for k in range(5):  # side curtains as hanging folds, clear of the corner posts
            cf.box("cabana_curtain", "umbrella", -72.0 + k * 36.0, sy * 125.0 + (2.0 if k % 2 else -2.0) * sy,
                   44.0, 248.0, 33.0, 6.0)
    daybed(cf, 0.0, 0.0, 0.0, 0.0)
    cf.cyl("cabana_lantern_wire", "black", 95.0, 0.0, 222.0, 258.0, 2.0)
    cf.cyl("cabana_lantern", "bulb", 95.0, 0.0, 200.0, 222.0, 9.0)
    bump("cabanas")


def fire_pit(f, lx, ly, z0):
    """A stone-ring fire pit: an ash disc, a dark bowl with charcoal coals and glowing embers, charred
    logs and three cone flames (no shadow casting, no brown soil)."""
    for i in range(9):
        a = i * 40.0
        x, y = rel(lx, ly, a, 88.0, 0.0)
        f.ell("fire_stone", "stone", x, y, z0 + 16.0, 30.0, 24.0, 20.0, yaw=a + 90.0)
    f.cyl("fire_ash", "stone_dark", lx, ly, z0 - 2.0, z0 + 4.0, 78.0)
    f.cyl("fire_bowl", "black", lx, ly, z0 - 2.0, z0 + 30.0, 62.0)
    f.cyl("fire_coal", "stone_dark", lx, ly, z0 + 26.0, z0 + 36.0, 52.0)
    for (ex, ey) in ((18.0, 10.0), (-22.0, 14.0), (4.0, -24.0), (-12.0, -10.0), (26.0, -16.0)):
        f.ell("fire_ember", "bulb", lx + ex, ly + ey, z0 + 38.0, 8.0, 8.0, 5.0)
    for a in (15.0, 95.0, 170.0):
        p0, p1 = rel(lx, ly, a, -36.0, 0.0), rel(lx, ly, a, 36.0, 0.0)
        f.seg("fire_log", "black", (p0[0], p0[1], z0 + 40.0), (p1[0], p1[1], z0 + 44.0), 13.0, 12.0, extend=0.0)
    f.cone("fire_flame", "bulb", lx, ly, z0 + 36.0, z0 + 84.0, 14.0)
    f.cone("fire_flame", "bulb", lx + 15.0, ly - 9.0, z0 + 36.0, z0 + 66.0, 9.0)
    f.cone("fire_flame", "bulb", lx - 16.0, ly + 11.0, z0 + 36.0, z0 + 58.0, 7.0)
    f.light("fire_light", lx, ly, z0 + 150.0, 220.0, 800.0, (255, 165, 95))
    bump("fire pits")


def on_ellipse(a, bb, t_deg, out=0.0):
    """A point on an ellipse (semi axes a, bb) at angle t_deg, pushed out along the normal by out, and the normal yaw."""
    r = math.radians(t_deg)
    x, y = a * math.cos(r), bb * math.sin(r)
    nx, ny = bb * math.cos(r), a * math.sin(r)
    nl = math.hypot(nx, ny)
    return x + nx / nl * out, y + ny / nl * out, math.degrees(math.atan2(ny, nx))


def ellipse_ring(f, label, mk, cx, cy, a, bb, z0, z1, width, n=48, arc=None):
    """A ring of straight segments along an ellipse in frame f, from z0 to z1, width cm wide. `arc`, when
    (centre_deg, half_span_deg), keeps only the segments whose midpoint angle lies within the arc (the beach
    side of the lagoon, for the wet-sand band); ellipse_ring_skip below does the opposite (the coping)."""
    pts = [(cx + a * math.cos(2.0 * math.pi * k / n), cy + bb * math.sin(2.0 * math.pi * k / n)) for k in range(n)]
    for k in range(n):
        x0, y0 = pts[k]
        x1, y1 = pts[(k + 1) % n]
        mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        if arc is not None:
            ang = math.degrees(math.atan2(my - cy, mx - cx)) % 360.0
            cen, span = arc[0] % 360.0, arc[1]
            diff = abs((ang - cen + 180.0) % 360.0 - 180.0)
            if diff > span:
                continue
        ln = math.hypot(x1 - x0, y1 - y0)
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        f.box(label, mk, mx, my, z0, z1, ln + width * 0.35, width, yaw=yaw)


def ellipse_ring_skip(f, label, mk, cx, cy, a, bb, z0, z1, width, n, skip):
    """ellipse_ring with the segments inside `skip` (centre_deg, half_span_deg) left out (the open beach arc)."""
    pts = [(cx + a * math.cos(2.0 * math.pi * k / n), cy + bb * math.sin(2.0 * math.pi * k / n)) for k in range(n)]
    for k in range(n):
        x0, y0 = pts[k]
        x1, y1 = pts[(k + 1) % n]
        mx, my = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        ang = math.degrees(math.atan2(my - cy, mx - cx)) % 360.0
        diff = abs((ang - (skip[0] % 360.0) + 180.0) % 360.0 - 180.0)
        if diff <= skip[1]:
            continue
        ln = math.hypot(x1 - x0, y1 - y0)
        yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
        f.box(label, mk, mx, my, z0, z1, ln + width * 0.35, width, yaw=yaw)


# ------------------------------------------------------------------ stairs and slides
def stairs_seg(f, p0, p1, width):
    """A straight stair flight in frame f from local point p0 (bottom, tread surface) to p1 (top), with
    horizontal treads, two stringers, handrails on both sides and balusters every third tread."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    run = math.hypot(dx, dy)
    rise = p1[2] - p0[2]
    if run < 10.0 or rise <= 0.0:
        return
    ux, uy = dx / run, dy / run
    vx, vy = -uy, ux                                # left of the way up
    yaw = math.degrees(math.atan2(uy, ux))
    n = max(2, int(round(rise / 18.0)))
    going = run / n
    for i in range(n):
        t = (i + 0.5) / n
        cx, cy = p0[0] + dx * t, p0[1] + dy * t
        top = p0[2] + rise * (i + 1) / n
        f.box("stair_tread", "steel", cx, cy, top - 6.0, top, going + 10.0, width, yaw=yaw)
        if i % 3 == 0:
            for sgn in (-1.0, 1.0):
                bx, by = cx + vx * sgn * (width / 2.0 - 5.0), cy + vy * sgn * (width / 2.0 - 5.0)
                rail_z = p0[2] + rise * t + 92.0
                f.cyl("stair_baluster", "steel", bx, by, top - 4.0, rail_z, 2.5)
    for sgn in (-1.0, 1.0):
        ox, oy = vx * sgn * (width / 2.0 - 12.0), vy * sgn * (width / 2.0 - 12.0)
        f.seg("stair_stringer", "dark_metal",
              (p0[0] + ox, p0[1] + oy, p0[2] - 30.0), (p1[0] + ox, p1[1] + oy, p1[2] - 12.0),
              9.0, 20.0, extend=6.0)
        rx, ry = vx * sgn * (width / 2.0 - 4.0), vy * sgn * (width / 2.0 - 4.0)
        f.seg("stair_rail", "steel",
              (p0[0] + rx, p0[1] + ry, p0[2] + 92.0), (p1[0] + rx, p1[1] + ry, p1[2] + 92.0), 7.0, 7.0, extend=10.0)
        f.cyl("stair_newel", "steel", p0[0] + rx, p0[1] + ry, p0[2] - 4.0, p0[2] + 96.0, 4.0)
        f.cyl("stair_newel", "steel", p1[0] + rx, p1[1] + ry, p1[2] - 4.0, p1[2] + 96.0, 4.0)
    bump("stair flights")


def slide_flume(f, p0, p1, p2, z_top, z_exit, matkey, label, nseg=23):
    """A bright water flume in frame f: a U-channel (floor plus two side walls) in short straight segments
    along a quadratic Bezier in plan, dropping from floor-centre height z_top to z_exit with a steep start
    flattening to a skimming exit. Twin steel supports stand on the deck (local z 0) under every fifth
    sample. Returns the ride centreline in world cm (middle of the water channel, 12 cm above the flume
    floor top) for the Rides json."""
    pts = []
    for i in range(nseg + 1):
        t = i / nseg
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        s = 0.75 * (1 - (1 - t) ** 2) + 0.25 * t        # steep entry, gentle exit (about 6 degrees at the lip)
        z = z_top - (z_top - z_exit) * s
        pts.append((x, y, z))
    width = 112.0
    for i in range(nseg):
        a, b = pts[i], pts[i + 1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1.0
        px, py = -dy / ln, dx / ln
        f.seg(label + "_floor", matkey, a, b, width, 12.0, extend=18.0)
        for sgn in (-1.0, 1.0):
            aa = (a[0] + px * sgn * 51.0, a[1] + py * sgn * 51.0, a[2] + 16.0)
            bb = (b[0] + px * sgn * 51.0, b[1] + py * sgn * 51.0, b[2] + 16.0)
            f.seg(label + "_wall", matkey, aa, bb, 10.0, 40.0, extend=18.0)
            la = (aa[0], aa[1], aa[2] + 22.0)
            lb = (bb[0], bb[1], bb[2] + 22.0)
            f.seg(label + "_lip", matkey, la, lb, 16.0, 5.0, extend=18.0)
    for i in range(2, nseg, 5):
        a, b = pts[max(0, i - 1)], pts[min(nseg, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1.0
        px, py = -dy / ln, dx / ln
        p = pts[i]
        tops = []
        for sgn in (-1.0, 1.0):
            tx, ty = p[0] + px * sgn * 42.0, p[1] + py * sgn * 42.0
            f.cyl(label + "_post", "steel", tx, ty, -4.0, p[2] - 4.0, 7.0)
            f.cyl(label + "_plate", "dark_metal", tx, ty, -2.0, 3.0, 14.0)
            tops.append((tx, ty, p[2] - 9.0))
        f.seg(label + "_crossbar", "steel", tops[0], tops[1], 8.0, 8.0, extend=8.0)
        bump("slide supports", 2)
    bump("slides")
    return [f.world3(x, y, z + 18.0) for (x, y, z) in pts]


# ------------------------------------------------------------------ mansion pools
def build_infinity_pool(sb, clear, rng, block, cx, cy):
    """The raised infinity-edge pool on a mansion lot's rear lawn (candidate spots in lot-frame coords,
    frame yaw SOUTH facing the entry street; local +ly runs back toward the house). One checked and
    claimed footprint per candidate; deck and coping are perimeter strips round the open basin."""
    for (lx, ly) in ((350.0, -3250.0), (350.0, -3080.0), (-150.0, -3250.0)):
        wx, wy = rel(cx, cy, SOUTH, lx, ly)
        gs = sample_ground(clear, wx, wy, 2600.0, 1750.0, SOUTH)
        if gs is None:
            log(f"skip infinity pool {block} at lx {lx:.0f} ly {ly:.0f}: no ground")
            continue
        if gs[1] - gs[0] > OP.SLOPE_BUILD * 0.5:
            log(f"skip infinity pool {block} at lx {lx:.0f} ly {ly:.0f}: ground varies {gs[1] - gs[0]:.0f} cm")
            continue
        deck_top = gs[1] + 90.0                      # a raised terrace: 90 cm above the highest lawn ground
        fx, fy = rel(cx, cy, SOUTH, lx, ly + 140.0)
        x0, x1, y0, y1 = rect_bounds(fx, fy, 2650.0, 1550.0, SOUTH)
        if not clear.is_clear(x0, x1, y0, y1, gs[0] - PLINTH_BELOW, deck_top + 320.0, margin=30.0,
                              what=f"infinity pool {block}"):
            continue
        clear.claim(x0, x1, y0, y1, gs[0] - PLINTH_BELOW, deck_top + 320.0)
        pf = Frame(sb, wx, wy, deck_top, SOUTH)
        # stone terrace plinth (rear face at ly -520, house face at ly +720), lapped by the water sheet at the rear
        pf.box("plinth", "stone", 0.0, 100.0, gs[0] - PLINTH_BELOW - deck_top, 0.0, 2500.0, 1240.0)
        # granite deck as perimeter strips on the plinth top, round the open basin (1800 x 440)
        for sy, ww in ((445.0, 450.0), (-345.0, 250.0)):                 # house strip, rear strip
            pf.box("deck", "granite", 0.0, sy, 0.0, 6.0, 2400.0, ww)
        for sx in (-1.0, 1.0):                                           # end strips
            pf.box("deck", "granite", sx * 1050.0, 0.0, 0.0, 6.0, 300.0, 440.0)
        # tiled basin floor (a visible tile ring round the water), water up to the lowered weir lip
        pf.box("pool_floor", "pool_tile", 0.0, 0.0, 5.0, 10.0, 1800.0, 440.0)
        pf.box("pool_water", "water", 0.0, -12.0, 9.0, 17.0, 1750.0, 416.0)
        # coping on the house and end sides; the rear side is the weir: lip, dark catch gutter, outer rim
        pf.box("coping", "stone_pale", 0.0, 221.0, 4.0, 30.0, 1862.0, 62.0)
        for sx in (-1.0, 1.0):
            pf.box("coping", "stone_pale", sx * 903.0, 0.0, 4.0, 30.0, 62.0, 380.0)
            for k in range(3):                                           # entry steps down into the water at one end
                if sx < 0:
                    pf.box("pool_step", "stone_pale", -840.0 + k * 60.0, 0.0, 10.0, 26.0 - k * 4.0, 60.0, 300.0)
        pf.box("weir_lip", "stone_pale", 0.0, -248.0, 4.0, 15.0, 1860.0, 60.0)
        pf.box("catch_gutter", "stone_dark", 0.0, -320.0, 4.0, 9.0, 1860.0, 70.0)
        pf.box("rear_rim", "stone_pale", 0.0, -395.0, 4.0, 26.0, 1860.0, 80.0)
        # the overflow sheet on the terrace's rear face, into a catch trough at its foot (the trough
        # channel between the plinth face and its outer wall gets a floor under the water)
        pf.box("weir_sheet", "water", 0.0, -524.0, -68.0, 24.0, 1800.0, 12.0)
        pf.box("trough_floor", "stone", 0.0, -538.0, -72.0, -63.0, 1900.0, 56.0)
        pf.box("trough_wall", "stone", 0.0, -585.0, -430.0, -38.0, 1900.0, 70.0)
        pf.box("trough_water", "water", 0.0, -535.0, -62.0, -50.0, 1840.0, 30.0)
        # ladder rails at the other end, with two rungs down into the water
        for sy in (-60.0, 60.0):
            pf.cyl("pool_rail", "steel", 838.0, sy, 10.0, 58.0, 3.0)
        pf.seg("pool_rail_top", "steel", (838.0, -60.0, 56.0), (838.0, 60.0, 56.0), 6.0, 6.0, extend=0.0)
        pf.seg("pool_rail_rung", "steel", (838.0, -60.0, 40.0), (838.0, 60.0, 40.0), 5.0, 5.0, extend=0.0)
        pf.seg("pool_rail_rung", "steel", (838.0, -60.0, 25.0), (838.0, 60.0, 25.0), 5.0, 5.0, extend=0.0)
        # loungers and parasol on the house-side deck, facing the edge; topiary planters at its corners
        lounger_set(pf, rng, 0.0, 445.0, 6.0, -90.0)
        for sx in (-1.0, 1.0):
            topiary(pf, sx * 1080.0, 560.0, 6.0, kind=0, size=0.9)
            bollard(pf, sx * 1150.0, -395.0, 6.0)
        bed = pf.sub(-1050.0, 0.0, 90.0, 6.0)
        planter_bed(bed, rng, 0.0, 0.0, 0.0, 360.0, 120.0)
        # entry steps up the house face, from the lawn to the terrace (feet buried below the lowest sampled ground)
        for (top, cly) in ((-32.0, 740.0), (-62.0, 782.0), (-86.0, 824.0)):
            pf.box("terrace_step", "stone", 0.0, cly, -430.0, top, 340.0, 46.0)
        # lit plaque beside the steps, on traced ground, facing back along the garden path (+ly local)
        swx, swy = pf.world(330.0, 760.0)
        sgz = clear.ground(swx, swy)
        if sgz is None:
            log(f"skip infinity plaque {block}: no ground")
        else:
            facing = SOUTH + 90.0
            sign_board(sb, "pool_plaque", "INFINITY EDGE", swx, swy, sgz + 62.0, facing, 220.0, 14.0, h=36.0)
            qx, qy = dir_of(facing + 90.0)              # along the board, where its posts stand
            for sgn in (-1.0, 1.0):
                sb.cyl("plaque_post", "dark_metal", swx + qx * sgn * 95.0, swy + qy * sgn * 95.0,
                       sgz + 31.0, 70.0, 4.0)
        pf.light("pool_light", 0.0, 0.0, 240.0, 380.0, 950.0, (255, 214, 170))
        bump("infinity pools")
        log(f"infinity pool {block}: raised terrace at lot lx {lx:.0f} ly {ly:.0f}, weir, gutter, sheet, trough")
        return True
    return False


def build_swimup_pool(sb, clear, rng, block, cx, cy):
    """The swim-up pool on a mansion lot's side lawn opposite the existing estx_ pool: open basin (1700 x 520,
    long axis along lot ly), a bar built into the +lx pool edge with stools in the water, a lit bottle
    back-bar under a slatted pergola, loungers on the far deck. Perimeter deck and coping strips round
    the open basin, as on the infinity pool."""
    for (lx, ly) in ((-3200.0, -200.0), (-3200.0, 1100.0), (-3000.0, -200.0)):
        wx, wy = rel(cx, cy, SOUTH, lx, ly)
        gs = sample_ground(clear, wx, wy, 1600.0, 2300.0, SOUTH)
        if gs is None:
            log(f"skip swim-up pool {block} at lx {lx:.0f} ly {ly:.0f}: no ground")
            continue
        if gs[1] - gs[0] > OP.SLOPE_BUILD * 0.5:
            log(f"skip swim-up pool {block} at lx {lx:.0f} ly {ly:.0f}: ground varies {gs[1] - gs[0]:.0f} cm")
            continue
        deck_top = gs[1] + 20.0
        fx, fy = rel(cx, cy, SOUTH, lx + 75.0, ly)
        x0, x1, y0, y1 = rect_bounds(fx, fy, 1650.0, 2300.0, SOUTH)
        if not clear.is_clear(x0, x1, y0, y1, gs[0] - PLINTH_BELOW, deck_top + 300.0, margin=30.0,
                              what=f"swim-up pool {block}"):
            continue
        clear.claim(x0, x1, y0, y1, gs[0] - PLINTH_BELOW, deck_top + 300.0)
        pf = Frame(sb, wx, wy, deck_top, SOUTH)
        pf.box("plinth", "stone", 75.0, 0.0, gs[0] - PLINTH_BELOW - deck_top, 0.0, 1470.0, 2020.0)
        # granite deck strips round the basin (520 x 1700); the bar strip on +lx is the wide one
        pf.box("deck", "granite", 535.0, 0.0, 0.0, 6.0, 550.0, 2020.0)
        pf.box("deck", "granite", -460.0, 0.0, 0.0, 6.0, 400.0, 2020.0)
        for sy in (-1.0, 1.0):
            pf.box("deck", "granite", 0.0, sy * 930.0, 0.0, 6.0, 520.0, 160.0)
        pf.box("pool_floor", "pool_tile", 0.0, 0.0, 5.0, 10.0, 520.0, 1700.0)
        pf.box("pool_water", "water", 0.0, 0.0, 10.0, 18.0, 470.0, 1650.0)
        pf.box("coping", "stone_pale", 266.0, 0.0, 4.0, 30.0, 62.0, 1712.0)
        pf.box("coping", "stone_pale", -266.0, 0.0, 4.0, 30.0, 62.0, 1712.0)
        for sy in (-1.0, 1.0):
            pf.box("coping", "stone_pale", 0.0, sy * 856.0, 4.0, 30.0, 532.0, 62.0)
        # entry steps inside the far (-ly) end, ladder rails at the near end
        for k in range(3):
            pf.box("pool_step", "stone_pale", 0.0, -800.0 + k * 60.0, 10.0, 26.0 - k * 4.5, 320.0, 60.0)
        for sx in (-60.0, 60.0):
            pf.cyl("pool_rail", "steel", sx, 815.0, 10.0, 60.0, 3.0)
        pf.seg("pool_rail_top", "steel", (-60.0, 815.0, 58.0), (60.0, 815.0, 58.0), 6.0, 6.0, extend=0.0)
        pf.seg("pool_rail_rung", "steel", (-60.0, 815.0, 42.0), (60.0, 815.0, 42.0), 5.0, 5.0, extend=0.0)
        # the swim-up bar: counter built into the pool edge, stools in the water facing it with their
        # seats just above the surface, and a footrail on the counter face (the old rail at x 262 sat
        # buried inside the coping)
        pf.box("bar_counter", "stone_pale", 330.0, 0.0, 6.0, 108.0, 110.0, 700.0)
        pf.box("bar_top", "granite", 330.0, 0.0, 108.0, 116.0, 132.0, 740.0)
        pf.seg("bar_footrail", "steel", (260.0, -330.0, 45.0), (260.0, 330.0, 45.0), 6.0, 6.0, extend=0.0)
        for sy in (-255.0, -85.0, 85.0, 255.0):
            pf.seg("bar_footrail_bracket", "steel", (260.0, sy, 45.0), (276.0, sy, 62.0), 5.0, 5.0, extend=0.0)
            pf.cyl("bar_stool_post", "steel", 195.0, sy, 10.0, 38.0, 5.0)
            pf.cyl("bar_stool_seat", "stone_pale", 195.0, sy, 38.0, 46.0, 22.0)
            pf.cyl("bar_stool_base", "steel", 195.0, sy, 10.0, 15.0, 14.0)
            bump("bar stools")
        # bottle back-bar behind the counter, under a slatted pergola, with a lit sign facing the pool
        pf.box("bar_back", "dark_metal", 645.0, 0.0, 6.0, 190.0, 14.0, 700.0)
        for zl in (95.0, 140.0):
            pf.box("bar_shelf", "steel", 622.0, 0.0, zl, zl + 7.0, 48.0, 640.0)
            for k in range(7):
                by = -270.0 + k * 90.0
                pf.cyl("bar_bottle", ("pool_tile", "glass", "slide_blue")[k % 3], 620.0, by, zl + 7.0, zl + 29.0, 5.0)
                bump("bar bottles")
        for sy in (-430.0, 430.0):
            for sx in (330.0, 700.0):
                pf.cyl("perg_post", "dark_metal", sx, sy, 6.0, 245.0, 6.0)
        for sx in (330.0, 700.0):
            pf.box("perg_beam", "dark_metal", sx, 0.0, 240.0, 252.0, 14.0, 920.0)
        for k in range(11):
            by = -430.0 + k * 86.0
            pf.box("perg_slat", "dark_metal", 515.0, by, 252.0, 260.0, 480.0, 10.0)
        sign_in_frame(sb, pf, "swimup_sign", "SWIM-UP BAR", 330.0, 0.0, 221.0, 180.0, 300.0, 18.0, h=38.0)
        # loungers on the far deck facing the bar across the water, a planter bed behind them
        lounger_set(pf, rng, -460.0, 0.0, 6.0, 0.0)
        bed = pf.sub(-460.0, 620.0, 90.0, 6.0)
        planter_bed(bed, rng, 0.0, 0.0, 0.0, 700.0, 130.0)
        for sy in (-950.0, 950.0):
            bollard(pf, 700.0, sy, 6.0)
        pf.light("pool_light", 0.0, 0.0, 260.0, 400.0, 1000.0, (255, 214, 170))
        bump("swim-up pools")
        log(f"swim-up pool {block}: at lot lx {lx:.0f} ly {ly:.0f}, bar and pergola on the +lx edge")
        return True
    return False


# ------------------------------------------------------------------ the lagoon (estate park)
def lagoon_tower(f, rng, sx, sy):
    """The steel slide tower on the lagoon's east deck edge (local coords, deck top = local 0): platform at
    620 with glass rails and a canopy, two switchback stair flights up the south edge, and the two flumes
    (coral straight-curving west, blue curving south-west) into the lagoon. Returns the two ride centrelines
    in world cm."""
    # platform posts and braces
    for (px, py) in ((700.0, -40.0), (1120.0, -40.0), (700.0, 440.0), (1120.0, 440.0)):
        f.cyl("tower_post", "steel", px, py, -5.0, 600.0, 9.0)
    f.seg("tower_brace", "dark_metal", (1120.0, -40.0, 70.0), (1120.0, 440.0, 530.0), 8.0, 8.0, extend=0.0)
    f.seg("tower_brace", "dark_metal", (1120.0, 440.0, 70.0), (1120.0, -40.0, 530.0), 8.0, 8.0, extend=0.0)
    f.seg("tower_brace", "dark_metal", (700.0, -40.0, 70.0), (1120.0, -40.0, 530.0), 8.0, 8.0, extend=0.0)
    f.seg("tower_brace", "dark_metal", (700.0, 440.0, 530.0), (1120.0, 440.0, 70.0), 8.0, 8.0, extend=0.0)
    # platform deck with a dark fascia on the west (lagoon) face
    f.box("tower_deck", "granite", 910.0, 200.0, 600.0, 620.0, 540.0, 600.0)
    f.box("tower_fascia", "dark_metal", 636.0, 200.0, 592.0, 620.0, 8.0, 600.0)
    # canopy: posts, a white roof slab with dark slats, and the lit club sign on its west face
    for (px, py) in ((680.0, -60.0), (1140.0, -60.0), (680.0, 460.0), (1140.0, 460.0)):
        f.cyl("canopy_post", "steel", px, py, 620.0, 855.0, 6.0)
    f.box("tower_roof", "white", 910.0, 200.0, 855.0, 872.0, 640.0, 700.0)
    for k in range(5):
        f.box("tower_roof_slat", "dark_metal", 910.0, -80.0 + k * 140.0, 872.0, 882.0, 640.0, 24.0)
    sign_in_frame(f.b, f, "lagoon_sign_tower", "AZURE LAGOON CLUB", 588.0, 200.0, 838.0, 180.0, 560.0, 26.0, h=46.0)
    f.light("tower_light", 910.0, 200.0, 790.0, 650.0, 1600.0, (255, 220, 180))
    # glass rails round the platform (100 cm), with gaps where the slides leave and the stair arrives
    panels = [      # (centre lx, centre ly, size lx, size ly)
        (1178.0, 200.0, 3.0, 600.0),        # east, full
        (910.0, 498.0, 540.0, 3.0),         # north, full
        (707.0, -98.0, 135.0, 3.0),         # south-west of the stair gap
        (1082.0, -98.0, 195.0, 3.0),        # south-east of the stair gap
        (641.0, -52.0, 3.0, 95.0),          # west: below the blue slide gap (y -5..115)
        (641.0, 217.0, 3.0, 205.0),         # west: between the slide gaps (115..320, gap 320..440 for coral)
        (641.0, 470.0, 3.0, 60.0),          # west: above the coral gap
    ]
    for (px, py, pw, pd) in panels:
        f.box("rail_glass", "glass", px, py, 618.0, 722.0, pw, pd)
        f.box("rail_shoe", "steel", px, py, 618.0, 632.0, pw + 5.0, pd + 5.0)
        f.box("rail_top", "steel", px, py, 722.0, 731.0, pw + 5.0, pd + 5.0)
    bump("glass rails", len(panels))
    # stairs: flight 1 eastbound along the south deck edge, a landing, flight 2 northbound to the platform
    # (flight 2 now runs its top tread into the platform's south face at deck level, instead of stopping
    # 24 cm short of it; same plan line, logged in the pass note)
    stairs_seg(f, (-300.0, -850.0, 2.0), (680.0, -850.0, 312.0), 210.0)
    f.box("stair_landing", "granite", 930.0, -795.0, 296.0, 312.0, 500.0, 310.0)
    for (px, py) in ((720.0, -920.0), (1140.0, -920.0), (1140.0, -670.0), (720.0, -670.0)):
        f.cyl("landing_post", "steel", px, py, -5.0, 296.0, 7.0)
    f.box("landing_rail", "glass", 930.0, -948.0, 314.0, 412.0, 500.0, 3.0)
    f.box("landing_rail", "glass", 1178.0, -795.0, 314.0, 412.0, 3.0, 310.0)
    f.box("landing_rail_top", "steel", 930.0, -948.0, 412.0, 420.0, 508.0, 9.0)
    f.box("landing_rail_top", "steel", 1178.0, -795.0, 412.0, 420.0, 9.0, 318.0)
    f.box("landing_rail_shoe", "steel", 930.0, -948.0, 311.0, 320.0, 508.0, 9.0)
    f.box("landing_rail_shoe", "steel", 1178.0, -795.0, 311.0, 320.0, 9.0, 318.0)
    for (px, py) in ((685.0, -945.0), (1175.0, -945.0), (1175.0, -645.0)):
        f.cyl("landing_rail_post", "steel", px, py, 312.0, 418.0, 4.0)
    stairs_seg(f, (880.0, -790.0, 312.0), (880.0, -92.0, 620.0), 210.0)
    # the two flumes: coral westward over the water, blue curving south-west into it (exits lowered so
    # the lip skims the surface instead of ending 16 cm above it; same plan spots)
    ride1 = slide_flume(f, (635.0, 380.0), (80.0, 470.0), (-560.0, 90.0), 612.0, 19.0, "slide_red", "slide1")
    ride2 = slide_flume(f, (635.0, 60.0), (330.0, -520.0), (-180.0, -430.0), 612.0, 19.0, "slide_blue", "slide2")
    return [ride1, ride2]


def lagoon_bar(f, rng):
    """The lagoon's swim-up bar on the north sand edge: counter, stools in the water, a lit bottle back-bar
    under a slatted pergola."""
    f.box("bar_counter", "stone_pale", -100.0, 600.0, 6.0, 108.0, 660.0, 105.0)
    f.box("bar_top", "granite", -100.0, 600.0, 108.0, 116.0, 700.0, 125.0)
    f.box("bar_back", "dark_metal", -100.0, 703.0, 6.0, 150.0, 520.0, 28.0)
    for zl in (118.0, 150.0):
        f.box("bar_shelf", "steel", -100.0, 685.0, zl, zl + 7.0, 480.0, 34.0)
        for k in range(7):
            bx = -315.0 + k * 72.0
            f.cyl("bar_bottle", ("pool_tile", "glass", "slide_blue")[k % 3], bx, 683.0, zl + 7.0, zl + 29.0, 5.0)
            bump("bar bottles")
    for (px, py) in ((-400.0, 585.0), (200.0, 585.0), (-400.0, 700.0), (200.0, 700.0)):
        f.cyl("bar_perg_post", "dark_metal", px, py, 0.0, 238.0, 6.0)
    for py in (585.0, 700.0):
        f.box("bar_perg_beam", "dark_metal", -100.0, py, 232.0, 244.0, 640.0, 14.0)
    for k in range(7):
        bx = -370.0 + k * 90.0
        f.box("bar_perg_slat", "dark_metal", bx, 642.0, 244.0, 252.0, 14.0, 170.0)
    sign_in_frame(f.b, f, "lagoon_bar_sign", "SWIM-UP BAR", -100.0, 585.0, 215.0, -90.0, 420.0, 20.0, h=38.0)
    for bx in (-340.0, -160.0, 20.0, 180.0):
        f.cyl("bar_stool_post", "steel", bx, 455.0, 6.0, 38.0, 5.0)
        f.cyl("bar_stool_seat", "stone_pale", bx, 455.0, 38.0, 46.0, 21.0)
        f.cyl("bar_stool_base", "steel", bx, 455.0, 6.0, 11.0, 13.0)
        bump("bar stools")
    f.seg("bar_footrail", "steel", (-400.0, 510.0, 30.0), (200.0, 510.0, 30.0), 6.0, 6.0, extend=0.0)
    for bx in (-340.0, -160.0, 20.0, 180.0):
        f.seg("bar_footrail_bracket", "steel", (bx, 512.0, 30.0), (bx, 548.0, 62.0), 5.0, 5.0, extend=0.0)
    f.light("bar_light", -100.0, 650.0, 260.0, 500.0, 1100.0, (255, 210, 160))


def lagoon_lifeguard(f, rng):
    """A lifeguard stand on the north-west sand at (-650, 520), facing the lagoon centre."""
    yaw = math.degrees(math.atan2(-520.0, 650.0))
    gf = f.sub(-650.0, 520.0, yaw, 6.0)
    for dx in (-55.0, 55.0):
        for dy in (-55.0, 55.0):
            gf.seg("guard_leg", "white", (dx, dy, -8.0), (dx * 0.72, dy * 0.72, 180.0), 9.0, 9.0, extend=0.0)
    for sy in (-52.0, 52.0):
        gf.seg("guard_brace", "white", (-50.0, sy, 62.0), (50.0, sy, 62.0), 6.0, 6.0, extend=0.0)
    gf.box("guard_platform", "white", 0.0, 0.0, 178.0, 192.0, 150.0, 150.0)
    for (cx, top) in ((-90.0, 140.0), (-120.0, 96.0), (-150.0, 52.0)):
        gf.box("guard_step", "stone_pale", cx, 0.0, -6.0, top, 34.0, 90.0)
    gf.box("guard_seat", "stone_pale", -12.0, 0.0, 192.0, 206.0, 95.0, 95.0)
    gf.box("guard_back", "stone_pale", -52.0, 0.0, 192.0, 252.0, 10.0, 95.0)
    for dx in (-62.0, 62.0):
        for dy in (-62.0, 62.0):
            gf.cyl("guard_roofpost", "white", dx, dy, 192.0, 300.0, 4.0)
    gf.box("guard_roof", "umbrella", 0.0, 0.0, 298.0, 310.0, 190.0, 190.0)
    for (fx, fy, sx, sy) in ((0.0, -96.0, 194.0, 5.0), (0.0, 96.0, 194.0, 5.0),
                             (-96.0, 0.0, 5.0, 194.0), (96.0, 0.0, 5.0, 194.0)):
        gf.box("guard_roof_trim", "dark_metal", fx, fy, 297.0, 305.0, sx, sy)
    gf.box("guard_board", "white", 80.0, 0.0, 45.0, 175.0, 6.0, 40.0)
    gf.box("guard_board_stripe", "slide_red", 84.0, 0.0, 125.0, 149.0, 4.0, 42.0)
    gf.box("guard_sign", "dark_metal", 80.0, 0.0, 168.0, 192.0, 4.0, 120.0)
    gf.text("guard_sign_text", "LIFEGUARD", 88.0, 0.0, 180.0, 11.0, (255, 225, 180), yaw=0.0)
    gf.light("guard_light", 0.0, 0.0, 280.0, 300.0, 900.0, (255, 220, 180))
    bump("lifeguard stands")


def build_lagoon(sb, clear, rng, block, cx, cy):
    """The private beach club lagoon in one quadrant lawn of the estate park block. Quadrants are tried in
    order NE, NW, SE, SW; the whole lagoon (deck, tower, slides) is one checked and claimed footprint."""
    for (sx, sy) in ((1.0, 1.0), (-1.0, 1.0), (1.0, -1.0), (-1.0, -1.0)):
        ccx, ccy = cx + sx * 2950.0, cy + sy * 2850.0
        gs = sample_ground(clear, ccx, ccy, 2900.0, 2300.0, 0.0)
        tag = f"lagoon {block} quadrant {('N' if sy > 0 else 'S') + ('E' if sx > 0 else 'W')}"
        if gs is None:
            log(f"skip {tag}: no ground")
            continue
        if gs[1] - gs[0] > 250.0:
            log(f"skip {tag}: ground varies {gs[1] - gs[0]:.0f} cm across the deck")
            continue
        deck_top = gs[1] + 20.0
        x0, x1, y0, y1 = rect_bounds(ccx, ccy, 2950.0, 2350.0, 0.0)
        if not clear.is_clear(x0, x1, y0, y1, gs[0] - PLINTH_BELOW, deck_top + 1250.0, margin=30.0, what=tag):
            continue
        clear.claim(x0, x1, y0, y1, gs[0] - PLINTH_BELOW, deck_top + 1250.0)
        f = Frame(sb, ccx, ccy, deck_top, 0.0)
        phi0 = math.degrees(math.atan2(-sy, -sx))       # toward the park centre (the beach side)
        # plinth and granite deck slab (top at local 0), dark edge trim round the slab
        f.box("plinth", "stone", 0.0, 0.0, gs[0] - PLINTH_BELOW - deck_top, -6.0, 2400.0, 1900.0)
        f.box("deck", "granite", 0.0, 0.0, -6.0, 0.0, 2400.0, 1900.0)
        for (ex, ey, ew, ed) in ((1185.0, 0.0, 30.0, 1900.0), (-1185.0, 0.0, 30.0, 1900.0),
                                 (0.0, 935.0, 2400.0, 30.0), (0.0, -935.0, 2400.0, 30.0)):
            f.box("deck_trim", "dark_metal", ex, ey, 0.0, 4.0, ew, ed)
        # sand beach from the deck into open water: a tiled basin margin round the water, three sand
        # terraces stepping down the beach arc to a dark wet-sand band at the waterline (all sitting on
        # the sand disc; the old wet ring floated 5 cm above it and clear of the water edge), and no
        # coping on the beach arc
        f.cyl("lagoon_sand", "sand", 0.0, 0.0, -2.0, 6.0, 1050.0, 760.0)
        f.cyl("lagoon_tile", "pool_tile", 0.0, 0.0, 4.0, 7.0, 848.0, 600.0)
        f.cyl("lagoon_water", "water", 0.0, 0.0, 6.0, 11.0, 800.0, 550.0)
        ellipse_ring_skip(f, "lagoon_coping", "stone_pale", 0.0, 0.0, 1075.0, 785.0, -1.0, 13.0, 36.0, 56,
                          (phi0, 52.0))
        ellipse_ring(f, "beach_terrace", "sand", 0.0, 0.0, 965.0, 695.0, 6.0, 10.0, 58.0, n=56, arc=(phi0, 52.0))
        ellipse_ring(f, "beach_terrace", "sand", 0.0, 0.0, 895.0, 643.0, 6.0, 8.5, 54.0, n=56, arc=(phi0, 52.0))
        ellipse_ring(f, "wet_sand", "sand_wet", 0.0, 0.0, 838.0, 600.0, 6.0, 8.0, 50.0, n=56, arc=(phi0, 52.0))
        # entry steps down the two park-facing edges of the deck (buried feet, so they never float)
        for (tops, axis) in (((-60.0, -130.0, -200.0), 0), ((-60.0, -130.0, -200.0), 1)):
            for k, top in enumerate(tops):
                off = sx * (1230.0 + k * 60.0) if axis == 0 else sy * (980.0 + k * 60.0)
                bx = -off if axis == 0 else 0.0
                by = 0.0 if axis == 0 else -off
                if axis == 0:
                    f.box("deck_step", "stone", bx, by, -340.0, top, 60.0, 700.0)
                else:
                    f.box("deck_step", "stone", bx, by, -340.0, top, 700.0, 60.0)
        # palm island in the water, clear of both slide exits
        f.cyl("island_sand", "sand", -450.0, -260.0, 10.0, 30.0, 320.0, 220.0)
        ellipse_ring(f, "island_edge", "stone_pale", -450.0, -260.0, 335.0, 235.0, 26.0, 34.0, 20.0, n=28)
        palm(f, rng, -520.0, -300.0, 30.0, rng.uniform(520.0, 640.0))
        palm(f, rng, -380.0, -205.0, 30.0, rng.uniform(440.0, 540.0))
        for (ix, iy) in ((-600.0, -180.0), (-320.0, -340.0), (-455.0, -120.0)):
            shrub(f, ix, iy, 30.0, scale=1.0)
        # water jets and edge glow discs
        for t in (20.0, 110.0, 200.0, 265.0, 330.0):
            jx, jy, _ = on_ellipse(500.0, 340.0, t)
            f.cone("lagoon_jet", "jet", jx, jy, 9.0, 9.0 + rng.uniform(38.0, 62.0), 5.0)
            bump("water jets")
        for k in range(10):
            gx2, gy2, _ = on_ellipse(762.0, 518.0, k * 36.0 + 18.0)
            f.cyl("lagoon_glow", "glow", gx2, gy2, 9.0, 11.5, 9.0)
        # tower, stairs and slides (the rides come back for the Rides json and markers)
        rides = lagoon_tower(f, rng, sx, sy)
        lagoon_bar(f, rng)
        lagoon_lifeguard(f, rng)
        # cabanas facing the park centre from the west deck corners of the lagoon's local frame;
        # their open sides face the water
        cabana(f, rng, -1020.0, 720.0, 0.0, math.degrees(math.atan2(-720.0, 1020.0)))
        cabana(f, rng, -1020.0, -720.0, 0.0, math.degrees(math.atan2(720.0, 1020.0)))
        # daybeds on the south-west sand, facing the water; a parasol between them
        daybed(f, -650.0, -560.0, 6.0, 40.0)
        daybed(f, -450.0, -640.0, 6.0, 55.0)
        f.cyl("umb_pole", "steel", -550.0, -600.0, 6.0, 246.0, 3.0)
        f.cone("umb_canopy", "umbrella", -550.0, -600.0, 205.0, 252.0, 128.0)
        bump("umbrellas")
        # fire-pit lounge on the west deck with string lights
        fire_pit(f, -1000.0, 0.0, 0.0)
        for sgn in (-1.0, 1.0):
            f.box("lounge_seat", "stone_pale", -1000.0, sgn * 200.0, -2.0, 46.0, 210.0, 58.0)
            f.box("lounge_back", "stone_pale", -1000.0, sgn * 236.0, -2.0, 92.0, 210.0, 14.0)
            f.box("lounge_cushion", "pool_tile", -1000.0, sgn * 200.0, 44.0, 52.0, 190.0, 50.0)
        for (px, py) in ((-1140.0, -260.0), (-860.0, -260.0), (-1140.0, 260.0), (-860.0, 260.0)):
            f.cyl("string_pole", "dark_metal", px, py, 0.0, 320.0, 5.0)
            f.cyl("string_base", "dark_metal", px, py, -2.0, 10.0, 16.0)
            bump("string poles")
        corners = [(-1140.0, -260.0), (-860.0, -260.0), (-860.0, 260.0), (-1140.0, 260.0)]
        for i in range(4):
            ax, ay = corners[i]
            bx2, by2 = corners[(i + 1) % 4]
            span = math.hypot(bx2 - ax, by2 - ay)
            sag = min(36.0, span * 0.05)
            prev = None
            for k in range(5):
                t = k / 4.0
                pt = (ax + (bx2 - ax) * t, ay + (by2 - ay) * t, 312.0 - sag * math.sin(math.pi * t))
                if prev is not None:
                    f.seg("string_wire", "black", prev, pt, 3.0, 3.0, extend=0.0)
                    bump("string wires")
                if k in (1, 2, 3):
                    f.ell("string_bulb", "bulb", pt[0], pt[1], pt[2] - 8.0, 7.0, 7.0, 9.0)
                    bump("string bulbs")
                prev = pt
        # palm planters on the north deck strip and the north-east corner
        palm_planter(f, rng, -300.0, 855.0, 0.0, rng.uniform(500.0, 620.0))
        palm_planter(f, rng, 1110.0, 855.0, 0.0, rng.uniform(520.0, 640.0))
        # (no name sign on the deck itself: the lit AZURE LAGOON CLUB sign on the tower canopy faces
        # the whole lagoon, and a deck sign at the inner corner would stand in the cabana there)
        f.light("lagoon_light", -200.0, 0.0, 350.0, 550.0, 1700.0, (255, 220, 180))
        bump("lagoons")
        log(f"{tag}: beach club lagoon at world {ccx:.0f}, {ccy:.0f} (deck top z {deck_top:.0f}), "
            f"two slides into the water, swim-up bar, cabanas, lifeguard stand")
        return True, rides
    return False, []


# ------------------------------------------------------------------ uses per block (r3_estates' assignment)
def block_inner(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def assign_uses(blocks, centre):
    """Whole blocks per use from THEMES (each use with a share above zero gets one at least; the rest by largest
    remainder), placed by a fixed seed so a re-run gives the same district. The club is forced onto the block
    nearest the district centre, the gatehouse onto the N8 block nearest the centre's x. Identical to
    r3_estates.assign_uses, so the estate park block found here is the one job 193 built the park on."""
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
    out = dict(zip(sorted(blocks, key=OP.seed), uses))
    club = min(blocks, key=lambda bl: math.hypot(block_inner(bl)[0] - centre[0],
                                                 block_inner(bl)[1] - centre[1]))
    if out.get(club) != "country_club":
        other = next(bl for bl in out if out[bl] == "country_club")
        out[club], out[other] = "country_club", out[club]
    n8 = [bl for bl in blocks if bl.endswith("-N8")]
    gate = min(n8, key=lambda bl: abs(block_inner(bl)[0] - centre[0]))
    if out.get(gate) != "gatehouse" and gate != club:
        other = next(bl for bl in out if out[bl] == "gatehouse")
        out[gate], out[other] = "gatehouse", out[gate]
    return out, counts


# ------------------------------------------------------------------ rides (job 290 handover)
def clean_old_rides():
    """Remove this job's own ride json files from a previous run (filesystem files with our prefix only)."""
    try:
        if not os.path.isdir(RIDES_DIR):
            return
        gone = [fn for fn in sorted(os.listdir(RIDES_DIR)) if fn.startswith(P) and fn.endswith(".json")]
        for fn in gone:
            os.remove(os.path.join(RIDES_DIR, fn))
        if gone:
            log(f"removed {len(gone)} old ride json files: {', '.join(gone)}")
    except Exception as e:  # noqa: BLE001
        log(f"note: could not clean old ride json files: {e}")


def ride_marker(idx, top, block, name):
    """The WurkRide marker actor at a slide's top point."""
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(float(top[0]), float(top[1]), float(top[2])))
    a.set_actor_label(P + f"ride_{idx}")
    a.set_folder_path(FOLDER)
    try:
        a.set_editor_property("tags", [unreal.Name("WurkRide")])
    except Exception as e:  # noqa: BLE001
        log(f"note: WurkRide tag not set on {P}ride_{idx} ({name}): {e}")
    bump("ride markers")
    return a


def write_rides(rides):
    """Write one Rides json per slide and place its marker. `rides` is a list of (block, name, points)."""
    if not rides:
        log("rides: no slides built, no Rides json written")
        return
    os.makedirs(RIDES_DIR, exist_ok=True)
    for i, (block, name, points) in enumerate(rides, start=1):
        pts = [[round(float(v), 1) for v in pt] for pt in points]
        data = {
            "prefix": P,
            "index": i,
            "name": name,
            "type": "slide",
            "block": block,
            "width": 112.0,
            "width_note": "flume channel width in cm; points are the middle of the water channel",
            "points": pts,
            "top": pts[0],
            "exit": pts[-1],
            "splash": "the lagoon water at the exit point",
        }
        path = os.path.join(RIDES_DIR, f"{P}{i}.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=1)
        ride_marker(i, points[0], block, name)
        log(f"ride {P}{i}.json: '{name}' on {block}, {len(pts)} points, top {[round(v) for v in pts[0]]}, "
            f"exit {[round(v) for v in pts[-1]]}")


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    load_meshes()               # likewise: a missing real mesh only loses its upgrade, never the old build
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    clean_old_rides()

    blocks = DP.theme_blocks(THEME)
    centre = DP.DISTRICTS[THEME]["centre"]
    uses, counts = assign_uses(blocks, centre)
    log("theme counts: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    log("uses (same assignment as r3_estates): " + ", ".join(f"{bl}={uses[bl]}" for bl in sorted(blocks, key=OP.seed)))
    clear = CC.Clearance(own_prefix=P, log=log)
    rides = []
    batch = Batch()
    for block in sorted(blocks, key=OP.seed):
        use = uses[block]
        cx, cy = block_inner(block)
        rng = random.Random(OP.seed("amesx-" + block))
        local = Batch()
        built = False
        notes = []
        try:
            if use in ("mansion", "gatehouse"):
                # each pool is its own structure: a failure in one must not discard the other
                for builder, what in ((build_infinity_pool, "infinity pool"),
                                      (build_swimup_pool, "swim-up pool")):
                    sub = Batch()
                    try:
                        ok = builder(sub, clear, rng, block, cx, cy)
                    except Exception as e:  # noqa: BLE001
                        log(f"FAILED {what} on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
                        SKIPPED.append(f"{what} {block} (error)")
                        continue
                    if ok:
                        local.merge(sub)
                        built = True
                        notes.append(what)
            elif use == "estate_park":
                sub = Batch()
                ok, lagoon_rides = build_lagoon(sub, clear, rng, block, cx, cy)
                if ok:
                    local.merge(sub)
                    built = True
                    notes.append("beach club lagoon with 2 slides")
                    for j, pts in enumerate(lagoon_rides):
                        rides.append((block, f"AZURE LAGOON CLUB slide {j + 1}", pts))
            elif use == "country_club":
                log(f"skip {block}: country_club block, no mansion lots or park lagoon in job 295 (logged, nothing built)")
            else:
                log(f"skip {block}: use {use} has no amen_estates work (logged, nothing built)")
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on {block} ({use}), nothing from it kept: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{use} {block} (error)")
            continue
        if built:
            batch.merge(local)
            log(f"{block} ({use}): built {', '.join(notes)}")
        else:
            if use not in ("country_club",):
                SKIPPED.append(f"{use} {block} (nothing fitted)")
    batch.flush()
    write_rides(rides)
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


# ======================================================================================
# use_existing_rides (SWARM.md job 1194): finish this script's rides to the
# "Everything works" contract (SWARM.md rows 1162-1196).
#
# The build above is unchanged and keeps every WurkRide marker it always made. This last
# step gives each ride the contract's tags so the ride system can run it: `ride:<id>` on
# every ride actor, a typed WurkRideStation where riders start and finish, WurkRideCar
# cars, and a WurkRidePoint chain every 2-5 m along the centreline this script wrote to
# Content/Rides (<prefix>trk_<ride>_<0000>, tag `i:<n>`, banked on the curves). Row 1194
# has no prefix of its own, so the new actors keep this script's own prefix and live in
# City/Attractions/Use/Rides. Nothing is moved, hidden or deleted.
# ======================================================================================

def _urf_ride_contract():
    """Tag this script's rides to the contract, reading the Rides json this run wrote."""
    import json
    import math
    import re

    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    use_folder = "City/Attractions/Use/Rides"
    rdir = os.path.normpath(os.path.join(HERE, "..", "Content", "Rides")) if HERE else None
    stem = P.rstrip("_")

    def _clean(p):
        try:
            if p is None or len(p) < 3:
                return None
            return [float(p[0]), float(p[1]), float(p[2])]
        except Exception:  # noqa: BLE001
            return None

    def _ride_points(js):
        pts = []
        for p in js.get("points") or []:
            v = _clean(p)
            if v is not None:
                pts.append(v)
        if len(pts) < 2:
            pts = [v for v in (_clean(js.get("top")), _clean(js.get("exit"))) if v is not None]
        return pts

    def _merge(a, extra):
        try:
            cur = [str(t) for t in a.tags]
        except Exception:  # noqa: BLE001
            cur = []
        tags = cur + [t for t in extra if t not in cur]
        try:
            a.set_editor_property("tags", [unreal.Name(t) for t in tags])
        except Exception as ex:  # noqa: BLE001
            log("  contract: tags not set on %s (%s)" % (a.get_actor_label(), ex))

    # the Rides json files this script wrote (its own prefix only)
    data = []
    if rdir and os.path.isdir(rdir):
        for fn in sorted(os.listdir(rdir)):
            if not (fn.endswith(".json") and fn.startswith(stem)):
                continue
            try:
                with open(os.path.join(rdir, fn), encoding="utf-8") as fh:
                    js = json.load(fh)
            except Exception as ex:  # noqa: BLE001
                log("  contract: %s not readable (%s)" % (fn, ex))
                continue
            if isinstance(js, dict):
                data.append((fn[:-5], js))

    # one ride per WurkRide marker in the level, its json matched by the ride number
    marks = []
    for a in eas.get_all_level_actors():
        lab = a.get_actor_label()
        if not lab.startswith(P):
            continue
        suf = lab[len(P):]
        try:
            tags = [str(t) for t in a.tags]
        except Exception:  # noqa: BLE001
            tags = []
        if "WurkRide" in tags or re.match(r"^ride_\d+$", suf):
            marks.append((suf, a))
    rides, used = [], set()
    for suf, a in marks:
        num = suf.rsplit("_", 1)[-1]
        pick = None
        for jn, js in data:
            if jn not in used and jn.rsplit("_", 1)[-1] == num:
                pick = (jn, js)
                break
        if pick:
            used.add(pick[0])
        rides.append((suf, a, pick[1] if pick else None))
    for jn, js in data:
        if jn not in used:
            rides.append(("ride_" + jn.rsplit("_", 1)[-1], None, js))

    seen = set()
    n_ride = n_act = 0
    for ref, mark, js in rides:
        ref = re.sub(r"[^A-Za-z0-9_]", "_", ref)
        while ref in seen:
            ref += "_b"
        seen.add(ref)
        ride_id = "ride:" + P + ref
        kind = str((js or {}).get("kind") or (js or {}).get("type") or "").lower()
        rtype = "cable" if ("zip" in kind or "gondola" in kind or "cable" in kind) else "track"
        nm = str((js or {}).get("name") or "").lower()
        slide = (js is not None and rtype == "track" and kind not in (
            "lazy_river", "lazy_canal", "lazy_river_bars", "moat_apartments", "kayak",
            "standing_wave", "climb")
            and not any(w in nm for w in ("lazy", "river", "canal", "moat", "kayak", "wave")))
        if mark is not None:
            _merge(mark, ["WurkRide", ride_id])
        pts = _ride_points(js) if js else []
        top = pts[0] if pts else None
        if top is None and mark is not None:
            try:
                loc = mark.get_actor_location()
                top = [loc.x, loc.y, loc.z]
            except Exception:  # noqa: BLE001
                top = None
        if top is not None:
            # the station: a box where you press E to ride and get off, typed
            try:
                st = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(top[0], top[1], top[2]))
                st.set_actor_label(P + "ride_station_" + ref)
                st.set_folder_path(use_folder)
                tags = ["WurkRideStation", "type:" + rtype, ride_id]
                if slide:
                    tags.append("slide")
                _merge(st, tags)
                n_act += 1
            except Exception as ex:  # noqa: BLE001
                log("  contract: station not made for %s (%s)" % (ref, ex))
            if rtype == "cable" and len(pts) >= 2:
                try:
                    st2 = eas.spawn_actor_from_class(unreal.Actor,
                                                     unreal.Vector(pts[-1][0], pts[-1][1], pts[-1][2]))
                    st2.set_actor_label(P + "ride_station_" + ref + "_end")
                    st2.set_folder_path(use_folder)
                    _merge(st2, ["WurkRideStation", "type:cable", ride_id])
                    n_act += 1
                except Exception as ex:  # noqa: BLE001
                    log("  contract: end station not made for %s (%s)" % (ref, ex))
            # the cars
            try:
                car = eas.spawn_actor_from_class(unreal.Actor,
                                                 unreal.Vector(top[0], top[1], top[2] + 30.0))
                car.set_actor_label(P + "ride_car_" + ref + "_1")
                car.set_folder_path(use_folder)
                _merge(car, ["WurkRideCar", "car:1", "seat:0", ride_id])
                n_act += 1
            except Exception as ex:  # noqa: BLE001
                log("  contract: car not made for %s (%s)" % (ref, ex))
        # the path: a WurkRidePoint every 2-5 m, closer than 5 m everywhere
        if len(pts) >= 2:
            step = 350.0
            path = [pts[0]]
            since = 0.0
            for a_, b_ in zip(pts, pts[1:]):
                seg = math.sqrt(sum((b_[k] - a_[k]) ** 2 for k in range(3)))
                if seg < 1e-6:
                    continue
                travelled = 0.0
                while since + (seg - travelled) >= step:
                    need = step - since
                    travelled += need
                    f = travelled / seg
                    path.append([a_[0] + (b_[0] - a_[0]) * f, a_[1] + (b_[1] - a_[1]) * f,
                                 a_[2] + (b_[2] - a_[2]) * f])
                    since = 0.0
                since += seg - travelled
            last_d = math.sqrt(sum((path[-1][k] - pts[-1][k]) ** 2 for k in range(3)))
            if last_d > 100.0:
                path.append(pts[-1])
            for i, q in enumerate(path):
                pv = path[max(0, i - 1)]
                nx = path[min(len(path) - 1, i + 1)]
                dx, dy, dz = nx[0] - pv[0], nx[1] - pv[1], nx[2] - pv[2]
                dh = math.sqrt(dx * dx + dy * dy)
                yaw = math.degrees(math.atan2(dy, dx)) if dh > 1e-6 else 0.0
                pitch = math.degrees(math.atan2(dz, dh)) if dh > 1e-6 else 0.0
                roll = 0.0
                if 0 < i < len(path) - 1:
                    ax, ay = q[0] - pv[0], q[1] - pv[1]
                    bx, by = nx[0] - q[0], nx[1] - q[1]
                    da = math.degrees(math.atan2(ay, ax))
                    db = math.degrees(math.atan2(by, bx))
                    turn = (db - da + 180.0) % 360.0 - 180.0
                    run = max(1.0, (math.sqrt(ax * ax + ay * ay) + math.sqrt(bx * bx + by * by)) / 2.0)
                    roll = max(-30.0, min(30.0, -turn / run * 120.0))
                try:
                    pa = eas.spawn_actor_from_class(
                        unreal.Actor, unreal.Vector(q[0], q[1], q[2]),
                        unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw))
                    pa.set_actor_label(P + "trk_" + ref + "_%04d" % i)
                    pa.set_folder_path(use_folder)
                    _merge(pa, ["WurkRidePoint", "i:%d" % i, ride_id])
                    n_act += 1
                except Exception as ex:  # noqa: BLE001
                    log("  contract: point %d of %s not made (%s)" % (i, ref, ex))
        n_ride += 1
    log("ride contract: %d rides finished (%d new ride actors: stations, cars, track points; "
        "every WurkRide marker carries its ride id)" % (n_ride, n_act))


try:
    _urf_ride_contract()
except Exception:  # noqa: BLE001
    log("ride contract fix FAILED:\n" + traceback.format_exc()[-2000:])
try:
    _lp = globals().get("LOG_PATH")
    _log = globals().get("LOG")
    if not isinstance(_log, list):
        _log = globals().get("L")
    if not _lp and isinstance(globals().get("LOG"), str):
        _lp = globals().get("LOG")            # scripts that keep the log path in LOG
    if not _lp and HERE:
        _lp = os.path.splitext(os.path.abspath(__file__))[0] + ".txt"
    if _lp and isinstance(_log, list):
        with open(_lp, "w", encoding="utf-8") as _fh:
            _fh.write("\n".join(_log) + "\n")
except Exception:  # noqa: BLE001
    pass
