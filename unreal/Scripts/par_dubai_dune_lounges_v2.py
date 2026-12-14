"""par_dubai_dune_lounges_v2: Dune lounges (requeued, job 1076 of the office swarm).

SWARM.md job table, row 1076, word for word:
"| 1076 | `par_dubai_dune_lounges_v2` | Dune lounges (requeued): carpeted majlis tents on sand
with lanterns, fire bowls and low sofas | `pddl2x_` | `City/Paradise/DubaiDuneLounges2` |  | open |"

Governing rules (RULES.md, SWARM.md city build-out and the paradise-layer add-only sections):
additions only, own prefix and folder, `city_clear.Clearance` before every piece, stand on
`clear.ground(x, y)`, skip and log where that finds nothing usable; invented names, no people,
no real brands, no browns on furniture; never Ryan's tower or the office, never inside another
job's footprint, clear of the River Walk keep-out. No final pass.

What it builds (label prefix pddl2x_, folder City/Paradise/DubaiDuneLounges2; engine shapes
and existing project materials/meshes only, no new assets, nothing hidden, nothing removed
except its own prefix):
- One dune lounge on the first fitting desert-edge ring 3 block tried in order (A-S10,
  E-S10, D-S9, C-S9, B-S9, A-S9, K-S9, J-S9, I-S10, H-S10, J-S10, D-S10, K-S10, K-N9: the
  dry southern and western edges, the par_dune_buggy_park precedent). A 68 x 52 m sand pad
  centred in its 90 m block (the sand apron stops 4 m inside the block line, off the
  avenues), traced dry ground everywhere under it (spread at most 300 cm), clear of every
  existing building with `city_clear.Clearance`, and clear of the River Walk keep-out. A
  block with no land, water under it, or too much slope is logged and the next is tried.
  Nothing is built if no block clears.
- Three carpeted majlis tents on sand around a central carpet court: open fronts with
  tied-back curtains, pitched cream canvas roofs with a ridge roll, eave valances, dark
  poles, back guys to brass stakes, a layered rug inside each (cream field, navy border),
  and a hanging glass lantern under each ridge. Inside every tent, low sofas in a U
  (charcoal bases, cream cushions, navy/teal pillows, no browns) facing inward, a low
  brass-tray table with a teapot and cups, and floor cushions at the front.
- The central court on layered carpets (navy base, teal border, charcoal inner field,
  cream medallions): two steel fire bowls with brass rims, stone rings, crossed charred
  logs, embers and still flame cones, ringed by floor cushions and low side tables;
  ground lanterns round the bowls, festoon poles with sagging bulb wires round the court.
- A south entry gate signed "DUNE MAJLIS" on stone pylons with lit caps, stepping stones
  to the court, a TEA BAR kiosk (counter with stools, back shelves with lit bottles,
  hanging lanterns, lit sign), palms in stone planters, desert shrubs, low dune mounds
  sunk into the pad at the corners, and capped warm shadowless point lights (the rest is
  emissive). No people, no real brands, invented names only.

Safety: the ONLY actors ever destroyed are pddl2x_* from a previous run of this script, and
that happens only after every reused asset path has loaded (a missing asset stops the run
first). Nothing existing is moved, hidden, re-materialled or deleted. Every spot passes
`city_clear.Clearance.is_clear` before it is built, and the whole claimed site is claimed
after building.

Run in the live editor (PC session only):
    py "Scripts/par_dubai_dune_lounges_v2.py"
Log: par_dubai_dune_lounges_v2.txt next to this script. Never saves. Safe to re-run.
Units are centimetres, z is up.
Model: Muse Ember 1.1 (Muse Spark family, free model)
"""

import math
import os
import random
import sys
import traceback

import unreal

_F = globals().get("__file__")
HERE = os.path.dirname(os.path.abspath(_F)) if _F else os.getcwd()
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import city_plan as CP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

try:
    import rw_keepout as RWK  # noqa: E402
except Exception:  # noqa: BLE001
    RWK = None

P = "pddl2x_"
FOLDER = "City/Paradise/DubaiDuneLounges2"

