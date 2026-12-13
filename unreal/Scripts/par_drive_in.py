"""par_drive_in: A retro drive-in cinema at the edge of ring 3 (job 400 of the office swarm).

SWARM.md job row 400, word for word:
"| 400 | `par_drive_in` | A retro drive-in cinema at the edge of ring 3: a big screen, parked classic
cars facing it, a chrome diner with a patio, string lights | `pdix_` | `City/Paradise/DriveIn` |  | open |"

Governing text (SWARM.md, "Water and Vegas touches (396-405, Dec 13)"): still Ryan's utopia
rule, in new places only. Additions only, your own prefix and folder, `city_clear.Clearance`
before every piece, stand on `clear.ground(x, y)` (and where that finds nothing or only water,
skip the spot and log it). Invented names, no people, no real brands, no browns on furniture.
Never build on Ryan's tower or inside another job's footprint; skip and log instead. 400, 403
and 405 read blocks from `outskirts_plan.py` and stay off asphalt; 400's cars stand inside its
own lot. Every RULES.md pass holds (bug pass, cleanup pass, photoreal bar, cross-check by
another AI family).

City build-out rules (RULES.md): additions only, every spot checked clear with
`Scripts/city_clear.py`, scripts only, never move/replace/delete another job's actors. Look:
modern Dubai-style downtown, whites, light and mid greys, glass, brushed and dark metal, dark
greys and blacks, no browns, real proportions, invented names only.

What it builds (label prefix pdix_, folder City/Paradise/DriveIn; existing materials and kit
meshes only, no new assets, nothing hidden, nothing removed except its own prefix):
- ONE drive-in on the first fitting ring-3 block (cinema S10, then cinema S9, then resort
  S10, then resort S9: the outer south edge of the city), everything on its own lot inside
  the block lines with room to spare.
- A 24 m screen on a steel structure with a lit "STARLITE" star sign, floodlit face, planting.
- A viewing field of 5 rows x 6 classic 50s cars (two-tone paint, tailfins, chrome bumpers and
  side spears, ring tyres with chrome hubcaps, lit headlamps; some convertibles), each in
  a marked slot facing the screen with a speaker post and a wheel stop.
- A stainless chrome diner ("CHROME COMET") with a glass window band, neon roof sign, awning,
  fitted interior (counter, stools, booths, back bar) and a patio with tables, umbrellas, a
  fire pit, planters and string lights.
- A ticket booth with a barrier arm on the entry lane, a projection hut, a marquee pylon with
  the invented double feature, entry/exit aprons to the street, a perimeter fence and hedge,
  trees, and string lights over the field edges and patio. Repeated parts are instanced (one
  ISM actor per part); lights cast no shadows. No people, no real brands.

Photoreal pass (job 516, pass_par_drive_in): edits this script in place, same prefix pdix_,
same folder City/Paradise/DriveIn. The author was Muse Spark (Meta family); this pass is by
SubQ Savant (a different family), per the SWARM row. Site finding, layout and every placement
stay as job 400 put them: nothing is moved except the fixes below, and each is logged in the
docstring line that lists it. What changed:
  1. P1: the screen's side frame bars stood 54 cm out from the screen face on each side,
     floating with nothing between; they now butt the face edges and join the top and bottom
     frame.
  2. P1: a site whose build raised an exception left its queued pieces in the batch, so they
     were placed anyway ("nothing from it kept" was not true). Each candidate now builds into
     its own trial batch, merged only on success.
  3. P1: the clearance check and the claim covered x +-3850 but the lawn is 88 m across
     (+-4400), so the outer lawn could land on another job's pieces. Both now cover the whole
     site (x +-4400, y -4500..+4400).
  4. P1: the lot pad, lawn and entry aprons could float up to 4 m over the lowest ground (the
     site tolerates a 400 cm spread but was only 44 cm thick). They now carry a base down to
     the lowest sampled ground, so the lot is a plinth, never a floating sheet.
  5. P2: wheels are the real Traffic-kit ring tyre and recessed rim meshes (no more solid
     cylinder discs), 72 cm tall and 24 wide, their centre at the tyre radius so they touch
     the lot (they floated 2 cm).
  6. P2: tree crowns are the real leaf-card clusters (SM_Lifex_LeafA/B) over a smaller matte
     core, with the kit trunk and limb meshes; same offsets and sizes as before.
  7. P2: the planter pot is the lathe-turned SM_Lifex_RoundPlanter kit mesh (engine-cylinder
     pot kept as the logged fallback), with the soil 0.5 cm proud of its rim.
  8. P2: the roof star is a real five-point star (five tapered spurs and a hub) instead of an
     oval with a cross over it.
  9. P2: the screen face carries a lit 23.2 x 9.8 m picture panel, 1.5 cm proud of the white
     face (a cinemascope ratio), so the screen reads as showing something at night.
 10. P2: the diner gets a warm soffit strip under the roof overhang over the field, five
     chrome pendant lamps over the counter, a lit jukebox by the door, a glass pie case on
     the counter, a menu board and a black-and-white checker patio floor (60 cm tiles, 0.7 cm
     proud of the slab). The back bar and ceiling glow strips were poking up into the roof
     slab; they are lowered under it.
 11. P2: the marquee board gets a warm bulb border round its face.
 12. P2: the patio stools drop the tan rattan material for cream (no browns on furniture).
 13. P2: five more shadowless warm lights (two screen floodlights, two over the field edges,
     one at the marquee) bring the scene to the 8-light cap.
 14. P2: the speaker-post lens moved from the post's side to its face toward the car.
 15. P2: the diner awning was upside down (its outer edge 31 cm above the wall end, the
     valance hanging 47 cm below it); it now falls from the wall to a valance that butts its
     outer edge.
 16. P2: the screen face was tied to nothing (66 cm clear of its columns, held by three stub
     legs) and the raceway sign floated 90 cm above the frame: three tie beams and two posts
     now carry them.

Run in the live editor (PC session only, after the ring 3 districts it sits between):
    py "Scripts/par_drive_in.py"
Log: par_drive_in.txt next to this script. Safe to re-run: it destroys every pdix_ actor first.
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
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pdix_"
FOLDER = "City/Paradise/DriveIn"

LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
RB = "/Game/City/RealBuildings/"
TR = "/Game/City/Traffic/"
MATS = {
    "asphalt": [RB + "M_RB_PlazaDark"],
    "pave": [RB + "M_RB_Pavers", PLZ + "M_PLZ_Concrete"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "white": [PLZ + "M_PLZ_White"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "steel": [PLZ + "M_PLZ_Steel"],
    "chrome": [TR + "M_Traf_Chrome"],
    "brush": [LX + "M_Lifex_BrushedSteel"],
    "glass": [SF + "M_SF_Glass", SF + "M_SF_GlassUpper"],
    "black": [SF + "M_SF_BlackMetal"],
    "trim": [TR + "M_Traf_Trim"],
    "tyre": [TR + "M_Traf_Tyre"],
    "head": [TR + "M_Traf_Head"],
    "tail": [TR + "M_Traf_Tail"],
    "plate": [TR + "M_Traf_Plate"],
    "lens": [TR + "M_Traf_Lens"],
    "rim": [TR + "M_Traf_Rim_std"],
    "neon_pink": [SF + "M_SF_NeonPink"],
    "neon_cyan": [SF + "M_SF_NeonCyan"],
    "neon_amber": [SF + "M_SF_NeonAmber"],
    "warmstrip": [SF + "M_SF_WarmStrip"],
    "glow_warm": [SG + "M_SGN_GlowWarm", LX + "M_Lifex_BulbWarm"],
    "glow_white": [SG + "M_SGN_GlowWhite"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "sign_back": [SG + "M_SGN_Black"],
    "wire": [LX + "M_Lifex_Black"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "cream": [LX + "M_Lifex_UmbCream"],
    "navy": [LX + "M_Lifex_UmbNavy"],
    "rattan": [LX + "M_Lifex_Rattan"],
    "red": [SF + "M_SF_AwningRed"],
    "soil": [PLZ + "M_PLZ_Soil"],
    "grass": [PD + "MI_ParkX_Grass"],
    "leaf": [LX + "M_Lifex_LeafA", PD + "MI_ParkX_Leaf_plane"],
    "leaf2": [PD + "MI_ParkX_Leaf_plane"],
    "bloom": [PD + "M_ParkX_Bloom"],
    "trunk": [PLZ + "M_PLZ_Trunk"],
}
PAINTS = ["white", "black", "silver", "red", "blue", "perla", "graphite", "navy"]
for _pn in PAINTS:
    MATS["paint_" + _pn] = [TR + "M_Traf_Paint_" + _pn]

# real kit meshes (job 516): the engine shape stands in for any that is missing (logged once)
KIT_PATHS = {
    "planter": LX + "SM_Lifex_RoundPlanter",   # lathe-turned pot: foot z 0, top z 50, r 61 at scale 1
    "trunk": LX + "SM_Lifex_Trunk",            # z -50..50, r 50 at the foot tapering to 40
    "limb": LX + "SM_Lifex_Limb",              # z -50..50, r 50 to 31
    "leaf_a": LX + "SM_Lifex_LeafA",           # leaf-card cluster, about 120 cm across
    "leaf_b": LX + "SM_Lifex_LeafB",
    "tyre": TR + "SM_Traf_Tyre_std",           # ring tyre: 100 cm across, axle along y
    "rim": TR + "SM_Traf_Rim_std",             # recessed dish and spokes, fits the tyre
}
KITM = {}

SCREEN_NAME = "STARLITE"
DINER_NAME = "CHROME COMET"
FEATURES = ["MOONLIGHT HARBOR", "COMET CHASE", "NEON TIDE", "THE LAST MATINEE",
            "PALM COURT NIGHTS", "ORBITAL HEARTS"]
DINER_TAILS = ["Comet", "Rocket", "Meteor", "Satellite", "Orbit", "Luna"]

# site layout, local coords (site centre 0, 0; +y north toward the screen)
PAD = 6400.0            # lot pad, 64 x 64 m
GRASS = 8800.0          # grass surround (block is 90 m; grass stops 1 m inside the line)
EDGE = 3200.0           # fence line (pad edge)
SITE_X = GRASS / 2.0    # the whole lawn is checked and claimed, not just the pad
SITE_Y0 = 4500.0        # entry and exit aprons reach the block's south line
SITE_Y1 = GRASS / 2.0
SCREEN_Y = 2500.0
ROWS_Y = (1500.0, 800.0, 100.0, -600.0, -1300.0)
SLOTS_X = (-1300.0, -780.0, -260.0, 260.0, 780.0, 1300.0)
FLAT_TOL = 400.0        # max ground spread under the site (cm)
WATER_TOL = 5.0
MAX_LIGHTS = 8

LOG = []
COUNT = {}
SKIPPED = []
SEQ = {"text": 0, "light": 0}
M = {}
_capped = [False]
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A missing key stops the run before
    anything is destroyed (RULES.md checklist item 8)."""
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
    for key, path in KIT_PATHS.items():
        sm = unreal.load_asset(path) if eal.does_asset_exist(path) else None
        if sm is None:
            log(f"  note: kit mesh {key} missing ({path}): engine shape stands in")
            continue
        KITM[key] = sm
    log(f"kit meshes: {len(KITM)} of {len(KIT_PATHS)} loaded")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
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
    if mat is not None:              # a kit mesh with mk None keeps its own slot materials
        comp.set_material(0, mat)
    comp.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    base = mat.get_base_material() if mat is not None and hasattr(mat, "get_base_material") else None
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