PD = "/Game/Bay/ParkDetail/"
BAY = "/Game/Bay/"
PLZ = "/Game/City/Plazas/"
LX = "/Game/City/StreetLife/"
SF = "/Game/City/Storefronts/"
SG = "/Game/City/Signage/"
GD = "/Game/City/Grid/"
RWL = "/Game/City/RiverWalk/Lounges/"
# Existing materials only, first choice first. All paths verified in the finished scripts
# under unreal/Scripts (par_dune_buggy_park.py, par_beach_bonfire_lounges.py, par_glamping.py).
# A key with nothing loadable stops the run before anything is destroyed. No browns on
# furniture: charcoal bases, cream/ivory cushions, navy/teal/sage cloth.
MATS = {
    "sand": [BAY + "M_Bay_Sand", SF + "MI/MI_SF_Sand"],
    "sand_track": [LX + "M_Lifex_Soil", GD + "MI_Grid_Soil"],
    "soil": [PLZ + "M_PLZ_Soil", GD + "MI_Grid_Soil"],
    "stone": [PLZ + "M_PLZ_Stone"],
    "stonewhite": [BAY + "MI_Bay_StoneWhite", PLZ + "M_PLZ_White"],
    "white": [PLZ + "M_PLZ_White"],
    "concrete": [PLZ + "M_PLZ_Concrete"],
    "black": [LX + "M_Lifex_Black"],
    "darkmetal": [PLZ + "M_PLZ_DarkMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "M_SF_BrassGold"],
    "glass": [SF + "M_SF_Glass"],
    "bottle": [SF + "M_SF_Bottle"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "glow_warm": [SG + "M_SGN_GlowWarm"],
    "paint": [GD + "MI_Grid_PaintWhite"],
    "cream": [LX + "M_Lifex_UmbCream"],
    "navy": [LX + "M_Lifex_UmbNavy"],
    "sage": [LX + "M_Lifex_UmbSage"],
    "teal": [LX + "M_Lifex_AwningTeal"],
    "charcoal": [RWL + "M_RWL_Charcoal"],
    "ivory": [RWL + "M_RWL_Ivory"],
    "linen": [RWL + "M_RWL_Linen"],
    "planter": [LX + "M_Lifex_PlanterStone"],
}
MESHES = {
    "palm": "/Game/Exterior/Props/SM_ext_palm",
    "shrub": "/Game/Exterior/Props/SM_ext_shrub",
}
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"

CLUB_NAME = "DUNE MAJLIS"
EDGE_BLOCKS = ["A-S10", "E-S10", "D-S9", "C-S9", "B-S9", "A-S9", "K-S9", "J-S9",
               "I-S10", "H-S10", "J-S10", "D-S10", "K-S10", "K-N9"]

SITE_W, SITE_D = 6800.0, 5200.0   # the lounge sand pad, 68 x 52 m
FLAT_TOL = 300.0                   # max traced ground spread under a site (cm)
WATER_TOL = 5.0
MAX_LIGHTS = 14

# Central carpet court (local frame, centre 0,0): layered tops, never coplanar.
COURT_W, COURT_D = 3600.0, 2600.0
COURT_TOP = 5.2                    # inner charcoal field top, above the pad top (local z 0)
TENT_RUG_TOP = 2.6                 # tent rug cream-field top

# Majlis tent sizes (local of each tent frame: +lx is the open front, ly across).
TENT_W, TENT_D = 900.0, 750.0      # canopy width (ly) and depth (lx)
TENT_EAVE, TENT_RIDGE = 240.0, 380.0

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
CONE = "/Engine/BasicShapes/Cone"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials and meshes only. A key with nothing loadable stops the run
    before anything is destroyed (RULES.md checklist item 8)."""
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
    for key, path in MESHES.items():
        if not eal.does_asset_exist(path) or unreal.load_asset(path) is None:
            raise RuntimeError(f"required mesh missing: {key} {path}")
    if not eal.does_asset_exist(TEXT_MAT):
        raise RuntimeError(f"required asset missing: {TEXT_MAT}")
    log(f"materials: {len(M)} existing materials and {len(MESHES)} existing meshes loaded, none created")


def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


def ism_actor(label, mesh, mat, transforms, shadow=True):
    """One actor carrying every instance of one mesh and material (an InstancedStaticMeshComponent)."""
    sm = unreal.load_asset(mesh)
    if sm is None:
        log(f"mesh {mesh} did not load: {label} skipped")
        return None
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # first: a failure below still leaves a pddl2x_ actor to clean up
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
    for _m in comp.get_materials():                                   # Map Check: ISM use flagged, or it warns
        if _m is not None:
            try:
                base = _m.get_base_material()
            except Exception:  # noqa: BLE001
                continue
            if base is not None and base.get_path_name() not in _flagged:
                _flagged.add(base.get_path_name())
                try:
                    mel.set_base_material_usage(base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                except Exception as e:  # noqa: BLE001
                    log(f"  note: ISM usage not flagged on {base.get_name()}: {e}")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


NO_SHADOW = ("glow", "bulb", "glass", "paint", "flame", "ember")


class Batch:
    """Queues instances by (part label, mesh, material key), plus text signs and lights.
    flush() makes one ISM actor per queue (the par_dune_buggy_park.py pattern)."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _put(self, label, mesh, mk, t):
        if mk is not None and mk not in MATS:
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

    def mesh(self, label, key, x, y, z, yaw, scale):
        self._put(label, MESHES[key], None,
                  xform(x, y, z, yaw, 0.0, 0.0, scale, scale, scale))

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
            shadow = not (mk and any(w in mk for w in NO_SHADOW))
            ism_actor(f"{label}_{mk or 'mesh'}_{mesh.rsplit('/', 1)[-1]}", mesh,
                      M[mk] if mk else None, ts, shadow)
            n += len(ts)
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log(f"instanced {n} pieces in {len(self.q)} actors; {len(self.texts)} signs; {len(self.lights)} lights")
        self.q, self.texts, self.lights = {}, [], []


_text_mat = [None, False]   # (asset, tried): loaded once, then reused for every sign


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (0 faces +x, 90 faces +y)."""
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
    if not _text_mat[1]:
        _text_mat[1] = True
        if eal.does_asset_exist(TEXT_MAT):
            _text_mat[0] = unreal.load_asset(TEXT_MAT)
    if _text_mat[0] is not None:
        try:
            c.set_editor_property("text_material", _text_mat[0])
        except Exception:  # noqa: BLE001
            pass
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
    """A local frame: lx forward (+x at yaw 0), ly left (+y at yaw 0), z up from oz.
    Parts take z0..z1 (heights above the frame) unless *c (a centre height)."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw

    def world(self, lx, ly):
        return rel(self.ox, self.oy, self.yaw, lx, ly)

    def box(self, label, mk, lx, ly, z0, z1, sx, sy, yaw=0.0, pitch=0.0, roll=0.0):
        x, y = self.world(lx, ly)
        self.b.box(label, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0,
                   self.yaw + yaw, pitch, roll)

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

    def bar(self, label, mk, lx0, ly0, z0, lx1, ly1, z1, thick):
        """A straight square beam between two local points (tent guy ropes)."""
        x0, y0 = self.world(lx0, ly0)
        x1, y1 = self.world(lx1, ly1)
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        hl = math.hypot(dx, dy)
        ln = math.hypot(hl, dz)
        if ln < 0.5 or thick < 0.5:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = -math.degrees(math.atan2(dz, hl)) if hl > 0.01 else (90.0 if dz < 0 else -90.0)
        self.b.box(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, self.oz + (z0 + z1) / 2.0,
                   ln, thick, thick, yaw, pitch)

    def cone(self, label, mk, lx, ly, z0, z1, r, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.cone(label, mk, x, y, self.oz + (z0 + z1) / 2.0, z1 - z0, r, self.yaw + yaw)

    def ell(self, label, mk, lx, ly, zc, rx, ry, rz, yaw=0.0):
        x, y = self.world(lx, ly)
        self.b.ell(label, mk, x, y, self.oz + zc, rx, ry, rz, self.yaw + yaw)

    def mesh(self, label, key, lx, ly, z, yaw, scale):
        x, y = self.world(lx, ly)
        self.b.mesh(label, key, x, y, self.oz + z, self.yaw + yaw, scale)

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
    z = clear.ground(x, y)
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
def low_sofa(f, lx, ly, z0, yaw, pillow="navy"):
    """A low majlis sofa facing local +lx of its own frame: charcoal base, arms and low
    back on the -lx side, cream seat and back cushions, two throw pillows."""
    sf = f.sub(lx, ly, yaw, z0)
    sf.box("sofa_base", "charcoal", 0.0, 0.0, 0.0, 30.0, 90.0, 230.0)
    sf.box("sofa_back", "charcoal", -38.0, 0.0, 28.0, 72.0, 16.0, 230.0)
    sf.box("sofa_arm", "charcoal", 0.0, -108.0, 30.0, 58.0, 90.0, 16.0)
    sf.box("sofa_arm", "charcoal", 0.0, 108.0, 30.0, 58.0, 90.0, 16.0)
    sf.box("sofa_seat", "cream", 8.0, 0.0, 30.0, 48.0, 74.0, 196.0)
    sf.box("sofa_backcush", "cream", -26.0, 0.0, 48.0, 70.0, 12.0, 196.0)
    sf.box("sofa_pillow", pillow, -14.0, -56.0, 48.0, 72.0, 22.0, 74.0, yaw=8.0)
    sf.box("sofa_pillow_b", "cream" if pillow == "navy" else "navy", -14.0, 56.0, 48.0, 72.0, 22.0, 74.0, yaw=-8.0)
    bump("low sofas")


def floor_cushion(f, lx, ly, z0, yaw, mk):
    """A square floor cushion on a low charcoal plinth, dressed with a top pad."""
    cf = f.sub(lx, ly, yaw, z0)
    cf.box("cush_plinth", "charcoal", 0.0, 0.0, 0.0, 14.0, 78.0, 78.0)
    cf.box("cush_body", mk, 0.0, 0.0, 14.0, 32.0, 84.0, 84.0)
    cf.box("cush_top", "cream" if mk != "cream" else "navy", 0.0, 0.0, 32.0, 38.0, 64.0, 64.0)
    bump("floor cushions")


def low_table(f, lx, ly, z0):
    """A low round tray table: stonewhite top, dark leg, a brass tray with a teapot and cups."""
    f.cyl("ltab_top", "stonewhite", lx, ly, z0 + 42.0, z0 + 48.0, 58.0)
    f.cyl("ltab_leg", "darkmetal", lx, ly, z0, z0 + 42.0, 6.0)
    f.cyl("ltab_foot", "black", lx, ly, z0 - 1.0, z0 + 4.0, 28.0)
    f.cyl("ltab_tray", "brass", lx, ly, z0 + 48.0, z0 + 51.0, 40.0)
    f.ell("ltab_teapot", "brass", lx - 10.0, ly, z0 + 60.0, 15.0, 15.0, 11.0)
    f.cyl("ltab_teapot_lid", "darkmetal", lx - 10.0, ly, z0 + 69.0, z0 + 73.0, 5.0)
    for dx, dy in ((16.0, -14.0), (18.0, 12.0), (-2.0, 22.0)):
        f.cyl("ltab_cup", "cream", lx + dx, ly + dy, z0 + 51.0, z0 + 58.0, 5.0)
    bump("low tables")


def ground_lantern(f, lx, ly, z0, with_light=False):
    """A standing lantern on the sand: dark base, four corner posts, a warm bulb under a cap."""
    f.cyl("lant_base", "darkmetal", lx, ly, z0 - 2.0, z0 + 6.0, 18.0)
    for a in (-12.0, 12.0):
        for b in (-12.0, 12.0):
            f.box("lant_post", "black", lx + a, ly + b, z0 + 6.0, z0 + 44.0, 3.5, 3.5)
    f.ell("lant_bulb", "bulb_warm", lx, ly, z0 + 26.0, 9.0, 9.0, 12.0)
    f.box("lant_cap", "darkmetal", lx, ly, z0 + 44.0, z0 + 52.0, 34.0, 34.0)
    f.cone("lant_top", "brass", lx, ly, z0 + 52.0, z0 + 64.0, 13.0)
    bump("lanterns")
    if with_light:
        f.light("lant_light", lx, ly, z0 + 30.0, 18.0, 650.0, (255, 196, 140))


def hanging_lantern(g, lx, ly, z_top):
    """A glass hanging lantern under a point at z_top: cord, brass cone cap, lit globe, finial."""
    g.cyl("hang_cord", "black", lx, ly, z_top - 46.0, z_top, 1.6)
    g.cone("hang_cap", "brass", lx, ly, z_top - 58.0, z_top - 44.0, 15.0)
    g.ell("hang_glass", "glass", lx, ly, z_top - 72.0, 11.0, 11.0, 14.0)
    g.ell("hang_bulb", "bulb_warm", lx, ly, z_top - 72.0, 5.0, 5.0, 7.0)
    g.ell("hang_finial", "brass", lx, ly, z_top - 90.0, 4.0, 4.0, 6.0)
    bump("hanging lanterns")


def palm_at(f, rng, lx, ly, z0, scale=None):
    """A palm in a low round stone planter ring, with a shrub beside it."""
    s = scale or rng.uniform(0.95, 1.3)
    f.cyl("palm_ring", "planter", lx, ly, z0, z0 + 16.0, 78.0)
    f.cyl("palm_soil", "soil", lx, ly, z0 + 16.0, z0 + 20.0, 66.0)
    f.mesh("palm", "palm", lx, ly, z0 + 18.0, rng.uniform(0.0, 360.0), s)
    f.mesh("shrub", "shrub", lx + 110.0, ly + 45.0, z0, rng.uniform(0.0, 360.0),
           rng.uniform(0.55, 0.75))
    bump("palms")


def shrub_at(f, rng, lx, ly, z0, scale=0.8):
    f.mesh("shrub", "shrub", lx, ly, z0, rng.uniform(0.0, 360.0), scale * rng.uniform(0.9, 1.15))
    bump("shrubs")


def festoon(f, lx0, ly0, z0, lx1, ly1, z1, sag=60.0, step=280.0):
    """A sagging wire with warm bulbs between two local-frame points (above head height)."""
    x0, y0 = f.world(lx0, ly0)
    x1, y1 = f.world(lx1, ly1)
    wz0, wz1 = f.oz + z0, f.oz + z1
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                    wz0 + (wz1 - wz0) * t - sag * 4.0 * t * (1.0 - t)))
    b = f.b
    for a, c in zip(pts, pts[1:]):
        dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        hl = math.hypot(dx, dy)
        if hl < 0.5:
            continue
        b.box("fest_wire", "black", (a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0,
              math.hypot(hl, dz), 1.2, 1.2, math.degrees(math.atan2(dy, dx)),
              -math.degrees(math.atan2(dz, hl)))
    for pt in pts[1:-1]:
        b.cyl("fest_holder", "black", pt[0], pt[1], pt[2] - 4.0, 7.0, 1.2)
        b.ell("fest_bulb", "bulb_warm", pt[0], pt[1], pt[2] - 11.0, 4.0, 4.0, 5.5)
    bump("festoon spans")


# ------------------------------------------------------------------ fire bowls
def fire_bowl(f, cx, cy, rng):
    """One steel fire bowl on the court carpet (inner field top COURT_TOP): stone disc,
    stone ring, crossed charred logs, embers and still flame cones. Stands on the carpet."""
    z0 = COURT_TOP
    f.cyl("fire_disc", "stone", cx, cy, z0, z0 + 10.0, 175.0)
    f.cyl("fire_bowl", "darkmetal", cx, cy, z0 + 8.0, z0 + 52.0, 98.0)
    f.cyl("fire_rim", "brass", cx, cy, z0 + 50.0, z0 + 58.0, 106.0)
    f.cyl("fire_char", "black", cx, cy, z0 + 56.0, z0 + 63.0, 86.0)
    for i in range(10):
        a = math.radians(i * 36.0 + 10.0)
        rr = 138.0 + rng.uniform(-4.0, 4.0)
        s = rng.uniform(0.92, 1.08)
        f.boxc("fire_stone", "stonewhite", cx + rr * math.cos(a), cy + rr * math.sin(a),
               z0 + 16.0, 36.0 * s, 56.0 * s, 26.0 * s, yaw=math.degrees(a) + 90.0)
        bump("fire stones")
    for ang in (20.0, 80.0, 140.0):
        f.rod("fire_log", "black", cx, cy, z0 + 72.0, 130.0, 9.0, yaw=ang, pitch=90.0)
        bump("fire logs")
    for i in range(6):
        a = math.radians(i * 60.0 + rng.uniform(-8.0, 8.0))
        f.ell("fire_ember", "bulb_amber", cx + 44.0 * math.cos(a), cy + 44.0 * math.sin(a),
              z0 + 66.0, 10.0, 8.0, 5.0)
        bump("fire embers")
    f.cone("flame_outer", "bulb_amber", cx, cy, z0 + 62.0, z0 + 132.0, 24.0)
    f.cone("flame_inner", "bulb_warm", cx + 5.0, cy - 4.0, z0 + 62.0, z0 + 108.0, 13.0)
    bump("flames", 2)
    bump("fire bowls")
    f.light("fire_light", cx, cy, z0 + 190.0, 42.0, 950.0, (255, 166, 96))


# ------------------------------------------------------------------ majlis tents
def majlis_tent(f, cx, cy, yaw, rug_mk, pillow_mk):
    """One carpeted majlis tent centred at (cx, cy) with its open front facing local +lx:
    pitched cream canvas roof, layered rug, U of low sofas round a tray table, floor
    cushions, a hanging lantern and a MAJLIS front sign. Stands on the sand pad (z 0)."""
    g = f.sub(cx, cy, yaw, 0.0)
    half, dep = TENT_W / 2.0, TENT_D / 2.0
    # layered rug on the sand: cream field, navy border strips on top (no shared planes)
    g.box("tent_rug", "cream", 0.0, 0.0, 0.6, TENT_RUG_TOP, TENT_D - 60.0, TENT_W - 60.0)
    for sgn in (-1.0, 1.0):
        g.box("tent_rugedge", rug_mk, 0.0, sgn * (TENT_W / 2.0 - 48.0), TENT_RUG_TOP + 0.4,
              TENT_RUG_TOP + 1.6, TENT_D - 84.0, 28.0)
        g.box("tent_rugedge", rug_mk, sgn * (TENT_D / 2.0 - 48.0), 0.0, TENT_RUG_TOP + 0.4,
              TENT_RUG_TOP + 1.6, 28.0, TENT_W - 150.0)
    zr = TENT_RUG_TOP
    # corner poles and brass collars
    for px in (-(dep - 30.0), dep - 30.0):
        for py in (-(half - 20.0), half - 20.0):
            g.cyl("tent_pole", "darkmetal", px, py, zr, TENT_EAVE - 6.0, 7.5)
            g.cyl("tent_collar", "brass", px, py, zr + 120.0, zr + 128.0, 9.5)
    # pitched canvas roof: two planes rolled about lx, meeting at the ridge roll
    eave, ridge = TENT_EAVE, TENT_RIDGE
    run, rise = half - 6.0, ridge - eave
    plen = math.sqrt(run * run + rise * rise)
    ang = math.degrees(math.atan2(rise, run))
    zc = eave + rise / 2.0
    for sgn in (-1.0, 1.0):
        g.boxc("tent_roof", "cream", 0.0, sgn * run / 2.0, zc, dep * 2.0 + 170.0, plen + 30.0, 4.0,
               roll=-sgn * ang)
        # navy seam battens floating 1 cm over the canvas along the slope
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        for xs in (-dep + 60.0, -dep / 2.0, 0.0, dep / 2.0, dep - 60.0):
            g.boxc("tent_seam", rug_mk, xs, sgn * (run / 2.0 + sa * 3.0), zc + ca * 3.0,
                   2.0, plen + 22.0, 1.6, roll=-sgn * ang)
        # eave valance hanging under the roof edge, with a navy trim line
        g.box("tent_valance", "cream", 0.0, sgn * (run + 14.0), eave - 38.0, eave - 4.0,
              dep * 2.0 + 170.0, 2.4)
        g.box("tent_valtrim", rug_mk, 0.0, sgn * (run + 15.0), eave - 40.0, eave - 34.0,
              dep * 2.0 + 170.0, 2.8)
    g.rod("tent_ridge", rug_mk, 0.0, 0.0, ridge + 4.0, dep * 2.0 + 200.0, 11.0, pitch=90.0)
    for sgn in (-1.0, 1.0):
        g.ell("tent_finial", "brass", sgn * (dep + 100.0), 0.0, ridge + 4.0, 9.0, 9.0, 9.0)
    # front valance over the opening
    g.box("tent_fvalance", "cream", dep + 78.0, 0.0, eave - 40.0, eave - 4.0, 2.4, TENT_W + 40.0)
    g.box("tent_fvaltrim", rug_mk, dep + 79.5, 0.0, eave - 42.0, eave - 36.0, 2.8, TENT_W + 40.0)
    # back wall and low side walls with linen mesh windows above them
    g.box("tent_back", "cream", -(dep - 4.0), 0.0, zr - 2.0, eave - 8.0, 12.0, TENT_W - 24.0)
    g.box("tent_backband", rug_mk, -(dep - 4.0), 0.0, zr, zr + 34.0, 14.0, TENT_W - 24.0)
    for sgn in (-1.0, 1.0):
        g.box("tent_sidewall", "cream", 0.0, sgn * (half - 4.0), zr - 2.0, zr + 100.0,
              TENT_D - 16.0, 10.0)
        g.box("tent_sidecap", "darkmetal", 0.0, sgn * (half - 4.0), zr + 100.0, zr + 109.0,
              TENT_D - 16.0, 18.0)
        g.box("tent_win", "linen", 0.0, sgn * (half - 5.0), zr + 116.0, zr + 168.0,
              TENT_D - 190.0, 2.0)
        # tied-back front curtains at the open front corners
        g.box("tent_curtain", "cream", dep - 10.0, sgn * (half - 66.0), zr, eave - 10.0, 3.0, 104.0)
        g.box("tent_curtie", "brass", dep - 10.0, sgn * (half - 66.0), zr + 84.0, zr + 92.0, 5.0, 108.0)
        # guy rope from the back eave corner down to a brass stake on the sand behind
        g.bar("tent_guy", "black", -(dep - 30.0), sgn * (half - 20.0), eave - 14.0,
              -(dep + 165.0), sgn * (half + 120.0), 6.0, 2.2)
        g.cyl("tent_stake", "brass", -(dep + 165.0), sgn * (half + 120.0), 0.0, 12.0, 4.0)
        bump("tent guys")
    # front sign beam over the opening, facing the court (+lx)
    g.box("tent_signbeam", "darkmetal", dep - 6.0, 0.0, eave - 78.0, eave - 8.0, 10.0, 560.0)
    g.box("tent_signpanel", "charcoal", dep + 3.0, 0.0, eave - 70.0, eave - 16.0, 4.0, 520.0)
    g.text("tent_name", "MAJLIS", dep + 12.0, 0.0, eave - 43.0, 34.0, (255, 222, 168), yaw=0.0)
    # U of low sofas on the rug facing inward, tray table centre, floor cushions at the front
    low_sofa(g, -dep + 150.0, 0.0, zr, 0.0, pillow_mk)
    low_sofa(g, -60.0, half - 150.0, zr, -90.0, "teal" if pillow_mk == "navy" else "navy")
    low_sofa(g, -60.0, -(half - 150.0), zr, 90.0, pillow_mk)
    low_table(g, -60.0, 0.0, zr)
    floor_cushion(g, dep - 150.0, -170.0, zr, 0.0, pillow_mk)
    floor_cushion(g, dep - 150.0, 170.0, zr, 180.0, "teal" if pillow_mk == "navy" else "navy")
    # the hanging lantern over the table, from the ridge beam
    g.box("tent_beam", "darkmetal", -60.0, 0.0, ridge - 34.0, ridge - 18.0, 14.0, TENT_W - 30.0)
    hanging_lantern(g, -60.0, 0.0, ridge - 30.0)
    g.light("tent_light", -60.0, 0.0, ridge - 120.0, 30.0, 900.0, (255, 202, 148))
    bump("majlis tents")


# ------------------------------------------------------------------ central court
def build_court(f, rng):
    """The layered carpet court with its two fire bowls, cushions, lanterns and festoons."""
    # navy base, teal border, charcoal inner field, cream medallions under the bowls
    f.box("court_base", "navy", 0.0, 0.0, 0.0, 2.0, COURT_W, COURT_D)
    bw = 180.0                      # teal border width, sitting on the base
    f.box("court_border", "teal", 0.0, COURT_D / 2.0 - bw / 2.0, 2.6, 4.0, COURT_W, bw)
    f.box("court_border", "teal", 0.0, -(COURT_D / 2.0 - bw / 2.0), 2.6, 4.0, COURT_W, bw)
    f.box("court_border", "teal", COURT_W / 2.0 - bw / 2.0, 0.0, 2.6, 4.0, bw, COURT_D - 2 * bw)
    f.box("court_border", "teal", -(COURT_W / 2.0 - bw / 2.0), 0.0, 2.6, 4.0, bw, COURT_D - 2 * bw)
    f.box("court_field", "charcoal", 0.0, 0.0, 3.4, COURT_TOP, COURT_W - 2 * bw, COURT_D - 2 * bw)
    for bx in (-900.0, 900.0):
        f.cyl("court_medallion", "cream", bx, 0.0, COURT_TOP + 0.4, COURT_TOP + 1.4, 330.0)
        f.cyl("court_med_in", "teal", bx, 0.0, COURT_TOP + 1.2, COURT_TOP + 1.8, 220.0)
    # cream diamond inlay between the bowls, two thin rotated slabs stepping down
    f.boxc("court_diamond", "cream", 0.0, 0.0, COURT_TOP + 1.0, 520.0, 520.0, 1.6, yaw=45.0)
    f.boxc("court_diamond_in", "navy", 0.0, 0.0, COURT_TOP + 1.8, 300.0, 300.0, 1.2, yaw=45.0)
    bump("carpet courts")
    fire_bowl(f, -900.0, 0.0, rng)
    fire_bowl(f, 900.0, 0.0, rng)
    # floor cushions ringed round each bowl on the inner field, side tables between them
    for bx in (-900.0, 900.0):
        for k, ang in enumerate((45.0, 135.0, 225.0, 315.0)):
            a = math.radians(ang)
            mk = "navy" if k % 2 == 0 else "teal"
            floor_cushion(f, bx + 400.0 * math.cos(a), 400.0 * math.sin(a), COURT_TOP, ang + 180.0, mk)
        low_table(f, bx + (420.0 if bx < 0 else -420.0), 380.0, COURT_TOP)
        low_table(f, bx + (420.0 if bx < 0 else -420.0), -380.0, COURT_TOP)
    # ground lanterns at the court corners off the carpet, two of them lit
    ground_lantern(f, -1950.0, -1400.0, 0.0, with_light=True)
    ground_lantern(f, 1950.0, -1400.0, 0.0)
    ground_lantern(f, -1950.0, 1400.0, 0.0)
    ground_lantern(f, 1950.0, 1400.0, 0.0, with_light=True)
    # festoon poles round the court, wires looped pole to pole over the carpet
    corners = [(-1900.0, -1350.0), (1900.0, -1350.0), (1900.0, 1350.0), (-1900.0, 1350.0)]
    tops = []
    for (lx, ly) in corners:
        f.cyl("fest_pole", "black", lx, ly, 0.0, 330.0, 5.0)
        f.cyl("fest_base", "darkmetal", lx, ly, -2.0, 5.0, 16.0)
        f.ell("fest_cap", "brass", lx, ly, 336.0, 5.0, 5.0, 7.0)
        tops.append((lx, ly, 328.0))
        bump("festoon poles")
    for i in range(len(tops)):
        a, b = tops[i], tops[(i + 1) % len(tops)]
        festoon(f, a[0], a[1], a[2], b[0], b[1], b[2], sag=58.0)
    festoon(f, -1900.0, -1350.0, 328.0, 1900.0, 1350.0, 328.0, sag=70.0)
    festoon(f, 1900.0, -1350.0, 328.0, -1900.0, 1350.0, 328.0, sag=70.0)


# ------------------------------------------------------------------ gate, tea bar, planting
def build_gate(f, rng):
    """South entry gate: stone pylons with lit caps, a signed beam, stepping stones north
    to the court carpet, and two path lanterns flanking the way in."""
    for sgn in (-1.0, 1.0):
        f.box("gate_pylon", "stone", sgn * 450.0, -2400.0, 0.0, 250.0, 70.0, 70.0)
        f.box("gate_cap", "stonewhite", sgn * 450.0, -2400.0, 250.0, 264.0, 88.0, 88.0)
        f.cyl("gate_lamp", "bulb_warm", sgn * 450.0, -2400.0, 264.0, 292.0, 13.0)
        f.cone("gate_lamptop", "brass", sgn * 450.0, -2400.0, 292.0, 306.0, 12.0)
    f.box("gate_beam", "darkmetal", 0.0, -2400.0, 292.0, 322.0, 1010.0, 26.0)
    f.box("gate_sign", "charcoal", 0.0, -2400.0, 322.0, 398.0, 780.0, 12.0)
    f.text("gate_name_s", CLUB_NAME, 0.0, -2410.0, 360.0, 38.0, (255, 224, 170), yaw=270.0)
    f.text("gate_name_n", CLUB_NAME, 0.0, -2390.0, 360.0, 38.0, (255, 224, 170), yaw=90.0)
    f.light("gate_light", 0.0, -2400.0, 350.0, 32.0, 850.0, (255, 214, 160))
    # stepping stones from the gate to the south carpet edge, alternating offsets
    for k, sy in enumerate((-2100.0, -1850.0, -1600.0)):
        f.box("gate_step", "stonewhite", 60.0 if k % 2 else -60.0, sy, 0.4, 3.2, 190.0, 110.0)
    ground_lantern(f, -320.0, -1950.0, 0.0, with_light=True)
    ground_lantern(f, 320.0, -1700.0, 0.0)
    bump("gates")


def build_tea_bar(f, rng):
    """The TEA BAR kiosk south-east of the court, front facing north (+y): stone deck,
    black counter with a stone top and glow strip, back shelves with lit bottles, three
    hanging lanterns under the front beam, stools, and a lit sign."""
    cx, cy = 2050.0, -1800.0
    f.box("tea_deck", "stone", cx, cy, 0.5, 8.5, 980.0, 560.0)
    z0 = 8.5
    for dx, dy in ((-440.0, -230.0), (440.0, -230.0), (-440.0, 230.0), (440.0, 230.0)):
        f.cyl("tea_post", "black", cx + dx, cy + dy, z0, z0 + 272.0, 8.0)
        f.cyl("tea_collar", "brass", cx + dx, cy + dy, z0 + 252.0, z0 + 260.0, 10.0)
    # pitched cream roof, ridge along x like the majlis tents
    for sgn in (-1.0, 1.0):
        f.boxc("tea_roof", "cream", cx, cy + sgn * 112.0, z0 + 316.0, 1080.0, 310.0, 4.0,
               roll=-sgn * 22.0)
        f.box("tea_valance", "cream", cx, cy + sgn * 262.0, z0 + 238.0, z0 + 266.0, 1080.0, 2.4)
        f.box("tea_valtrim", "navy", cx, cy + sgn * 263.5, z0 + 236.0, z0 + 242.0, 1080.0, 2.8)
    f.rod("tea_ridge", "navy", cx, cy, z0 + 374.0, 1120.0, 11.0, pitch=90.0)
    # counter facing north, with a warm glow strip on its front face
    f.box("tea_counter", "black", cx, cy + 90.0, z0, z0 + 100.0, 760.0, 70.0)
    f.box("tea_top", "stonewhite", cx, cy + 90.0, z0 + 100.0, z0 + 108.0, 800.0, 96.0)
    f.box("tea_led", "glow_warm", cx, cy + 127.0, z0 + 88.0, z0 + 92.0, 700.0, 3.0)
    f.rod("tea_rail", "brass", cx, cy + 145.0, z0 + 26.0, 680.0, 2.5, pitch=90.0)
    # back bar against the south edge: cabinet, two shelves with lit bottles
    f.box("tea_back", "charcoal", cx, cy - 185.0, z0, z0 + 130.0, 760.0, 60.0)
    f.box("tea_backwall", "navy", cx, cy - 218.0, z0, z0 + 240.0, 760.0, 8.0)
    for lvl in (z0 + 142.0, z0 + 192.0):
        f.box("tea_shelf", "steel", cx, cy - 196.0, lvl, lvl + 5.0, 720.0, 42.0)
        for k in range(8):
            mk = "bottle" if (k + int(lvl)) % 3 else "bulb_amber"
            bx = cx - 315.0 + k * 90.0
            f.cyl("tea_bottle", mk, bx, cy - 196.0, lvl + 5.0, lvl + 33.0, 4.6)
            f.cyl("tea_bottle_top", mk, bx, cy - 196.0, lvl + 33.0, lvl + 43.0, 2.2)
    # on the counter: ice bucket, glasses, a brass fruit bowl
    f.cyl("tea_bucket", "steel", cx - 220.0, cy + 90.0, z0 + 108.0, z0 + 126.0, 12.0)
    f.cyl("tea_bucket_bottle", "bottle", cx - 220.0, cy + 90.0, z0 + 122.0, z0 + 152.0, 4.5)
    for dx in (-40.0, 30.0, 110.0):
        f.cyl("tea_glass", "glass", cx + dx, cy + 80.0, z0 + 108.0, z0 + 117.0, 3.5)
    f.cyl("tea_bowl", "brass", cx + 240.0, cy + 95.0, z0 + 108.0, z0 + 115.0, 13.0)
    for dx, dy in ((-5.0, 0.0), (5.0, -2.0), (0.0, 5.0)):
        f.ell("tea_fruit", "bulb_amber", cx + 240.0 + dx, cy + 95.0 + dy, z0 + 119.0, 5.0, 5.0, 5.0)
    # three stools north of the counter, facing it
    for dx in (-220.0, 0.0, 220.0):
        f.cyl("tea_stool_base", "darkmetal", cx + dx, cy + 215.0, z0, z0 + 5.0, 19.0)
        f.cyl("tea_stool_post", "black", cx + dx, cy + 215.0, z0 + 4.0, z0 + 58.0, 3.0)
        f.cyl("tea_stool_seat", "cream", cx + dx, cy + 215.0, z0 + 56.0, z0 + 64.0, 21.0)
        bump("tea stools")
    # front beam with three hanging lanterns and the lit sign facing north
    f.box("tea_beam", "black", cx, cy + 238.0, z0 + 228.0, z0 + 240.0, 900.0, 10.0)
    for dx in (-300.0, 0.0, 300.0):
        hanging_lantern(f, cx + dx, cy + 238.0, z0 + 228.0)
    f.box("tea_sign", "charcoal", cx, cy + 244.0, z0 + 246.0, z0 + 306.0, 520.0, 10.0)
    f.text("tea_name", "TEA BAR", cx, cy + 252.0, z0 + 276.0, 36.0, (255, 226, 180), yaw=90.0)
    f.light("tea_light", cx, cy + 120.0, z0 + 220.0, 34.0, 950.0, (255, 202, 148))
    bump("tea bars")


def dune_mound(f, lx, ly, rx, ry, h):
    """A low sculpted sand dune at a pad corner: two overlapping domes sunk into the pad."""
    f.ell("dune", "sand_track", lx, ly, -h * 0.35, rx, ry, h)
    f.ell("dune_b", "sand", lx + rx * 0.35, ly - ry * 0.3, -h * 0.3, rx * 0.62, ry * 0.62, h * 0.8)
    bump("dune mounds")


def build_planting(f, rng):
    """Palms in planters at the court corners and dry shrubs along the south pad edge."""
    palm_at(f, rng, -2150.0, 1500.0, 0.0, scale=1.05)
    palm_at(f, rng, 2150.0, 1500.0, 0.0, scale=1.0)
    palm_at(f, rng, -2150.0, -1500.0, 0.0, scale=1.0)
    palm_at(f, rng, 2750.0, -1050.0, 0.0, scale=0.95)
    for x in (-2600.0, -1800.0, 1800.0, 2600.0):
        shrub_at(f, rng, x, -2350.0, 0.0, scale=0.8)
    for x in (-2600.0, 2600.0):
        shrub_at(f, rng, x, 2350.0, 0.0, scale=0.75)
    bump("planting beds")


# ------------------------------------------------------------------ site search and pad
def pad(b, cx, cy, gz, foot, hw, hd):
    """The lounge ground: sand apron, pad body, sand skin. Returns the pad top."""
    gx, gd = hw + 400.0, hd + 400.0                      # sand apron past the pad
    b.box("sand_body", "soil", cx, cy, foot, gz + 5.0, 2 * gx, 2 * gd)
    b.box("sand_apron", "sand", cx, cy, gz + 5.0, gz + 11.0, 2 * gx, 2 * gd)
    b.box("pad_body", "sand_track", cx, cy, foot, gz + 12.0, 2 * hw, 2 * hd)
    # a loose-sand skin over the pad body (its top is pz; distinct from the apron top)
    b.box("pad_sand", "sand", cx, cy, gz + 12.0, gz + 14.0, 2 * hw, 2 * hd)
    return gz + 14.0


def try_block(b, clear, block, rng):
    """Try the block's centre as the lounge site. Returns the centre or None."""
    x0, x1, y0, y1 = OP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hw, hd = SITE_W / 2.0, SITE_D / 2.0
    gx, gd = hw + 400.0, hd + 400.0
    if (cx - gx < x0 + 300.0 or cx + gx > x1 - 300.0
            or cy - gd < y0 + 300.0 or cy + gd > y1 - 300.0):
        return None
    for qx, qy in ((cx - gx, cy - gd), (cx + gx, cy - gd), (cx - gx, cy + gd),
                   (cx + gx, cy + gd), (cx, cy)):
        if keepout(qx, qy):
            log(f"skip {block}: inside the River Walk keep-out")
            return None
    pts = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx - hw, cy + hd), (cx + hw, cy + hd),
           (cx, cy), (cx - hw, cy), (cx + hw, cy), (cx, cy - hd), (cx, cy + hd)]
    zs = []
    for (qx, qy) in pts:
        z = land(clear, qx, qy)
        if z is None:
            log(f"skip {block}: no land (water or nothing under it)")
            return None
        zs.append(z)
    if max(zs) - min(zs) > FLAT_TOL:
        log(f"skip {block}: ground varies {max(zs) - min(zs):.0f} cm over limit {FLAT_TOL:.0f}")
        return None
    gz = max(zs)
    foot = min(zs) - 100.0
    if not clear.is_clear(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1400.0,
                          what=f"dune lounges {block}"):
        return None
    local = Batch()
    snap = dict(COUNT)
    try:
        pz = pad(local, cx, cy, gz, foot, hw, hd)
        f = Frame(local, cx, cy, pz, 0.0)
        build_court(f, rng)
        # three majlis tents round the court, open fronts to the centre, south side open
        majlis_tent(f, 0.0, 1850.0, 270.0, "navy", "navy")      # north, facing south
        majlis_tent(f, -2650.0, 0.0, 0.0, "teal", "teal")       # west, facing east
        majlis_tent(f, 2650.0, 0.0, 180.0, "navy", "teal")      # east, facing west
        build_gate(f, rng)
        build_tea_bar(f, rng)
        dune_mound(f, -2950.0, 2100.0, 500.0, 300.0, 120.0)
        dune_mound(f, 2950.0, 2100.0, 500.0, 300.0, 120.0)
        dune_mound(f, -2950.0, -2100.0, 500.0, 300.0, 120.0)
        dune_mound(f, 2950.0, -2100.0, 500.0, 300.0, 120.0)
        build_planting(f, rng)
    except Exception as e:  # noqa: BLE001
        COUNT.clear()
        COUNT.update(snap)
        log(f"lounges FAILED on {block}, nothing from it kept: {e}\n{traceback.format_exc()[-1200:]}")
        return None
    clear.claim(cx - gx, cx + gx, cy - gd, cy + gd, foot, gz + 1400.0)
    b.merge(local)
    log(f"built {CLUB_NAME} on {block} at ({cx:.0f}, {cy:.0f}, pad {pz:.0f})")
    return (cx, cy)


# ------------------------------------------------------------------ run
def run():
    load_materials()            # before anything is destroyed: a missing asset stops the run
    gone = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        eas.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")

    clear = CC.Clearance(own_prefix=P, log=log)
    batch = Batch()
    built = None

    for block in EDGE_BLOCKS:
        rng = random.Random(OP.seed(P + block))
        at = try_block(batch, clear, block, rng)
        if at is not None:
            built = (block, at[0], at[1])
            break
        SKIPPED.append(block)
    if built is None:
        log("ERROR: no desert-edge block had room for the dune lounges "
            "(every block was tried; see the skip lines above)")

    batch.flush()
    if built is not None:
        log(f"dune lounges built: 1/1 on {built[0]}")
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(COUNT.items())))
    log("skipped: " + (", ".join(SKIPPED) or "none") + f"; spots not clear: {clear.skipped}")


def write_log():
    path = os.path.join(HERE, "par_dubai_dune_lounges_v2.txt")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-2000:]}")
try:
    write_log()
except Exception:  # noqa: BLE001
    pass