NO_SHADOW = ("glow", "bulb", "glass", "wire", "lens", "neon", "warmstrip", "head", "tail",
             "plate", "rim")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue. NOTE: box/cyl take centre + full sizes (unlike
    Frame, which takes z0..z1 heights)."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is None:              # a real kit mesh keeps its own slot materials
            mk = "-"
        elif mk not in MATS:
            raise KeyError(f"material key {mk!r} is not in MATS")
        self.q.setdefault((label, mesh, mk), []).append(t)

    def box(self, label, mk, x, y, zc, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(sx, sy, sz) < 0.5:
            return
        self._put(label, CUBE, mk, xform(x, y, zc, yaw, pitch, roll, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, label, mk, x, y, zc, length, r, yaw=0.0, pitch=0.0, roll=0.0, ry=None):
        ry = r if ry is None else ry
        if min(r, ry) < 0.3 or length < 0.3:
            return
        self._put(label, CYL, mk, xform(x, y, zc, yaw, pitch, roll, r / 50.0, ry / 50.0, length / 100.0))

    def ell(self, label, mk, x, y, zc, rx, ry, rz, yaw=0.0, pitch=0.0, roll=0.0):
        if min(rx, ry, rz) < 0.3:
            return
        self._put(label, SPHERE, mk, xform(x, y, zc, yaw, pitch, roll, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, label, mesh, mk, x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """One instance of a real kit mesh (its own size and pivot, scale factors about it)."""
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        if min(sx, sy, sz) < 0.01:
            return
        self._put(label, mesh, mk, xform(x, y, z, yaw, pitch, roll, sx, sy, sz))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

    def flush(self):
        n = 0
        for (label, mesh, mk), ts in sorted(self.q.items()):
            shadow = not any(w in mk for w in NO_SHADOW)
            ism_actor(f"{label}_{mk}_{mesh.rsplit('/', 1)[-1]}", mesh, None if mk == "-" else M[mk], ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces."""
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
    a.set_actor_label(P + f"{label}_{SEQ['text']}")
    SEQ["text"] += 1
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light doesn't need)."""
    if COUNT.get("lights", 0) >= MAX_LIGHTS:
        if not _capped[0]:
            _capped[0] = True
            log(f"  light cap reached ({MAX_LIGHTS}): the rest of the lights are emissive only")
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
    bump("lights")


def rel(ox, oy, yaw, lx, ly):
    """A local offset (lx forward, ly left) on an object at (ox, oy) turned yaw degrees."""
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


class Frame:
    """A local frame: lx forward, ly left, z up from oz. Parts take z0..z1 (heights above
    the frame) unless *c (a centre height). World pieces are axis-aligned to the frame yaw."""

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

    def mesh(self, label, mesh, mk, lx, ly, zc, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
        """A real kit mesh instance: zc is the mesh pivot's height in the frame."""
        x, y = self.world(lx, ly)
        self.b.mesh(label, mesh, mk, x, y, self.oz + zc, self.yaw + yaw, pitch, roll, sx, sy, sz)

    def text(self, label, text, lx, ly, zc, size, rgb, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + zc, self.yaw + yaw, size, rgb)

    def light(self, label, lx, ly, zc, intensity, radius, rgb=(255, 205, 150)):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + zc, intensity, radius, rgb)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)


def land(clear, x, y):
    """Top z of the land at x, y: clear.ground, but None over water (or no ground)."""
    try:
        z = clear.ground(x, y)
    except Exception:  # noqa: BLE001
        return None
    if z is None or abs(z - CP.WATER_Z) <= WATER_TOL:
        return None
    return z


def keepout(x, y):
    """True when x, y is inside the River Walk keep-out (never build there)."""
    if RWK is None:
        return False
    try:
        return bool(RWK.rw_keepout(x, y))
    except Exception:  # noqa: BLE001
        return False


# ------------------------------------------------------------------ small parts
def festoon(b, x0, y0, z0, x1, y1, z1, sag=70.0, step=260.0):
    """A sagging wire with warm bulbs between two points (above head height)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t - sag * 4.0 * t * (1.0 - t)))
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("fest_wire", "wire", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.0, 1.0, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for i, p in enumerate(pts[1:-1]):
        b.cyl("fest_holder", "black", p[0], p[1], p[2] - 0.25, 3.5, 1.2)
        b.ell("fest_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 7.0, 3.6, 3.6, 5.0)
    bump("festoon spans")


def string_pole(f, lx, ly, z0, h=460.0):
    """A black string-light pole with a brass cap."""
    f.cyl("fest_post", "black", lx, ly, z0, z0 + h, 3.5)
    f.cyl("fest_cap", "brush", lx, ly, z0 + h, z0 + h + 8.0, 5.0)
    f.ell("fest_finial", "brush", lx, ly, z0 + h + 14.0, 4.0, 4.0, 6.0)
    bump("festoon posts")


def leaf_clump(f, label, lx, ly, zc, rx, ry, rz, yaw, mat="leaf"):
    """A leafy mass about 2*rx wide: the real leaf-card cluster meshes over a smaller matte core
    when they load (engine leaf ellipsoid at full size otherwise). Same centre and size either way."""
    key = "leaf_a" if int(abs(lx * 3.0 + ly * 7.0)) % 2 else "leaf_b"
    if key in KITM:
        f.mesh(label, KIT_PATHS[key], mat, lx, ly, zc, yaw=yaw, sx=rx / 50.0, sy=ry / 50.0, sz=rz / 50.0)
        f.ell(label + "_core", mat, lx, ly, zc, rx * 0.52, ry * 0.52, rz * 0.52, yaw=yaw)
    else:
        f.ell(label, mat, lx, ly, zc, rx, ry, rz, yaw=yaw)


def planter(f, rng, lx, ly, z0):
    """A round stone planter with soil, a clipped shrub and a ring of flowers. The pot is the real
    lathe-turned kit mesh when it loads (foot z 0, top z 50, r 61 at scale 1); the built pot stands
    in otherwise."""
    if "planter" in KITM:
        f.mesh("pl_body", KIT_PATHS["planter"], "planter", lx, ly, z0,
               sx=42.0 / 61.0, sy=42.0 / 61.0, sz=44.0 / 50.0)
        top = 44.0
    else:
        f.cyl("pl_plinth", "stone", lx, ly, z0 - 2.0, z0 + 8.0, 44.0)
        f.cyl("pl_body", "planter", lx, ly, z0 + 8.0, z0 + 62.0, 38.0)
        f.cyl("pl_lip", "planter", lx, ly, z0 + 62.0, z0 + 70.0, 42.0)
        top = 70.0
    f.cyl("pl_soil", "soil", lx, ly, z0 + top - 2.0, z0 + top + 0.5, 34.0)
    leaf_clump(f, "pl_shrub", lx, ly, z0 + top + 30.0, 34.0, 34.0, 26.0, yaw=(lx * 7.0 + ly * 3.0) % 360.0)
    for k in range(6):
        x, y = rel(lx, ly, k * 60.0, 32.0, 0.0)
        f.ell("pl_flower", rng.choice(("leaf", "bloom", "cream")), x, y, z0 + top + 1.0, 6.0, 6.0, 4.5)
    bump("planters")


def tree(f, rng, lx, ly, z0, s=1.0):
    """A small leafy tree: a tapered trunk, two limbs and overlapping leaf clumps (never one ball).
    The trunk, limbs and leaf clusters are the real street-life kit meshes where they load."""
    if "trunk" in KITM:
        f.mesh("tr_trunk", KIT_PATHS["trunk"], "trunk", lx, ly, z0 + 130.0 * s, sx=0.22 * s, sz=2.6 * s)
    else:
        f.cyl("tr_trunk", "trunk", lx, ly, z0, z0 + 260.0 * s, 11.0 * s)
    for dx in (-40.0, 40.0):
        if "limb" in KITM:
            f.mesh("tr_limb", KIT_PATHS["limb"], "trunk", lx + dx * s, ly, z0 + 260.0 * s,
                   sx=0.12 * s, sz=1.2 * s)
        else:
            f.cyl("tr_limb", "trunk", lx + dx * s, ly, z0 + 200.0 * s, z0 + 320.0 * s, 6.0 * s)
    blobs = [(0.0, 0.0, 360.0, 120.0, 110.0, 90.0, "leaf"),
             (70.0, 30.0, 310.0, 80.0, 75.0, 60.0, "leaf2"),
             (-70.0, -20.0, 320.0, 85.0, 70.0, 65.0, "leaf"),
             (10.0, -60.0, 400.0, 70.0, 65.0, 55.0, "leaf2")]
    for bx, by, bz, rx, ry, rz, mk in blobs:
        leaf_clump(f, "tr_crown", lx + bx * s, ly + by * s, z0 + bz * s, rx * s, ry * s, rz * s,
                   yaw=rng.uniform(0.0, 180.0), mat=mk)
    bump("trees")


def table_set(f, rng, lx, ly, z0, umb_mk="cream"):
    """A round patio table with four stools and a market umbrella."""
    f.cyl("tb_ped", "black", lx, ly, z0, z0 + 72.0, 4.0)
    f.cyl("tb_foot", "black", lx, ly, z0, z0 + 4.0, 30.0)
    f.cyl("tb_top", "white", lx, ly, z0 + 72.0, z0 + 76.0, 70.0)
    f.cyl("tb_rim", "steel", lx, ly, z0 + 73.0, z0 + 77.0, 71.0)
    for k in range(4):
        sx, sy = rel(lx, ly, k * 90.0 + 45.0, 105.0, 0.0)
        f.cyl("tb_stool", "cream", sx, sy, z0 + 40.0, z0 + 46.0, 22.0)
        f.cyl("tb_stool_leg", "black", sx, sy, z0, z0 + 40.0, 3.0)
    # umbrella: a black pole and four sloped fabric panels, each a hair above the last
    f.cyl("tb_umb_pole", "black", lx, ly, z0 + 76.0, z0 + 250.0, 2.2)
    for k in range(4):
        cx, cy = rel(lx, ly, k * 90.0, 48.0, 0.0)
        f.boxc("tb_umb_panel", umb_mk, cx, cy, z0 + 238.0 + k * 0.12, 110.0, 190.0, 2.0,
               yaw=k * 90.0, pitch=-14.0)
    f.cyl("tb_umb_finial", "brush", lx, ly, z0 + 250.0, z0 + 262.0, 3.0)
    bump("table sets")


def bench(f, lx, ly, z0, yaw=0.0, length=220.0):
    """A simple steel-and-slat bench facing local +y."""
    bf = f.sub(lx, ly, yaw, z0)
    bf.box("bn_seat", "white", 0.0, 0.0, 43.0, 48.0, length, 50.0)
    for sx in (-1.0, 1.0):
        bf.box("bn_leg", "black", sx * (length / 2.0 - 15.0), 0.0, -2.0, 43.0, 8.0, 44.0)
    bf.box("bn_back", "white", 0.0, -26.0, 48.0, 92.0, length, 6.0)
    for sx in (-1.0, 1.0):
        bf.box("bn_back_leg", "black", sx * (length / 2.0 - 15.0), -26.0, 43.0, 92.0, 8.0, 6.0)
    bump("benches")


# ------------------------------------------------------------------ classic cars
def classic_car(b, wx, wy, oz, yaw, paint, paint2, convertible, rng):
    """A 50s classic parked facing yaw: two-tone rounded body, tailfins, chrome bumpers and
    side spears, ring tyres with chrome hubcaps, lit lamps. Built in a car frame facing
    local +x (lx forward, ly left); oz is the lot top under it."""
    cf = Frame(b, wx, wy, oz, yaw)
    pk, pk2 = "paint_" + paint, "paint_" + paint2
    # skirt, main body, rounded nose and tail
    cf.box("car_skirt", "trim", 0.0, 0.0, 28.0, 46.0, 470.0, 170.0)
    cf.box("car_body", pk, 0.0, 0.0, 46.0, 98.0, 420.0, 178.0)
    cf.ell("car_nose", pk, 232.0, 0.0, 72.0, 55.0, 86.0, 28.0)
    cf.ell("car_tail", pk, -228.0, 0.0, 72.0, 50.0, 86.0, 28.0)
    # chrome side spears on the beltline
    for sy in (-1.0, 1.0):
        cf.box("car_spear", "chrome", 0.0, sy * 90.0, 94.0, 98.0, 420.0, 2.5)
    if convertible:
        # open top: a bench seat, a pitched windshield and a boot cover behind the cabin
        cf.box("car_seat", "red", -40.0, 0.0, 60.0, 95.0, 150.0, 140.0)
        cf.box("car_seatback", "red", -110.0, 0.0, 60.0, 120.0, 24.0, 140.0)
        cf.box("car_screen", "glass", 78.0, 0.0, 98.0, 140.0, 4.0, 150.0, pitch=-18.0)
        cf.box("car_screen_top", "chrome", 88.0, 0.0, 138.0, 142.0, 6.0, 152.0)
        cf.box("car_boot", pk2, -165.0, 0.0, 98.0, 112.0, 100.0, 150.0)
    else:
        # glasshouse, two-tone roof, chrome window dividers, dark cabin hint inside
        cf.box("car_inner", "trim", -20.0, 0.0, 60.0, 98.0, 190.0, 140.0)
        cf.box("car_glass", "glass", -20.0, 0.0, 98.0, 148.0, 200.0, 150.0)
        cf.box("car_roof", pk2, -20.0, 0.0, 148.0, 157.0, 210.0, 156.0)
        cf.box("car_div_f", "chrome", 78.0, 0.0, 100.0, 146.0, 5.0, 150.0)
        cf.box("car_div_r", "chrome", -118.0, 0.0, 100.0, 146.0, 5.0, 150.0)
    # tailfins with chrome caps, outboard on the rear quarters
    for sy in (-1.0, 1.0):
        cf.box("car_fin", pk, -185.0, sy * 80.0, 98.0, 136.0, 60.0, 12.0)
        cf.box("car_fin_cap", "chrome", -185.0, sy * 80.0, 136.0, 140.0, 62.0, 14.0)
        cf.box("car_fin_light", "tail", -216.0, sy * 80.0, 120.0, 132.0, 4.0, 10.0)
    # bumpers, grille and bars
    cf.box("car_bump_f", "chrome", 282.0, 0.0, 40.0, 54.0, 20.0, 194.0)
    cf.box("car_bump_r", "chrome", -282.0, 0.0, 40.0, 54.0, 20.0, 194.0)
    cf.box("car_grille", "trim", 288.0, 0.0, 60.0, 85.0, 6.0, 120.0)
    for gz in (64.0, 72.0, 80.0):
        cf.box("car_grille_bar", "chrome", 289.0, 0.0, gz, gz + 3.0, 8.0, 118.0)
    # headlamps with chrome bezels, tail lamps, exhausts, mirrors, handles, plates
    for sy in (-1.0, 1.0):
        cf.rod("car_head_bezel", "chrome", 287.0, sy * 58.0, 78.0, 4.0, 11.0, pitch=90.0)
        cf.rod("car_head", "head", 289.0, sy * 58.0, 78.0, 6.0, 9.0, pitch=90.0)
        cf.box("car_tail_lamp", "tail", -276.0, sy * 70.0, 80.0, 95.0, 8.0, 16.0)
        cf.rod("car_exhaust", "chrome", -290.0, sy * 40.0, 30.0, 30.0, 3.5, pitch=90.0)
        cf.box("car_mirror", "chrome", 150.0, sy * 95.0, 103.0, 109.0, 10.0, 6.0)
        cf.box("car_handle_f", "chrome", 40.0, sy * 90.0, 86.0, 89.0, 14.0, 2.5)
        cf.box("car_handle_r", "chrome", -60.0, sy * 90.0, 86.0, 89.0, 14.0, 2.5)
    cf.box("car_plate_f", "plate", 293.0, 0.0, 56.0, 67.0, 2.0, 44.0)
    cf.box("car_plate_r", "plate", -293.0, 0.0, 56.0, 67.0, 2.0, 44.0)
    # door and hood seams: thin dark lines 0.4 cm proud of the paint
    for sy in (-1.0, 1.0):
        for sxx in (65.0, -125.0):
            cf.box("car_seam", "trim", sxx, sy * 89.2, 48.0, 95.0, 0.7, 1.2)
        cf.box("car_seam", "trim", 150.0, sy * 89.2, 96.0, 99.0, 100.0, 1.2)
    cf.ell("car_ornament", "chrome", 205.0, 0.0, 101.0, 10.0, 3.0, 5.0)
    cf.rod("car_antenna", "chrome", -170.0, 60.0, 111.75, 55.0, 0.8, pitch=30.0)
    # wheels: the real ring tyre and recessed rim meshes (100 cm across, axle along y at scale 1),
    # 72 cm tall and 24 wide, centre at the tyre radius so they touch the lot; the rim faces out
    for sx in (-140.0, 140.0):
        for sy in (-80.0, 80.0):
            side = 1.0 if sy > 0 else -1.0
            if "tyre" in KITM:
                cf.mesh("car_tyre", KIT_PATHS["tyre"], "tyre", sx, sy, 36.0, sx=0.72, sy=0.24, sz=0.72)
                if "rim" in KITM:
                    cf.mesh("car_rim", KIT_PATHS["rim"], "rim", sx, sy + side * 3.0, 36.0,
                            yaw=0.0 if side > 0 else 180.0, sx=0.72, sy=0.24, sz=0.72)
            else:
                cf.rod("car_tyre", "tyre", sx, sy, 36.0, 24.0, 36.0, roll=90.0)
                cf.rod("car_wall", "white", sx, sy + side * 2.0, 36.0, 26.0, 21.0, roll=90.0)
                cf.rod("car_hub", "chrome", sx, sy + side * 3.0, 36.0, 28.0, 9.0, roll=90.0)
    bump("classic cars")


def speaker_post(f, lx, ly, z0):
    """A drive-in speaker post beside a slot: a pole, a speaker box and a tiny lit lens facing
    the car."""
    f.box("sp_base", "concrete", lx, ly, z0 - 1.0, z0 + 3.0, 30.0, 30.0)
    f.box("sp_pole", "black", lx, ly, z0, z0 + 110.0, 8.0, 8.0)
    f.box("sp_head", "trim", lx, ly, z0 + 110.0, z0 + 140.0, 26.0, 14.0)
    f.box("sp_lens", "lens", lx - 13.2, ly, z0 + 118.0, z0 + 130.0, 1.5, 8.0)
    bump("speaker posts")


def wheel_stop(f, lx, ly, z0, yaw=0.0):
    """A low concrete wheel stop at the head of a slot."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("ws_bar", "concrete", 0.0, 0.0, -1.0, 13.0, 180.0, 15.0)
    sf.box("ws_stripe", "white", 0.0, 0.0, 13.0, 14.0, 180.0, 15.0)
    bump("wheel stops")


# ------------------------------------------------------------------ screen
def build_screen(b, cx, cy, gz):
    """The 24 m screen facing south: a white face in a black frame on steel columns with
    back cladding, a star "STARLITE" sign with neon, floodlight glow and planting."""
    f = Frame(b, cx, cy, gz, 0.0)
    yf, yb = SCREEN_Y, SCREEN_Y + 40.0
    # five columns and the back cladding they carry
    for px in (-1100.0, -550.0, 0.0, 550.0, 1100.0):
        f.box("scr_col", "steel", px, yb + 60.0, -260.0, 1230.0, 60.0, 60.0)
    f.box("scr_back", "black", 0.0, yb + 95.0, 130.0, 1230.0, 2500.0, 10.0)
    for px in (-825.0, -275.0, 275.0, 825.0):
        f.box("scr_rib", "steel", px, yb + 88.0, 130.0, 1230.0, 24.0, 8.0)
    f.box("scr_beam_top", "steel", 0.0, yb + 60.0, 1190.0, 1230.0, 2500.0, 60.0)
    # tie beams from the face frame back to the columns (the face stood 66 cm clear of them,
    # held only by three stub legs at the bottom)
    for tz in (350.0, 750.0, 1150.0):
        f.box("scr_tie", "steel", 0.0, 2538.0, tz - 7.0, tz + 7.0, 2508.0, 64.0)
    # the white face, 24 x 11 m, its foot a metre over the lot, proud of the backing
    f.box("scr_face", "white", 0.0, yf, 130.0, 1230.0, 2400.0, 8.0)
    # black frame round the face, face proud of the frame backs; the side bars butt the face
    # and the top and bottom bars end on them (a clean 12 cm border, not a floating side bar)
    f.box("scr_frame_top", "black", 0.0, yf, 1230.0, 1290.0, 2424.0, 12.0)
    f.box("scr_frame_bot", "black", 0.0, yf, 70.0, 130.0, 2424.0, 12.0)
    for sx in (-1.0, 1.0):
        f.box("scr_frame_side", "black", sx * 1206.0, yf, 70.0, 1290.0, 12.0, 12.0)
    # the picture: a lit cinemascope panel 1.5 cm proud of the white face, leaving a screen margin
    f.box("scr_picture", "glow_white", 0.0, yf - 3.5, 190.0, 1170.0, 2320.0, 2.0)
    # three stub legs grounding the bottom frame to the lot
    for px in (-800.0, 0.0, 800.0):
        f.box("scr_leg", "steel", px, yf, 0.0, 70.0, 24.0, 24.0)
    # star sign: a real five-point amber star on the top beam, facing the field (-y): five tapered
    # spurs round a hub, each turned in the sign's own plane
    for k in range(5):
        a = 90.0 + k * 72.0
        r = math.radians(a)
        f.boxc("scr_star_pt", "bulb_amber", 48.0 * math.cos(r), yf - 30.0, 1470.0 + 48.0 * math.sin(r),
               96.0, 24.0, 14.0, pitch=a)
    f.ell("scr_star_hub", "bulb_amber", 0.0, yf - 30.0, 1470.0, 26.0, 12.0, 26.0)
    f.box("scr_neon", "neon_pink", 0.0, yf - 8.0, 1286.0, 1294.0, 2300.0, 4.0)
    # a raceway bar carrying the channel letters, tied to the star's vertical bar and posted
    # down to the frame top (it used to float 90 cm above the screen)
    f.box("scr_raceway", "black", 0.0, yf - 24.0, 1380.0, 1460.0, 1500.0, 8.0)
    for px in (-520.0, 520.0):
        f.box("scr_raceway_post", "black", px, yf - 24.0, 1290.0, 1380.0, 12.0, 8.0)
    f.text("scr_name", SCREEN_NAME, 0.0, yf - 17.0, 1420.0, 34.0, (255, 240, 220), yaw=270.0)
    # floodlight glow: emissive heads on short posts aimed at the face (light itself is
    # emissive, so the screen reads lit at night without extra real lights)
    for px in (-800.0, 0.0, 800.0):
        f.box("scr_flood_post", "black", px, yf - 700.0, 0.0, 120.0, 12.0, 12.0)
        f.box("scr_flood_head", "glow_white", px, yf - 700.0, 120.0, 140.0, 60.0, 24.0,
              pitch=-30.0)
    for px in (-800.0, 800.0):
        f.light("scr_flood_light", px, yf - 760.0, 190.0, 700.0, 3600.0, (255, 236, 210))
    # planting at the foot of the screen
    for px in (-1400.0, -1000.0, 1000.0, 1400.0):
        planter(f, random.Random(OP.seed(f"pdix-screen-{px}")), px, yf - 350.0, 0.0)
    bump("screens")


# ------------------------------------------------------------------ diner
def build_diner(b, cx, cy, gz, rng):
    """The chrome diner facing west to the field: a stainless streamliner with a glass
    window band, a neon roof sign, an awning, a fitted interior, and a patio with tables,
    umbrellas, a fire pit, planters and string lights to the south."""
    f = Frame(b, cx, cy, gz, 0.0)
    W, D = 1700.0, 850.0
    # plinth and floor
    f.box("din_plinth", "concrete", 0.0, 0.0, -14.0, 6.0, W + 40.0, D + 40.0)
    f.box("din_floor", "white", 0.0, 0.0, 6.0, 12.0, W, D)
    # chrome lower band round the walls
    f.box("din_band_n", "chrome", 0.0, D / 2.0 - 5.0, 12.0, 122.0, W, 10.0)
    f.box("din_band_s", "chrome", 0.0, -D / 2.0 + 5.0, 12.0, 122.0, W, 10.0)
    f.box("din_band_w", "chrome", -W / 2.0 + 5.0, 0.0, 12.0, 122.0, 10.0, D)
    f.box("din_band_e", "chrome", W / 2.0 - 5.0, 0.0, 12.0, 122.0, 10.0, D)
    # glass window band with black mullions (front faces -x, the field)
    for wx, wy, sx, sy in ((0.0, D / 2.0 - 5.0, W, 6.0), (0.0, -D / 2.0 + 5.0, W, 6.0),
                           (W / 2.0 - 5.0, 0.0, 6.0, D), (-W / 2.0 + 5.0, 0.0, 6.0, D)):
        f.box("din_glass", "glass", wx, wy, 122.0, 232.0, sx, sy)
    for i in range(12):
        px = -W / 2.0 + 60.0 + i * ((W - 120.0) / 11.0)
        f.box("din_mull_n", "black", px, D / 2.0 - 5.0, 122.0, 232.0, 8.0, 8.0)
        f.box("din_mull_s", "black", px, -D / 2.0 + 5.0, 122.0, 232.0, 8.0, 8.0)
    for i in range(6):
        py = -D / 2.0 + 60.0 + i * ((D - 120.0) / 5.0)
        f.box("din_mull_w", "black", -W / 2.0 + 5.0, py, 122.0, 232.0, 8.0, 8.0)
        f.box("din_mull_e", "black", W / 2.0 - 5.0, py, 122.0, 232.0, 8.0, 8.0)
    f.box("din_sill", "steel", 0.0, 0.0, 116.0, 124.0, W + 8.0, D + 8.0)
    # roof slab with an overhang (its underside bites 2 cm into the glass band so no
    # coplanar faces flicker), a red stripe and the neon roof sign facing the field
    f.box("din_roof", "white", 0.0, 0.0, 230.0, 252.0, W + 120.0, D + 120.0)
    f.box("din_stripe", "red", -W / 2.0 - 62.0, 0.0, 230.0, 252.0, 6.0, D + 120.0)
    for sx in (-1.0, 1.0):
        f.box("din_roof_sign_post", "black", 0.0, sx * 300.0, 252.0, 330.0, 14.0, 14.0)
    # the roof sign faces the field (-x): its broad faces look west and east
    f.box("din_roof_sign", "sign_back", 0.0, 0.0, 330.0, 420.0, 12.0, 900.0)
    f.box("din_roof_neon", "neon_cyan", -8.0, 0.0, 336.0, 344.0, 2.0, 880.0)
    f.text("din_name", DINER_NAME, -11.0, 0.0, 378.0, 22.0, (235, 250, 255), yaw=180.0)
    # west door with steps onto the patio side
    f.box("din_door_glass", "glass", -W / 2.0 - 2.0, 0.0, 12.0, 222.0, 6.0, 150.0)
    f.box("din_door_frame_t", "black", -W / 2.0 - 2.0, 0.0, 222.0, 232.0, 10.0, 166.0)
    for sy in (-1.0, 1.0):
        f.box("din_door_frame_s", "black", -W / 2.0 - 2.0, sy * 80.0, 12.0, 232.0, 10.0, 8.0)
        f.box("din_handle", "chrome", -W / 2.0 - 8.0, sy * 20.0, 100.0, 140.0, 4.0, 4.0)
    f.box("din_step", "concrete", -W / 2.0 - 90.0, 0.0, -14.0, 6.0, 180.0, 260.0)
    # awning over the west front: sloped red and cream stripes on steel arms, falling from
    # the wall (local +x) out to the valance. Job 516: it was upside down (pitch -12 raised the
    # outer edge 31 cm above the wall and left the valance hanging 47 cm below it); pitch +6
    # drops the outer edge and the valance butts it.
    for i in range(9):
        py = -D / 2.0 - 40.0 + i * ((D + 80.0) / 9.0)
        mk = "red" if i % 2 == 0 else "cream"
        f.boxc("din_awning", mk, -W / 2.0 - 140.0, py + (D + 80.0) / 18.0, 225.0,
               300.0, (D + 80.0) / 9.0, 3.0, pitch=6.0)
    f.box("din_valance", "red", -W / 2.0 - 285.0, 0.0, 195.0, 209.0, 3.0, D + 80.0)
    # steel support arms under the awning, following its slope (pitch +6 like the panels)
    for py in (-300.0, -100.0, 100.0, 300.0):
        f.box("din_awning_arm", "steel", -990.0, py, 222.0, 226.0, 280.0, 8.0, pitch=6.0)
    # a warm soffit strip under the roof overhang over the field
    f.box("din_soffit", "warmstrip", -W / 2.0 - 30.0, 0.0, 224.0, 228.0, 20.0, D + 100.0)
    # interior: counter with stools, booths along the east wall, a back bar with bottles,
    # ceiling glow strips and one warm light (seen through the glass, never entered)
    f.box("din_counter", "steel", -200.0, 0.0, 12.0, 102.0, 120.0, 560.0)
    f.box("din_counter_top", "white", -200.0, 0.0, 102.0, 108.0, 140.0, 580.0)
    for i in range(7):
        py = -240.0 + i * 80.0
        f.cyl("din_stool_top", "red", -300.0, py, 70.0, 76.0, 17.0)
        f.cyl("din_stool_stem", "black", -300.0, py, 12.0, 70.0, 3.0)
    for i in range(4):
        py = -270.0 + i * 180.0
        f.box("din_booth_seat_a", "red", 550.0, py, 12.0, 46.0, 70.0, 120.0)
        f.box("din_booth_seat_b", "red", 700.0, py, 12.0, 46.0, 70.0, 120.0)
        f.box("din_booth_back_a", "red", 515.0, py, 12.0, 110.0, 10.0, 120.0)
        f.box("din_booth_back_b", "red", 735.0, py, 12.0, 110.0, 10.0, 120.0)
        f.box("din_booth_table", "white", 625.0, py, 62.0, 68.0, 80.0, 110.0)
    f.box("din_backbar", "black", 790.0, 0.0, 12.0, 226.0, 30.0, 700.0)
    for sz in (150.0, 190.0):
        f.box("din_shelf", "steel", 770.0, 0.0, sz, sz + 5.0, 40.0, 600.0)
        for i in range(10):
            f.cyl("din_bottle", "lens", 770.0, -270.0 + i * 60.0, sz + 5.0, sz + 30.0, 4.5)
    for px in (-400.0, 0.0, 400.0):
        f.box("din_ceiling_glow", "warmstrip", px, 0.0, 222.0, 228.0, 300.0, 20.0)
    # chrome pendants over the counter: a stem, a two-tier shade and a warm bulb
    for i in range(5):
        py = -240.0 + i * 120.0
        f.cyl("din_pend_stem", "black", -200.0, py, 214.0, 230.0, 1.2)
        f.cyl("din_pend_shade", "chrome", -200.0, py, 206.0, 214.0, 7.0)
        f.cyl("din_pend_shade", "chrome", -200.0, py, 200.0, 206.0, 11.0)
        f.ell("din_pend_bulb", "bulb_warm", -200.0, py, 198.0, 4.0, 4.0, 5.0)
    # a glass pie case on the counter, a lit jukebox by the door, a menu board over the back bar
    f.box("din_pie_case", "glass", -200.0, 120.0, 108.0, 140.0, 40.0, 30.0)
    f.box("din_pie", "cream", -200.0, 120.0, 108.0, 118.0, 30.0, 21.0)
    jf = f.sub(-650.0, -345.0, 0.0, 0.0)
    jf.box("din_juke_base", "chrome", 0.0, 0.0, 0.0, 70.0, 80.0, 60.0)
    jf.box("din_juke_body", "red", 0.0, 0.0, 70.0, 130.0, 76.0, 56.0)
    jf.ell("din_juke_arch", "red", 0.0, 0.0, 130.0, 38.0, 27.0, 20.0)
    jf.box("din_juke_glow", "warmstrip", 0.0, 29.0, 76.0, 122.0, 44.0, 2.0)
    f.box("din_menu", "sign_back", 806.0, 0.0, 120.0, 176.0, 4.0, 520.0)
    f.box("din_menu_face", "cream", 804.0, 0.0, 126.0, 170.0, 2.0, 500.0)
    f.light("din_light", 0.0, 0.0, 200.0, 260.0, 1500.0, (255, 200, 140))
    bump("diners")
    # patio south of the diner: pavers, tables, a fire pit ring, planters, string lights
    pf = Frame(b, f.ox, cy - D / 2.0 - 320.0, gz, 0.0)
    PW, PDH = 1500.0, 420.0
    pf.box("pat_slab", "pave", 0.0, 0.0, -4.0, 4.0, PW, PDH)
    # black and white checker tiles, 60 cm, 0.7 cm proud of the slab (no coplanar faces)
    for i in range(25):
        for j in range(7):
            pf.box("pat_tile", "black" if (i + j) % 2 else "white",
                   -PW / 2.0 + 30.0 + i * 60.0, -PDH / 2.0 + 30.0 + j * 60.0, 4.1, 4.7, 59.0, 59.0)
    pf.box("pat_edge", "stone", 0.0, PDH / 2.0, -4.0, 10.0, PW, 12.0)
    pf.box("pat_edge_s", "stone", 0.0, -PDH / 2.0, -4.0, 10.0, PW, 12.0)
    for i, px in enumerate((-450.0, -150.0, 150.0, 450.0)):
        table_set(pf, rng, px, -80.0, 4.0, umb_mk=("cream" if i % 2 else "navy"))
    # fire pit: an octagon stone ring, dark coals and an amber glow, benches round it
    for k in range(8):
        px, py = rel(0.0, 90.0, k * 45.0, 95.0, 0.0)
        pf.box("fp_stone", "stone", px, py, 4.0, 44.0, 75.0, 30.0, yaw=k * 45.0 + 22.5)
    pf.cyl("fp_coal", "trim", 0.0, 90.0, 4.0, 20.0, 80.0)
    pf.ell("fp_glow", "bulb_amber", 0.0, 90.0, 28.0, 60.0, 60.0, 18.0)
    for k in (-1.0, 1.0):
        bench(pf, k * 260.0, 90.0, 4.0, yaw=90.0 if k > 0 else 270.0, length=180.0)
    planter(pf, rng, -PW / 2.0 + 60.0, PDH / 2.0 - 60.0, 4.0)
    planter(pf, rng, PW / 2.0 - 60.0, PDH / 2.0 - 60.0, 4.0)
    # four string-light poles over the patio with two festoon spans
    tops = []
    for px, py in ((-PW / 2.0 + 40.0, -PDH / 2.0 + 40.0), (-PW / 2.0 + 40.0, PDH / 2.0 - 40.0),
                   (PW / 2.0 - 40.0, -PDH / 2.0 + 40.0), (PW / 2.0 - 40.0, PDH / 2.0 - 40.0)):
        string_pole(pf, px, py, 4.0)
        tops.append((f.ox + px, cy - D / 2.0 - 320.0 + py, gz + 464.0))
    festoon(b, *tops[0], *tops[1])
    festoon(b, *tops[2], *tops[3])
    f.light("pat_light", 0.0, -D / 2.0 - 320.0, 420.0, 220.0, 1200.0, (255, 205, 150))


# ------------------------------------------------------------------ booth, hut, marquee, fence
def build_booth(b, cx, cy, gz):
    """The ticket booth beside the entry lane: glass kiosk, roof sign, barrier arm."""
    f = Frame(b, cx, cy, gz, 0.0)
    f.box("tix_slab", "concrete", 0.0, 0.0, -4.0, 8.0, 300.0, 260.0)
    f.box("tix_base", "white", 0.0, 0.0, 8.0, 92.0, 280.0, 240.0)
    f.box("tix_glass", "glass", 0.0, 0.0, 92.0, 212.0, 260.0, 220.0)
    for sx in (-1.0, 1.0):
        f.box("tix_mull_x", "black", sx * 65.0, 0.0, 92.0, 212.0, 8.0, 224.0)
    for sy in (-1.0, 1.0):
        f.box("tix_mull_y", "black", 0.0, sy * 55.0, 92.0, 212.0, 264.0, 8.0)
    f.box("tix_roof", "black", 0.0, 0.0, 212.0, 230.0, 320.0, 280.0)
    f.box("tix_sign", "sign_back", 0.0, -122.0, 230.0, 290.0, 280.0, 10.0)
    f.text("tix_name", "TICKETS", 0.0, -129.0, 260.0, 16.0, (255, 220, 170), yaw=270.0)
    f.box("tix_counter", "steel", 0.0, -115.0, 92.0, 100.0, 200.0, 20.0)
    f.light("tix_light", 0.0, 0.0, 200.0, 120.0, 500.0, (255, 215, 170))
    # barrier arm across the entry lane (west of the booth): striped red and white
    f.box("tix_bar_post", "black", -260.0, 0.0, 0.0, 110.0, 14.0, 14.0)
    f.box("tix_bar_housing", "steel", -260.0, 0.0, 96.0, 118.0, 40.0, 30.0)
    for i in range(6):
        f.box("tix_bar", "red" if i % 2 == 0 else "white", -260.0 - 40.0 - i * 80.0, 0.0,
              100.0, 110.0, 78.0, 8.0)
    bump("ticket booths")


def build_hut(b, cx, cy, gz):
    """The projection hut behind the last row: a small block hut with a glowing
    projection window facing the screen and a door to the back."""
    f = Frame(b, cx, cy, gz, 0.0)
    f.box("hut_slab", "concrete", 0.0, 0.0, -4.0, 6.0, 520.0, 420.0)
    f.box("hut_walls", "white", 0.0, 0.0, 6.0, 296.0, 480.0, 380.0)
    f.box("hut_band", "black", 0.0, 0.0, 250.0, 266.0, 490.0, 390.0)
    f.box("hut_roof", "black", 0.0, 0.0, 296.0, 314.0, 540.0, 440.0)
    f.box("hut_window", "glow_warm", 0.0, 195.0, 180.0, 232.0, 220.0, 6.0)
    for sx in (-1.0, 1.0):
        f.box("hut_win_frame", "black", sx * 113.0, 195.0, 174.0, 238.0, 8.0, 10.0)
    f.box("hut_door", "steel", 0.0, -193.0, 6.0, 216.0, 110.0, 6.0)
    f.box("hut_door_step", "concrete", 0.0, -240.0, -4.0, 6.0, 160.0, 100.0)
    f.text("hut_name", "PROJECTION", 0.0, -191.0, 250.0, 10.0, (200, 200, 200), yaw=270.0)
    bump("projection huts")


def build_marquee(b, cx, cy, gz, feature_a, feature_b):
    """The roadside marquee pylon: two posts, a changeable board with the double feature."""
    f = Frame(b, cx, cy, gz, 0.0)
    for sx in (-1.0, 1.0):
        f.box("mq_post", "black", sx * 260.0, 0.0, -40.0, 560.0, 24.0, 24.0)
        f.box("mq_foot", "concrete", sx * 260.0, 0.0, -40.0, 6.0, 90.0, 90.0)
    f.box("mq_board", "sign_back", 0.0, 0.0, 560.0, 900.0, 700.0, 26.0)
    f.box("mq_board_face", "cream", 0.0, -14.0, 570.0, 890.0, 680.0, 2.0)
    f.box("mq_trim_top", "neon_amber", 0.0, 0.0, 900.0, 916.0, 720.0, 30.0)
    f.box("mq_trim_bot", "neon_amber", 0.0, 0.0, 544.0, 560.0, 720.0, 30.0)
    f.text("mq_name", SCREEN_NAME + " DRIVE-IN", 0.0, -16.0, 800.0, 20.0, (120, 20, 20),
           yaw=270.0)
    f.text("mq_feat", "TONITE " + feature_a, 0.0, -16.0, 730.0, 14.0, (120, 20, 20), yaw=270.0)
    f.text("mq_feat2", "+ " + feature_b, 0.0, -16.0, 680.0, 14.0, (120, 20, 20), yaw=270.0)
    f.box("mq_arrow", "neon_pink", 0.0, -16.0, 600.0, 616.0, 400.0, 2.0)
    # warm bulbs round the board's face
    for i in range(19):
        bx = -342.0 + i * 38.0
        f.ell("mq_bulb", "bulb_warm", bx, -16.0, 884.0, 3.0, 3.0, 3.0)
        f.ell("mq_bulb", "bulb_warm", bx, -16.0, 576.0, 3.0, 3.0, 3.0)
    for j in range(8):
        bz = 596.0 + j * 38.0
        f.ell("mq_bulb", "bulb_warm", -342.0, -16.0, bz, 3.0, 3.0, 3.0)
        f.ell("mq_bulb", "bulb_warm", 342.0, -16.0, bz, 3.0, 3.0, 3.0)
    f.light("mq_light", 0.0, -60.0, 760.0, 120.0, 700.0, (255, 215, 160))
    bump("marquees")


def fence_run(b, x0, y0, x1, y1, gz, gaps):
    """A black ranch fence between two points: posts every 4 m and two rails. gaps are
    (a0, a1) distances along the run left open (the entry and exit lanes)."""
    ln = math.hypot(x1 - x0, y1 - y0)
    if ln < 0.5:
        return
    yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
    n = max(2, int(round(ln / 400.0)))
    for i in range(n + 1):
        d = ln * i / n
        if any(a0 - 60.0 <= d <= a1 + 60.0 for a0, a1 in gaps):
            continue
        px, py = x0 + math.cos(math.radians(yaw)) * d, y0 + math.sin(math.radians(yaw)) * d
        b.box("fen_post", "black", px, py, gz + 55.0, 8.0, 8.0, 110.0)
    # rails in runs between the gaps
    edges = sorted([0.0] + [v for g in gaps for v in g] + [ln])
    for a, c in zip(edges[0::2], edges[1::2]):
        if c - a < 50.0:
            continue
        mx, my = x0 + math.cos(math.radians(yaw)) * (a + c) / 2.0, \
            y0 + math.sin(math.radians(yaw)) * (a + c) / 2.0
        for zh in (75.0, 105.0):
            b.box("fen_rail", "black", mx, my, gz + zh, c - a, 6.0, 6.0, yaw=yaw)
    bump("fence runs")


def hedge(b, x0, y0, x1, y1, gz, rng, gaps=()):
    """A clipped hedge between two points: overlapping leaf boxes with soil under them."""
    ln = math.hypot(x1 - x0, y1 - y0)
    if ln < 0.5:
        return
    yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
    ux, uy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    d = 0.0
    while d < ln:
        seg = min(300.0, ln - d)
        mid = d + seg / 2.0
        if any(a0 <= mid <= a1 for a0, a1 in gaps):
            d += seg
            continue
        px, py = x0 + ux * mid, y0 + uy * mid
        b.box("hdg_soil", "soil", px, py, gz - 2.0, seg, 90.0, 24.0, yaw=yaw)
        b.box("hdg_leaf", "leaf", px, py, gz + 62.0, seg + 30.0, 100.0, 110.0, yaw=yaw)
        b.box("hdg_top", "leaf2", px, py, gz + 108.0, seg, 80.0, 22.0, yaw=yaw)
        d += seg
    bump("hedges")


# ------------------------------------------------------------------ the lot
def build_lot(b, cx, cy, gz, rng, drop=0.0):
    """The lot itself: a dark asphalt pad with marked slots and drive lanes, grass round
    it, kerbs, entry/exit aprons to the south street, a fence, hedges and trees. drop is the
    ground spread under the site: the pad's base reaches the lowest ground, so nothing floats."""
    base = gz - drop - 60.0
    # grass surround first (its top 6 cm under the pad top: no flicker), then the pad
    b.box("lot_soil", "soil", cx, cy, (base + gz - 1.0) / 2.0, GRASS, GRASS, gz - 1.0 - base)
    b.box("lot_grass", "grass", cx, cy, gz - 1.0, GRASS, GRASS, 6.0)
    b.box("lot_base", "concrete", cx, cy, (base + gz - 2.0) / 2.0, PAD, PAD, gz - 2.0 - base)
    b.box("lot_pad", "asphalt", cx, cy, gz + 3.0, PAD, PAD, 10.0)
    pad_top = gz + 8.0
    # bay markings: slot lines each side of every slot, a centre aisle line per row gap
    for ry in ROWS_Y:
        for sx in SLOTS_X:
            for ox in (-200.0, 200.0):
                b.box("lot_slot_line", "white", cx + sx + ox, cy + ry, pad_top + 0.4,
                      4.0, 520.0, 0.8)
    for ry in (1150.0, 450.0, -250.0, -950.0):
        for i in range(13):
            px = cx - 1560.0 + i * 260.0
            b.box("lot_aisle_dash", "white", px, cy + ry, pad_top + 0.4, 120.0, 8.0, 0.8)
    # entry and exit aprons from the south block line to the pad: deep bases so they
    # never float, tops flush with the pad where they butt it edge to edge
    ah = 216.0 + drop
    for lx, tag in ((-1900.0, "in"), (-700.0, "out")):
        b.box(f"lot_apron_{tag}", "asphalt", cx + lx, cy - 3850.0, gz + 8.0 - ah / 2.0, 600.0, 1300.0, ah)
    # fence round the pad with gate gaps on the south for the lanes (gaps are distances
    # along the run from its west end: the lanes sit 1000..1600 and 2200..2800 along)
    E = EDGE
    south_gaps = ((E - 2200.0, E - 1600.0), (E - 1000.0, E - 400.0))
    fence_run(b, cx - E, cy + E, cx + E, cy + E, gz + 8.0, [])
    fence_run(b, cx - E, cy - E, cx + E, cy - E, gz + 8.0, [south_gaps[0], south_gaps[1]])
    fence_run(b, cx - E, cy - E, cx - E, cy + E, gz + 8.0, [])
    fence_run(b, cx + E, cy - E, cx + E, cy + E, gz + 8.0, [])
    # hedges inside the north and side fences
    hedge(b, cx - E + 150.0, cy + E - 150.0, cx + E - 150.0, cy + E - 150.0, gz + 8.0, rng)
    hedge(b, cx - E + 150.0, cy - E + 150.0, cx - E + 150.0, cy + E - 150.0, gz + 8.0, rng)
    hedge(b, cx + E - 150.0, cy - E + 150.0, cx + E - 150.0, cy + E - 150.0, gz + 8.0, rng)
    # trees along the west and north grass, standing on the grass top (gz + 2)
    for i, (tx, ty) in enumerate(((-3600.0, 1800.0), (-3600.0, 600.0), (-3600.0, -600.0),
                                  (-3600.0, -1800.0), (-1800.0, 3600.0), (0.0, 3650.0),
                                  (1800.0, 3600.0), (3600.0, 1800.0))):
        tree(Frame(b, 0.0, 0.0, 0.0, 0.0).sub(cx + tx, cy + ty, 0.0, gz + 2.0),
             rng, 0.0, 0.0, 0.0, s=0.9 + 0.1 * (i % 3))
    return pad_top


# ------------------------------------------------------------------ siting
def candidate_blocks():
    """Ring-3 blocks at the city's outer south edge, cinema first (a drive-in belongs with
    the movies), then the resort. S10 rows sit on the south edge road."""
    out = []
    for district, rows in (("cinema", ("S10", "S9")), ("resort", ("S10", "S9"))):
        try:
            blocks = OP.district_blocks(district)
        except Exception as e:  # noqa: BLE001
            log(f"skip district {district}: {e}")
            continue
        for row in rows:
            for blk in sorted((x for x in blocks if x.endswith("-" + row)), key=OP.seed):
                out.append((district, blk))
    return out


def try_block(b, clear, district, block, rng):
    """Try the block as the drive-in site. Returns (cx, cy, gz, ground spread) or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    # the grass (44 m each way), the fence and site dressing, and the entry aprons which
    # run to the block's south line must all stay on the block (50 cm of slack)
    if not (cx - 4400.0 >= x0 - 50.0 and cx + 4400.0 <= x1 + 50.0
            and cy - 4500.0 >= y0 - 50.0 and cy + 3650.0 <= y1 + 50.0):
        log(f"skip {block} ({district}): site does not fit inside the block")
        return None
    for qx, qy in ((cx - 3200.0, cy + 2500.0), (cx + 3200.0, cy + 2500.0),
                   (cx - 3200.0, cy - 3200.0), (cx + 3200.0, cy - 3200.0),
                   (cx, cy), (cx - 1900.0, cy - 3850.0), (cx - 700.0, cy - 3850.0),
                   (cx + 200.0, cy - 3300.0)):
        if keepout(qx, qy):
            log(f"skip {block} ({district}): inside the River Walk keep-out")
            return None
    pts = [(cx - 3200.0, cy - 3200.0), (cx + 3200.0, cy - 3200.0),
           (cx - 3200.0, cy + 3200.0), (cx + 3200.0, cy + 3200.0), (cx, cy),
           (cx, cy + 2500.0), (cx - 1900.0, cy - 3850.0), (cx - 700.0, cy - 3850.0),
           (cx + 200.0, cy - 3300.0), (cx + 2100.0, cy - 2100.0),
           (cx - 4300.0, cy + 4300.0), (cx + 4300.0, cy + 4300.0),
           (cx - 4300.0, cy - 4300.0), (cx + 4300.0, cy - 4300.0),
           (cx, cy + 4300.0), (cx - 4300.0, cy), (cx + 4300.0, cy)]
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {block} ({district}): no land at ({qx:.0f}, {qy:.0f})")
            return None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {block} ({district}): ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        return None
    gz = max(zs)
    drop = gz - min(zs)
    # one box over the whole site (lawn, lot, aprons, marquee, outer trees), down past the
    # lot's base to the lowest ground, so the drive-in never lands on another job's pieces
    if not clear.is_clear(cx - SITE_X, cx + SITE_X, cy - SITE_Y0, cy + SITE_Y1, min(zs) - 300.0,
                           gz + 2100.0, what=f"drive-in {block} ({district})"):
        return None
    return (cx, cy, gz, drop)


def build_drivein(b, cx, cy, gz, drop, rng, district, block):
    """Everything on the lot, in world coords round (cx, cy) with lot top gz + 8. drop is the
    ground spread under the site, so the pad, lawn and aprons reach the lowest ground."""
    pad_top = build_lot(b, cx, cy, gz, rng, drop)
    lot = Frame(b, cx, cy, pad_top, 0.0)
    # screen at the north end, facing the field
    build_screen(b, cx, cy, pad_top)
    # the field: five rows of six classics facing the screen (+y), speaker posts, stops
    paints = list(PAINTS)
    rng.shuffle(paints)
    for r, ry in enumerate(ROWS_Y):
        for s, sx in enumerate(SLOTS_X):
            paint = paints[(r * len(SLOTS_X) + s) % len(paints)]
            paint2 = paints[(r + s + 2) % len(paints)]
            if paint2 == paint:
                paint2 = "white"
            convertible = rng.random() < 0.3
            # a degree or two of crooked parking, like a real field of cars
            jx, jyaw = (rng.uniform(-15.0, 15.0), rng.uniform(-2.0, 2.0))
            classic_car(b, cx + sx + jx, cy + ry - 40.0, pad_top, 90.0 + jyaw, paint, paint2,
                        convertible, rng)
            speaker_post(lot, sx + 260.0, ry - 40.0, 0.0)
            wheel_stop(lot, sx + jx, ry + 150.0, 0.0)
    # string lights down both field edges
    for ex in (-2200.0, 2200.0):
        tops = []
        for i, py in enumerate((1900.0, 1100.0, 300.0, -500.0, -1300.0)):
            string_pole(lot, ex, py, 0.0)
            tops.append((cx + ex, cy + py, pad_top + 460.0))
        for a, c in zip(tops, tops[1:]):
            festoon(b, *a, *c)
        b.light("field_light", cx + ex * 0.55, cy + 300.0, pad_top + 420.0, 180.0, 1600.0,
                (255, 214, 170))
    # diner east, ticket booth west, projection hut centre-south, marquee by the street
    build_diner(b, cx + 2100.0, cy - 2100.0, pad_top, rng)
    build_booth(b, cx - 1450.0, cy - 2500.0, pad_top)
    build_hut(b, cx, cy - 2150.0, pad_top)
    feats = rng.sample(FEATURES, 2)
    build_marquee(b, cx + 200.0, cy - 3300.0, pad_top, feats[0], feats[1])
    # restrooms west: a small white block with a black band, vents and a warm door light
    rf = Frame(b, cx - 2300.0, cy - 2000.0, pad_top, 0.0)
    rf.box("wc_slab", "concrete", 0.0, 0.0, -4.0, 6.0, 700.0, 500.0)
    rf.box("wc_walls", "white", 0.0, 0.0, 6.0, 280.0, 660.0, 460.0)
    rf.box("wc_band", "black", 0.0, 0.0, 240.0, 258.0, 670.0, 470.0)
    rf.box("wc_roof", "black", 0.0, 0.0, 280.0, 296.0, 700.0, 500.0)
    rf.box("wc_door", "steel", 150.0, 233.0, 6.0, 216.0, 110.0, 6.0)
    rf.box("wc_door_glow", "warmstrip", 150.0, 236.0, 216.0, 226.0, 110.0, 4.0)
    rf.box("wc_vent", "steel", -180.0, 0.0, 296.0, 340.0, 60.0, 60.0)
    rf.text("wc_sign", "RESTROOMS", 0.0, 236.0, 262.0, 10.0, (220, 220, 220), yaw=90.0)
    bump("restrooms")
    log(f"built {SCREEN_NAME} drive-in on {block} ({district}) at ({cx:.0f}, {cy:.0f}, lot {pad_top:.0f})")


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing material stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    placed = None
    for district, block in candidate_blocks():
        rng = random.Random(OP.seed("pdix-" + block))
        at = try_block(batch, clear, district, block, rng)
        if at is None:
            SKIPPED.append(f"{block} ({district})")
            continue
        cx, cy, gz, drop = at
        snap = dict(COUNT)
        trial = Batch()
        try:
            build_drivein(trial, cx, cy, gz, drop, rng, district, block)
        except Exception as e:  # noqa: BLE001
            COUNT.clear()
            COUNT.update(snap)
            SKIPPED.append(f"{block} ({district}) failed")
            log(f"drive-in FAILED on {block} ({district}), nothing from it kept: "
                f"{e}\n{traceback.format_exc()[-1200:]}")
            continue
        batch.merge(trial)
        clear.claim(cx - SITE_X, cx + SITE_X, cy - SITE_Y0, cy + SITE_Y1, gz - drop - 300.0,
                    gz + 2100.0)
        placed = (district, block, cx, cy)
        break
    if placed is None:
        log("no ring-3 block had room for the drive-in; nothing built")
        SKIPPED.append("all candidate blocks")

    batch.flush()
    if placed is not None:
        log(f"drive-in built: 1 on {placed[1]} ({placed[0]})")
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
