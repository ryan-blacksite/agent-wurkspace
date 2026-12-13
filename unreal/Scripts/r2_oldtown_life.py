"""r2_oldtown_life: Old Town street life, ring 2 south (job 143 of the office swarm).

SWARM.md job table, row 143, word for word:
"| 143 | `r2_oldtown_life` | Old Town street life: cafe tables under awnings, flower boxes, bistro lights, bikes,
a market stall square | `otwl_` | `City/Ring2/OldTown/Life` | 113 | open |"

SWARM.md, "Ring 2 life (143-150, Dec 13)", word for word (the parts that bind this job):
"Layer 2 for ring 2: what stands on and between the buildings 112-118 put up. Read that district's script first
(`r2_oldtown.py` etc.) and match its look; find its buildings at run time with `city_clear.Clearance` and dress
around them, never through them. Stand everything on `clear.ground(x, y)`; stay off asphalt except parked and moving
cars (149); keep kerbs, crossings and building doors clear. Stay inside your district's blocks from
`outskirts_plan.DISTRICTS_RING2` (149 and 150 cover all six). Invented names only, no real brands, no people, no
browns on furniture. Every RULES.md pass (bug pass, cleanup pass, the photoreal bar) holds."

And the job's line (SWARM.md 143): "Old Town street life: cafe tables under awnings, flower boxes, bistro lights,
bikes, a market stall square".

What it builds (label prefix otwl_, folder City/Ring2/OldTown/Life, engine shapes and existing materials only):
- The Old Town district is blocks A-D x S7-S8 (outskirts_plan.DISTRICTS_RING2["oldtown"], district_plan.THEMES
  ["oldtown"]), already built by r2_oldtown.py (prefix otwx_). This script finds those buildings at run time with
  city_clear.Clearance and dresses the 15 m forecourt band, the corners, the square, the clock plaza, the hotel
  court and the wine/bistro courts around them:
  * street band, every block and side: stone flower boxes against the shopfronts, sagging bistro-light spans
    bracketed on the facades, and a corner feature (a cafe pavilion, a bike rack with bikes, or a flower cart).
  * the square block: a market ring of stalls with striped awnings, produce, flowers, hanging lanterns and invented
    stall names round the fountain, bistro-light posts and spans ringing it, and cafe tables in front of the cafe row.
  * the clock tower plaza: four stalls round the tower, bistro-light posts and spans between them.
  * the hotel court: two cafe pavilions and flower boxes flanking the entrance; the wine and bistro courts get extra
    cafe tables and flower boxes; the park gets a bike rack and a flower cart on its walks.
- Everything stands on clear.ground(x, y), is checked with Clearance.is_clear() before it is placed and claimed
  after; anything not clear (or with no ground, water, or too steep) is skipped and logged.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with otwl_, and nothing else. It never
  moves, hides or deletes anything it did not make; it hides nothing (this job lists no hide-not-delete actors).
- Every piece stays inside the Old Town district's blocks (a district-bounds guard on every checked box).
- Repeated parts are instanced: one InstancedStaticMeshComponent actor per part, mesh and material.
- Real point lights are few and cast no shadows; bulbs, lanterns and wires are emissive.

Dec 13 photoreal pass (job 180 `pass_r2_oldtown_life`, same prefix `otwl_`, same folder
`City/Ring2/OldTown/Life`, edits this script in place: real thickness and materials, lit glass, no browns,
no people). Nothing moves except sub-centimetre seating tweaks logged below; every footprint, height and top
is unchanged. What changed:
- market stall sign: the brass edge bar's front face sat coplanar with the black sign board's front face
  (both at local x 213.5, flicker); the edge bar moved 0.5 cm back so the board sits 0.5 cm proud of it.
- market stall counter glow strip floated 1 cm off the counter face (face at 120, strip at 121-122); it now
  sits flush-backed on the face (120-121), 1 cm proud.
- market stall counter top sat exactly on the counter box (coplanar seat at z 92); it now overlaps 0.5 cm
  into the counter (91.5-95.5), same top height within half a centimetre.
- bistro table brass rim sat exactly under the stone top (coplanar ring at z 70); the top now overlaps
  0.5 cm into the rim (69.5-73.5) with no seat and no gap.
- flower boxes: the stone lip sat exactly on the trough body (coplanar seat at z 40) and the soil top sat
  exactly flush with the lip top (coplanar at z 46); the lip now overlaps 0.5 cm into the body and the soil
  sits 0.5 cm below the lip top, the same fix the gardens pass made to its beds.
- festoon spans: the wire was 1.6 cm thick; it is now 1.0 cm (0.5 radius), a real cable next to the bulbs.
- festoon posts: the cap sat exactly on the post top (open seat) and the glowing finial floated 2 cm over the
  cap; the cap now overlaps 1 cm down the post and the finial sits 4 cm lower with its foot buried in the cap.
- bistro tables: with the top moved, the umbrella pole foot is buried 0.5 cm in the top (was butt-jointed
  on the top face).
- bistro chairs: the legs met the seat underside exactly; they now run 0.5 cm into the seat.
- market stalls: the counter top dropped 0.5 cm into the counter, so the crates, buckets, stems, blooms and
  loaves each dropped the same 0.5 cm (loaves 2.5 cm: they floated) and sit on the top again.
- market stalls: the rear posts could poke ~1 cm through the sloped awning; they now end 1 cm inside it. The
  brass back rail sat flush with the back wall top (coplanar over 320 cm of wallhead, a flicker line from the
  air); it now caps the wall 0.5 cm proud.
- bicycles: the wheels were solid dark discs (a 68 cm cylinder slab) with the rim and spokes buried inside
  them, invisible; each wheel is now an open spoked wheel that reads as a bicycle up close - a 10-segment
  tyre ring and an 8-segment rim ring at the same 68 cm outer diameter and the same centres and ground
  contact, with the four spoke bars shortened to the rim so they show through the open wheel. Frame tubes,
  fork, bars, saddle, chain and basket are untouched.
Palette check: stone, pale stone, white trim, black and dark metal, brushed steel, brass, glass, cream/red/
green awnings, warm bulbs, lantern glow and car paints only; soil and leaf greens read dark neutral; no brown
facades, awnings or furniture (the wicker-look basket stays stone grey, never rattan brown).

Fix (job 189, `fix_pass_r2_oldtown_life`): the bike tyres' 10-segment ring started at 0 degrees, so no joint sat
at the bottom and the lowest chord left the tyre's underside 1.5 cm above the ground. The ring is turned half a
segment (18 degrees) and sized (0.12 cm larger) so the bottom joint's underside sits exactly at z 0 where
bike_rack() stands the frame; the wheel centre and rim are unchanged.

Run in the live editor (PC session only, after job 113 r2_oldtown):
    py "Scripts/r2_oldtown_life.py"
Log: r2_oldtown_life.txt next to this script.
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

P = "otwl_"
FOLDER = "City/Ring2/OldTown/Life"
THEME = "oldtown"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
TR = "/Game/City/Traffic/"
PL = "/Game/City/Plazas/"

# Existing materials only, first choice first. A key with no loadable path stops the run before anything is destroyed
# (RULES checklist item 8). Every path was checked against unreal/Content on this branch.
MATS = {
    "stone": [SF + "MI_SF_Stone"],
    "stone_light": [SF + "MI_SF_StoneLight"],
    "stone_white": [SF + "MI_SF_PaleStone"],
    "stone_trim": [PL + "M_PLZ_White"],
    "black": [LX + "M_Lifex_Black"],
    "dark_metal": [SF + "MI_SF_BlackMetal"],
    "steel": [LX + "M_Lifex_BrushedSteel"],
    "brass": [SF + "MI_SF_BrassGold"],
    "glass": [SF + "MI_SF_Glass"],
    "table_top": [LX + "M_Lifex_TableTop"],
    "chair": [LX + "M_Lifex_Black"],
    "planter": [LX + "M_Lifex_PlanterStone"],
    "soil": [LX + "M_Lifex_Soil"],
    "flower_white": [LX + "M_Lifex_FlowerWhite"],
    "flower_red": [LX + "M_Lifex_FlowerRed"],
    "leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_plane"],
    "box_leaf": ["/Game/Bay/ParkDetail/MI_ParkX_Leaf_shrub_a"],
    "awning_cream": [SF + "MI_SF_AwningCream"],
    "awning_red": [SF + "MI_SF_AwningRed"],
    "awning_green": [SF + "MI_SF_AwningGreen"],
    "umbrella": [LX + "M_Lifex_UmbCream"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "bulb_amber": [LX + "M_Lifex_BulbAmber"],
    "wire": [LX + "M_Lifex_Wire"],
    "lantern": ["/Game/City/RealBuildings/M_RB_Lantern"],
    "glow": ["/Game/City/Signage/M_SGN_GlowWhite"],
    "paint_nero": [TR + "M_Traf_Paint_nero"],
    "paint_argento": [TR + "M_Traf_Paint_argento"],
    "paint_perla": [TR + "M_Traf_Paint_perla"],
    "tyre": [TR + "M_Traf_Tyre"],
    "rim": [TR + "M_Traf_Rim_lux"],
    "chrome": [TR + "M_Traf_Chrome"],
}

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
CONE = "/Engine/BasicShapes/Cone"

HALF = 3000.0          # half a 90 m block
DISTRICT = None        # (x0, x1, y0, y1) of the Old Town blocks, set in run()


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


# ------------------------------------------------------------------ transforms and instancing
def xform(x, y, z, yaw, pitch, roll, sx, sy, sz):
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]
_flagged = set()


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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)   # root must match the static ISM, or PIE aborts
    base = mat.get_base_material() if hasattr(mat, "get_base_material") else None
    if base is not None and base.get_path_name() not in _flagged:     # Map Check: ISM use flagged on the base material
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


NO_SHADOW = ("glow", "lit", "water", "jet", "bulb", "lantern", "wire")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them.
    flush() makes one ISM actor per queue."""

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

    def seg(self, label, mk, p0, p1, r):
        """A z-up cylinder mesh stretched from world point p0 to world point p1 (fix 166: festoon
        wires are world-space segments, never Frame.box centre/size args)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6 or r < 0.2:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._put(label, CYL, mk, xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                                        yaw, pitch, 0.0, r / 50.0, r / 50.0, ln / 100.0))

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb=(255, 205, 150)):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        for k, ts in other.q.items():
            self.q.setdefault(k, []).extend(ts)
        self.texts += other.texts
        self.lights += other.lights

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
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (its front is local +x)."""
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


def rod_to(f, label, mk, x0, y0, z0, x1, y1, z1, r):
    """A cylinder from one local point to another (in f's frame), r its radius."""
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if ln < 0.6:
        return
    hl = math.hypot(dx, dy)
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(-hl, dz))   # the cylinder's z axis maps to (-sin p, 0, cos p): see RULES.md
    f.rod(label, mk, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, ln, r, yaw=yaw, pitch=pitch)


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned bounds (x0, x1, y0, y1) of a w x d rectangle centred at cx, cy turned yaw degrees."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def in_district(x0, x1, y0, y1):
    """True when the box is inside the Old Town district's blocks (never in a street or another district)."""
    return (DISTRICT is not None and x0 >= DISTRICT[0] and x1 <= DISTRICT[1]
            and y0 >= DISTRICT[2] and y1 <= DISTRICT[3])


def place_frame(b, clear, f, lx, ly, yaw, hx, hy, h, what, max_slope=30.0, margin=10.0):
    """Ground z under a footprint at f(lx, ly) turned yaw, when it is flat enough, inside the district and clear
    up to h above it (checked and claimed). Returns a Frame at that z, or None (logged)."""
    wx, wy = f.world(lx, ly)
    zs = []
    for ox, oy in ((0.0, 0.0), (-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)):
        x, y = rel(wx, wy, yaw, ox, oy)
        z = clear.ground(x, y)
        if z is None:
            log(f"skip {what}: no ground")
            return None
        zs.append(z)
    span = max(zs) - min(zs)
    if span > max_slope:
        log(f"skip {what}: ground varies {span:.0f} cm")
        return None
    zt = max(zs)
    x0, x1, y0, y1 = rect_bounds(wx, wy, 2.0 * hx, 2.0 * hy, yaw)
    if not in_district(x0, x1, y0, y1):
        log(f"skip {what}: outside Old Town")
        return None
    if not clear.is_clear(x0, x1, y0, y1, zt + 1.0, zt + h, margin=margin, what=what):
        return None
    clear.claim(x0, x1, y0, y1, zt, zt + h)
    return Frame(b, wx, wy, zt, yaw)


# ================================================================== small props
def chair(ff):
    """A bistro chair facing +x of its frame: seat, back and four legs."""
    ff.box("ch_seat", "chair", 0.0, 0.0, 43.0, 46.0, 42.0, 40.0)
    ff.box("ch_back", "chair", -19.0, 0.0, 46.0, 88.0, 3.0, 38.0)
    ff.box("ch_back_rail", "brass", -21.5, 0.0, 84.0, 88.0, 2.0, 38.0)
    for dx, dy in ((-17.0, -16.0), (-17.0, 16.0), (17.0, -16.0), (17.0, 16.0)):
        ff.box("ch_leg", "black", dx, dy, 0.0, 43.5, 2.5, 2.5)  # 0.5 into the seat: never floating


def cafe_table(ff, rng, chairs=3, umbrella=None):
    """A round bistro table with chairs facing it and, if umbrella, a market umbrella over it."""
    ff.cyl("ct_top", "table_top", 0.0, 0.0, 69.5, 73.5, 38.0)  # 0.5 into the brass rim: no seat, no gap
    ff.cyl("ct_edge", "brass", 0.0, 0.0, 68.0, 70.0, 40.0)
    ff.cyl("ct_stem", "black", 0.0, 0.0, 2.0, 68.0, 3.0)
    ff.cyl("ct_foot", "black", 0.0, 0.0, 0.0, 2.0, 22.0)
    for k in range(chairs):
        a = k * 360.0 / chairs + rng.uniform(-14.0, 14.0)
        cf = ff.sub(*rel(0.0, 0.0, a, 64.0, 0.0), yaw=a + 180.0)   # each chair faces the table
        chair(cf)
    if umbrella:
        ff.cyl("umb_pole", "black", 0.0, 0.0, 73.0, 245.0, 2.2)  # foot buried 0.5 in the top: never floating
        for k in range(4):
            a = k * 90.0
            cx, cy = rel(0.0, 0.0, a, 62.0, 0.0)
            ff.boxc("umb_panel", umbrella, cx, cy, 236.0, 132.0, 170.0, 2.0, yaw=a, pitch=-13.0)
        ff.cyl("umb_finial", "black", 0.0, 0.0, 243.0, 258.0, 3.5)
    bump("cafe tables")


def flower_box(b, clear, f, lx, ly, rng, width=180.0, what="flower box"):
    """A stone window/trough flower box against a facade: trough, lip, soil, clipped leaves and flowers."""
    pf = place_frame(b, clear, f, lx, ly, f.yaw, 23.0, width / 2.0 + 4.0, 90.0, what, max_slope=20.0)
    if pf is None:
        return False
    pf.box("fb_body", "planter", 0.0, 0.0, 0.0, 40.0, 40.0, width)
    pf.box("fb_lip", "stone_trim", 0.0, 0.0, 39.5, 46.0, 46.0, width + 8.0)  # 0.5 into the body: no coplanar seat
    pf.box("fb_soil", "soil", 0.0, 0.0, 42.0, 45.5, 32.0, width - 12.0)  # 0.5 below the lip top: no coplanar top
    n = max(2, int(width / 30.0))
    for i in range(n):
        u = -width / 2.0 + 15.0 + (width - 30.0) * i / (n - 1)
        zz = 48.0 + rng.uniform(0.0, 8.0)
        pf.ell("fb_leaf", "box_leaf", rng.uniform(-5.0, 5.0), u, zz, 15.0, 15.0, 11.0)
        if i % 2 == 0:
            pf.ell("fb_flower", "flower_red" if (i // 2) % 2 else "flower_white", 0.0, u, zz + 6.0,
                   7.0, 7.0, 6.0)
    bump("flower boxes")
    return True


def cafe_pavilion(b, clear, rng, f, lx, ly, what):
    """A cafe terrace under a cream fabric awning tent: four posts, a pitched cloth roof with valances and warm
    bulbs, a round table with chairs, and a flower box at one post."""
    yaw = f.yaw + rng.choice((0.0, 90.0))
    pf = place_frame(b, clear, f, lx, ly, yaw, 215.0, 260.0, 330.0, what, max_slope=30.0)
    if pf is None:
        return False
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            pf.cyl("pav_post", "dark_metal", sx * 175.0, sy * 225.0, -2.0, 255.0, 5.0)
            pf.cyl("pav_foot", "black", sx * 175.0, sy * 225.0, -3.0, 5.0, 10.0)
            pf.cyl("pav_collar", "brass", sx * 175.0, sy * 225.0, 246.0, 255.0, 8.0)
    for s in (-1.0, 1.0):                          # two sloping cloth panels meeting a ridge along y
        pf.boxc("pav_roof", "awning_cream", s * 95.0, 0.0, 277.0, 232.0, 520.0, 2.5, pitch=-s * 14.0)
    pf.box("pav_ridge", "dark_metal", 0.0, 0.0, 300.0, 306.0, 8.0, 510.0)
    for sy in (-1.0, 1.0):                          # valances on the two long sides
        pf.box("pav_valance", "awning_cream", 0.0, sy * 258.0, 244.0, 258.0, 424.0, 2.5)
        for k in range(9):
            pf.ell("pav_scallop", "awning_cream", -200.0 + k * 50.0, sy * 258.0, 242.0, 24.0, 1.5, 12.0)
            pf.ell("pav_bulb", "bulb_warm", -200.0 + k * 50.0, sy * 253.0, 232.0, 3.2, 3.2, 4.0)
    for sx in (-1.0, 1.0):                          # valances on the short sides
        pf.box("pav_valance", "awning_cream", sx * 212.0, 0.0, 244.0, 258.0, 2.5, 500.0)
        for k in range(9):
            pf.ell("pav_scallop", "awning_cream", sx * 212.0, -200.0 + k * 50.0, 242.0, 1.5, 24.0, 12.0)
    cafe_table(pf.sub(0.0, 0.0), rng, chairs=3)
    pf.box("pav_fbox", "planter", 175.0, -225.0, 0.0, 38.0, 34.0, 34.0)
    pf.ell("pav_fbox_leaf", "box_leaf", 175.0, -225.0, 50.0, 16.0, 16.0, 12.0)
    pf.ell("pav_fbox_flower", "flower_red", 175.0, -225.0, 56.0, 7.0, 7.0, 6.0)
    bump("cafe pavilions")
    return True


def bike(bf, rng, paint):
    """A bicycle in bf (facing +x): open spoked wheels, a diamond frame, fork, bars, saddle, chain and a basket."""
    R, TROD = 34.0, 2.5
    TR = R - TROD * math.cos(math.radians(18.0))   # fix 189: ring radius for z 0 at the bottom joint
    for wx in (-52.0, 52.0):
        for k in range(10):                    # tyre: 10-segment ring, half a segment turned (fix 189) for z 0
            a0, a1 = math.radians(18.0 + k * 36.0), math.radians(18.0 + (k + 1) * 36.0)
            rod_to(bf, "bk_tyre", "tyre", wx + TR * math.cos(a0), 0.0, R + TR * math.sin(a0),
                   wx + TR * math.cos(a1), 0.0, R + TR * math.sin(a1), TROD)
        for k in range(8):                     # rim as an 8-segment ring inside the tyre
            a0, a1 = math.radians(k * 45.0), math.radians((k + 1) * 45.0)
            rod_to(bf, "bk_rim", "rim", wx + 26.0 * math.cos(a0), 0.0, R + 26.0 * math.sin(a0),
                   wx + 26.0 * math.cos(a1), 0.0, R + 26.0 * math.sin(a1), 1.2)
        bf.rod("bk_hub", "chrome", wx, 0.0, R, 6.0, 2.4, roll=90.0)
        for k in range(4):                       # four diameter bars read as eight spokes through the open wheel
            a = k * 45.0 + 22.5
            bf.rod("bk_spoke", "chrome", wx, 0.0, R, 52.0, 0.5, pitch=a)
    rear, front, bb, st, ht = (-52.0, R), (52.0, R), (0.0, 32.0), (-18.0, 84.0), (36.0, 74.0)
    for a, c in (((rear[0], 0.0, rear[1]), (st[0], 0.0, st[1])),        # seat stays
                 ((rear[0], 0.0, rear[1]), (bb[0], 0.0, bb[1])),        # chain stays
                 ((bb[0], 0.0, bb[1]), (st[0], 0.0, st[1])),            # seat tube
                 ((bb[0], 0.0, bb[1]), (ht[0], 0.0, ht[1] - 12.0)),     # down tube
                 ((st[0], 0.0, st[1] - 4.0), (ht[0], 0.0, ht[1])),      # top tube
                 ((ht[0], 0.0, ht[1] - 12.0), (front[0], 0.0, front[1]))):  # fork
        rod_to(bf, "bk_frame", paint, a[0], a[1], a[2], c[0], c[1], c[2], 1.8)
    bf.cyl("bk_head", "chrome", ht[0], 0.0, ht[1] - 14.0, ht[1] + 2.0, 3.0)
    bf.cyl("bk_post", "chrome", st[0], 0.0, st[1] - 2.0, st[1] + 8.0, 1.6)
    bf.box("bk_saddle", "black", st[0] - 4.0, 0.0, st[1] + 8.0, st[1] + 13.0, 24.0, 12.0)
    rod_to(bf, "bk_bar", "chrome", ht[0] - 2.0, -20.0, ht[1] + 6.0, ht[0] - 2.0, 20.0, ht[1] + 6.0, 1.4)
    for sy in (-1.0, 1.0):
        bf.rod("bk_grip", "black", ht[0] - 2.0, sy * 16.0, ht[1] + 6.0, 10.0, 2.6, roll=90.0)
    bf.rod("bk_crank", "chrome", bb[0], 0.0, bb[1], 8.0, 2.0, roll=90.0)
    bf.box("bk_chain", "dark_metal", -26.0, 0.0, bb[1] - 1.0, bb[1] + 1.5, 52.0, 1.0)
    if rng.random() < 0.6:                        # a wicker basket on some bikes
        bf.box("bk_basket", "planter", 56.0, 0.0, 70.0, 92.0, 26.0, 30.0)
        bf.ell("bk_basket_leaf", "leaf", 56.0, 0.0, 93.0, 12.0, 13.0, 8.0)


def bike_rack(b, clear, rng, f, lx, ly, what):
    """A steel staple rack with two or three bicycles."""
    rf = place_frame(b, clear, f, lx, ly, f.yaw, 110.0, 190.0, 130.0, what, max_slope=15.0)
    if rf is None:
        return False
    rf.rod("br_bar", "steel", 100.0, 0.0, 62.0, 330.0, 2.5, roll=90.0)
    for sy in (-1.0, 1.0):
        rf.cyl("br_leg", "steel", 100.0, sy * 155.0, 0.0, 62.0, 2.5)
        rf.cyl("br_foot", "dark_metal", 100.0, sy * 155.0, 0.0, 3.0, 9.0)
    for k in range(rng.choice((2, 2, 3))):
        by = -150.0 + k * 150.0
        bf = rf.sub(rng.uniform(-8.0, 8.0), by, rng.uniform(-8.0, 8.0))
        bike(bf, rng, rng.choice(("paint_nero", "paint_argento", "paint_perla")))
    bump("bike racks")
    return True


def flower_stand(b, clear, rng, f, lx, ly, what):
    """A flower cart: a stone-topped counter on brass legs, a back frame, buckets of blooms and a small canopy."""
    cf = place_frame(b, clear, f, lx, ly, f.yaw, 95.0, 110.0, 240.0, what, max_slope=20.0)
    if cf is None:
        return False
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            cf.cyl("fc_leg", "brass", sx * 70.0, sy * 85.0, 0.0, 82.0, 2.6)
    cf.box("fc_counter", "stone_white", 0.0, 0.0, 82.0, 88.0, 170.0, 200.0)
    cf.box("fc_rail", "brass", 0.0, 0.0, 86.0, 88.5, 174.0, 204.0)
    for sy in (-1.0, 1.0):
        cf.cyl("fc_post", "dark_metal", -70.0, sy * 90.0, 0.0, 215.0, 2.6)
        cf.cyl("fc_post", "dark_metal", 88.0, sy * 90.0, 0.0, 215.0, 2.6)
    cf.box("fc_shelf", "stone_white", -72.0, 0.0, 118.0, 122.0, 22.0, 180.0)
    for k in range(6):
        px = -50.0 + (k % 2) * 90.0
        py = -75.0 + (k // 2) * 75.0 + rng.uniform(-6.0, 6.0)
        cf.cyl("fc_bucket", "steel", px, py, 88.0, 112.0, 11.0)
        for j in range(5):
            a = j * 72.0 + rng.uniform(-20.0, 20.0)
            fx, fy = rel(px, py, a, rng.uniform(3.0, 10.0), 0.0)
            cf.cyl("fc_stem", "box_leaf", fx, fy, 108.0, 132.0, 0.8)
            cf.ell("fc_bloom", rng.choice(("flower_red", "flower_white", "flower_red")), fx, fy, 138.0,
                   6.0, 6.0, 6.0)
    cf.box("fc_canopy", "awning_green", 0.0, 0.0, 215.0, 220.0, 180.0, 210.0, pitch=-6.0)
    cf.box("fc_valance", "awning_green", 88.0, 0.0, 198.0, 215.0, 2.0, 210.0)
    bump("flower carts")
    return True


def market_stall(b, clear, rng, f, lx, ly, yaw, name, kind, tag, what):
    """A market stall: counter with a lit top, a shelf wall, a striped awning with a scalloped valance and bulbs,
    hanging lanterns, goods (produce, flowers or bread) and a lit name board over the counter."""
    sf = place_frame(b, clear, f, lx, ly, yaw, 220.0, 190.0, 300.0, what, max_slope=30.0)
    if sf is None:
        return False
    awning = {"produce": "awning_red", "flower": "awning_green", "bread": "awning_cream"}[kind]
    sf.box("ms_counter", "stone_light", 90.0, 0.0, 0.0, 92.0, 60.0, 330.0)
    sf.box("ms_top", "table_top", 90.0, 0.0, 91.5, 95.5, 72.0, 340.0)  # 0.5 into the counter: no coplanar seat
    sf.box("ms_counter_glow", "glow", 120.5, 0.0, 36.0, 39.0, 1.0, 300.0)  # backed on the counter face, 1 cm proud
    sf.box("ms_kick", "dark_metal", 90.0, 0.0, 0.0, 10.0, 62.0, 330.0)
    for sy in (-1.0, 1.0):
        sf.cyl("ms_post", "dark_metal", -110.0, sy * 160.0, 0.0, 277.0, 4.5)  # tops stay inside the awning
        sf.cyl("ms_post_foot", "black", -110.0, sy * 160.0, 0.0, 6.0, 8.0)
    sf.box("ms_back", "dark_metal", -118.0, 0.0, 96.0, 240.0, 4.0, 320.0)
    sf.box("ms_back_rail", "brass", -116.0, 0.0, 236.0, 240.5, 6.0, 320.0)  # a brass cap 0.5 proud: no coplanar top
    for zz in (118.0, 152.0, 186.0, 220.0):
        sf.box("ms_shelf", "stone_white", -95.0, 0.0, zz, zz + 3.0, 20.0, 300.0)
        sf.box("ms_shelf_glow", "bulb_warm", -84.5, 0.0, zz - 1.2, zz, 1.0, 292.0)
    sf.boxc("ms_awning", awning, 40.0, 0.0, 262.0, 340.0, 350.0, 2.5, pitch=-6.0)
    sf.box("ms_valance", awning, 193.0, 0.0, 227.0, 245.0, 2.5, 350.0)
    for k in range(11):
        sf.ell("ms_scallop", awning, 193.0, -160.0 + k * 32.0, 226.0, 1.5, 16.0, 9.0)
        sf.ell("ms_bulb", "bulb_amber" if k % 2 else "bulb_warm", 190.0, -160.0 + k * 32.0, 212.0,
               3.2, 3.2, 4.2)
    for sy in (-1.0, 1.0):
        sf.cyl("ms_lantern_cord", "black", 40.0, sy * 70.0, 245.0, 262.0, 0.5)
        sf.box("ms_lantern", "lantern", 40.0, sy * 70.0, 227.0, 245.0, 16.0, 16.0)
        sf.cone("ms_lantern_cap", "black", 40.0, sy * 70.0, 245.0, 255.0, 12.0)
    if kind == "produce":
        for k in range(4):
            cy = -120.0 + k * 80.0
            sf.box("ms_crate", "stone_white", 92.0, cy, 95.5, 111.5, 52.0, 64.0)  # feet on the counter top
            for j in range(6):
                sf.ell("ms_fruit", "flower_red" if (k + j) % 3 else "box_leaf", 92.0 + rng.uniform(-14.0, 14.0),
                       cy + rng.uniform(-22.0, 22.0), 117.5, 7.0, 7.0, 6.0)
    elif kind == "flower":
        for k in range(5):
            cy = -120.0 + k * 60.0
            sf.cyl("ms_bucket", "steel", 92.0, cy, 95.5, 121.5, 12.0)  # feet on the counter top
            for j in range(4):
                sf.cyl("ms_stem", "box_leaf", 92.0, cy, 117.5, 141.5, 0.7)
                sf.ell("ms_bloom", "flower_white" if (k + j) % 2 else "flower_red", 92.0,
                       cy + rng.uniform(-7.0, 7.0), 147.5, 6.0, 6.0, 6.0)
    else:
        for k in range(6):
            sf.ell("ms_loaf", "table_top", 92.0, -130.0 + k * 52.0, 101.5, 16.0, 9.0, 6.0)  # bellies on the top
    for zz in (130.0, 164.0, 198.0):
        for k in range(5):
            sf.ell("ms_jar", rng.choice(("flower_red", "flower_white", "box_leaf")), -90.0,
                   -110.0 + k * 55.0, zz + 11.0, 6.0, 6.0, 8.0)
    sf.box("ms_sign", "black", 211.0, 0.0, 220.0, 242.0, 5.0, 190.0)
    sf.box("ms_sign_edge", "brass", 209.5, 0.0, 220.0, 222.0, 7.0, 190.0)  # board front 0.5 proud: no coplanar face
    sf.box("ms_sign_arm", "dark_metal", 202.0, 0.0, 242.0, 244.0, 18.0, 6.0)
    sf.text(f"ms_sign_text_{tag}", name, 216.0, 0.0, 231.0, 11.0, (255, 226, 186))
    sf.light(f"ms_light_{int(sf.ox)}_{int(sf.oy)}", 0.0, 0.0, 200.0, 180.0, 520.0, (255, 186, 120))
    bump("market stalls")
    return True


def festoon(b, clear, f, x0, y0, wz0, x1, y1, wz1, sag=60.0, step=250.0, what="bistro lights"):
    """A sagging wire with warm bulbs between two local points (x, y) at WORLD heights wz0/wz1. The middle of the
    span is checked as a thin box against the level; the wire itself is thin and high, so it is not claimed."""
    ln = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(math.ceil(ln / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                    wz0 + (wz1 - wz0) * t - sag * 4.0 * t * (1.0 - t)))
    mid = pts[1:-1] or pts
    xs = [p[0] for p in mid]
    ys = [p[1] for p in mid]
    zs = [p[2] for p in mid]
    xa, xb = min(xs) - 4.0, max(xs) + 4.0
    ya, yb = min(ys) - 4.0, max(ys) + 4.0
    wx0, wy0 = f.world(xa, ya)
    wx1, wy1 = f.world(xb, yb)
    bx0, bx1 = min(wx0, wx1), max(wx0, wx1)
    by0, by1 = min(wy0, wy1), max(wy0, wy1)
    if not in_district(bx0, bx1, by0, by1):
        log(f"skip {what}: outside Old Town")
        return False
    if not clear.is_clear(bx0, bx1, by0, by1, min(zs) - 10.0, max(zs) + 10.0, margin=0.0, what=what):
        return False
    # Fix 166: each wire span is a world-space cylinder between its bulb points (Batch.seg).
    # The old code passed centre/size args to Frame.box (which takes bottom/top heights then
    # width/depth, in the frame's local z), so spans came out as metre-long rods at the wrong height.
    wpts = [f.world(px, py) + (pz,) for px, py, pz in pts]
    for a, c in zip(wpts, wpts[1:]):
        b.seg("fst_wire", "wire", a, c, 0.5)  # a real 1 cm cable next to the bulbs
    for i, p in enumerate(pts[1:-1]):
        f.cyl("fst_holder", "black", p[0], p[1], p[2] - 2.7 - f.oz, p[2] - f.oz, 1.6)
        f.ell("fst_bulb", "bulb_warm" if i % 3 else "bulb_amber", p[0], p[1], p[2] - 9.0 - f.oz, 4.0, 4.0, 5.5)
    bump("festoon spans")
    return True


def festoon_post(b, clear, f, lx, ly, what, h=430.0):
    """A slim black festoon post on the ground; returns its top (x, y) local and z world, or None."""
    rf = place_frame(b, clear, f, lx, ly, f.yaw, 20.0, 20.0, h, what, max_slope=20.0)
    if rf is None:
        return None
    rf.cyl("fp_post", "black", 0.0, 0.0, -2.0, h - 20.0, 5.0)
    rf.cyl("fp_cap", "black", 0.0, 0.0, h - 21.0, h - 12.0, 8.0)  # 1 cm over the post top: no open seat
    rf.ell("fp_finial", "bulb_warm", 0.0, 0.0, h - 8.0, 5.0, 5.0, 6.0)  # foot buried in the cap: never floating
    bump("festoon posts")
    return lx, ly, rf.oz + h - 14.0


def wall_festoon(b, clear, f, u0, u1, what):
    """A bistro-light span hung along a shopfront: a brass bracket at each end and a sagging wire between."""
    gs = []
    for uu in (u0, u1):
        g = clear.ground(*f.world(3200.0, uu))
        if g is None:
            log(f"skip {what}: no ground at a bracket")
            return False
        gs.append(g)
        if not clear.is_clear(*rect_bounds(*f.world(3200.0, uu), 10.0, 10.0, f.yaw),
                              g + 400.0, g + 440.0, margin=0.0, what=f"{what} bracket"):
            return False
    if not festoon(b, clear, f, 3200.0, u0, gs[0] + 425.0, 3200.0, u1, gs[1] + 425.0, sag=55.0, what=what):
        return False
    for uu, g in ((u0, gs[0]), (u1, gs[1])):
        f.box("wf_bracket", "brass", 3180.0, uu, g + 418.0, g + 425.0, 36.0, 5.0)
        f.box("wf_plate", "dark_metal", 3198.0, uu, g + 412.0, g + 432.0, 4.0, 12.0)
    return True


# ================================================================== blocks
def block_inner(block):
    x0, x1, y0, y1 = OP.block(block)
    return (x0 + x1) / 2.0, (y0 + y1) / 2.0


def front_yaw(block):
    """The side of the block facing the district centre: its outward yaw (0 east, 90 north, 180 west, -90 south)."""
    cx, cy = block_inner(block)
    tx, ty = DP.DISTRICTS[THEME]["centre"]
    dx, dy = tx - cx, ty - cy
    if abs(dx) >= abs(dy):
        return 0.0 if dx > 0 else 180.0
    return 90.0 if dy > 0 else -90.0


def side_yaws(fy):
    return {"front": fy, "left": fy + 90.0, "back": fy + 180.0, "right": fy - 90.0}


def corner_feature(b, clear, rng, f, lx, ly, block, side):
    """One corner of a block: a cafe pavilion, a bike rack or a flower cart, by seed."""
    r = rng.random()
    what = f"corner {side} {block}"
    if r < 0.42:
        return cafe_pavilion(b, clear, rng, f, lx, ly, what)
    if r < 0.74:
        return bike_rack(b, clear, rng, f, lx, ly, what)
    return flower_stand(b, clear, rng, f, lx, ly, what)


def dress_band(b, clear, rng, block, side, yaw, wall=True):
    """The 15 m band on one side of a block: flower boxes on the shopfronts, bistro lights along them (only where
    there is a street wall to hang them on), and a corner feature at the side's +y corner."""
    cx, cy = block_inner(block)
    f = Frame(b, cx, cy, 0.0, yaw)
    entry = side == "front"
    placed = 0
    for k in range(-8, 5):
        if placed >= 4:
            break
        u = 525.0 + 430.0 * k              # 215 cm off every topiary (topiaries sit at 310 + 430k)
        if abs(u) > 2800.0 or (entry and abs(u) < 1300.0):
            continue
        if flower_box(b, clear, f, HALF + 200.0, u, rng, what=f"flower box {side} {block}"):
            placed += 1
    if wall:
        for u0 in (-2600.0, -1200.0, 200.0, 1600.0):
            u1 = u0 + 1300.0
            if entry and u0 < 900.0 and u1 > -900.0:
                continue
            wall_festoon(b, clear, f, u0, u1, f"bistro lights {side} {block}")
    corner_feature(b, clear, rng, f, HALF + 560.0, 2880.0, block, side)


def cafe_row_tables(b, clear, rng, block, fy):
    """Cafe tables on the square in front of its cafe row (the row's own awnings are over them)."""
    cx, cy = block_inner(block)
    f = Frame(b, cx, cy, 0.0, fy)
    for u in range(-2100, 2101, 700):
        pf = place_frame(b, clear, f, 1480.0, float(u), f.yaw, 150.0, 150.0, 280.0,
                         f"cafe table by the row {block}", max_slope=25.0)
        if pf is not None:
            cafe_table(pf, rng, chairs=rng.choice((2, 3)), umbrella="umbrella" if rng.random() < 0.5 else None)


def market_square(b, clear, rng, block):
    """The market in Old Town's square: six stalls round the fountain, bistro lights ringing it, flower boxes."""
    cx, cy = block_inner(block)
    f = Frame(b, cx, cy, 0.0, 0.0)
    names = ["Marrow & Sons", "The Turnip Cart", "Hesper's Blooms", "Pell's Preserves",
             "Old Town Provisions", "The Cinder Oven"]
    kinds = ["produce", "produce", "flower", "bread", "produce", "bread"]
    n = 0
    for k, a in enumerate((0.0, 60.0, 120.0, 180.0, 240.0, 300.0)):
        x, y = rel(0.0, 0.0, a, 1000.0, 0.0)
        if market_stall(b, clear, rng, f, x, y, a + 180.0, names[k], kinds[k], f"s{k + 1}", f"market stall {k + 1} {block}"):
            n += 1
    tops = []
    for k in range(8):
        a = k * 45.0 + 22.5
        x, y = rel(0.0, 0.0, a, 1350.0, 0.0)
        t = festoon_post(b, clear, f, x, y, f"market festoon post {block}")
        if t is not None:
            tops.append(t)
    for k in range(len(tops)):
        a, c = tops[k], tops[(k + 1) % len(tops)]
        festoon(b, clear, f, a[0], a[1], a[2], c[0], c[1], c[2], sag=65.0, what=f"market lights {block}")
    for k in range(4):
        a = k * 90.0 + 45.0
        x, y = rel(0.0, 0.0, a, 720.0, 0.0)
        flower_box(b, clear, f, x, y, rng, width=150.0)
    log(f"market square on {block}: {n} stalls, {len(tops)} festoon posts")


def clock_market(b, clear, rng, block):
    """The clock tower plaza: four stalls facing the tower and bistro lights on posts round it."""
    cx, cy = block_inner(block)
    f = Frame(b, cx, cy, 0.0, 0.0)
    names = ["Fenmore's Flowers", "The Kettle & Crumb", "Orrin's Fruit", "The Lantern Deli"]
    kinds = ["flower", "bread", "produce", "bread"]
    n = 0
    for k, a in enumerate((0.0, 90.0, 180.0, 270.0)):
        x, y = rel(0.0, 0.0, a, 900.0, 0.0)
        if market_stall(b, clear, rng, f, x, y, a + 180.0, names[k], kinds[k], f"c{k + 1}", f"clock stall {k + 1} {block}"):
            n += 1
    tops = []
    for k in range(4):
        a = k * 90.0
        x, y = rel(0.0, 0.0, a, 1600.0, 0.0)
        t = festoon_post(b, clear, f, x, y, f"clock festoon post {block}")
        if t is not None:
            tops.append(t)
    for k in range(len(tops)):
        a, c = tops[k], tops[(k + 1) % len(tops)]
        festoon(b, clear, f, a[0], a[1], a[2], c[0], c[1], c[2], sag=85.0, what=f"clock lights {block}")
    log(f"clock plaza on {block}: {n} stalls, {len(tops)} festoon posts")


def hotel_court(b, clear, rng, block, fy):
    """The boutique hotel's forecourt: two cafe pavilions and flower boxes flanking the entrance."""
    cx, cy = block_inner(block)
    f = Frame(b, cx, cy, 0.0, fy)
    for sy in (-1.0, 1.0):
        cafe_pavilion(b, clear, rng, f, 0.0, sy * 1250.0, f"hotel pavilion {block}")
        for u in (-600.0, 600.0):
            flower_box(b, clear, f, 1560.0, u, rng, width=160.0)


def court_tables(b, clear, rng, block, fy):
    """Extra cafe tables and flower boxes in the wine/bistro courts."""
    cx, cy = block_inner(block)
    f = Frame(b, cx, cy, 0.0, fy)
    for a in (0.0, 180.0):
        x, y = rel(0.0, 0.0, a, 600.0, 0.0)
        pf = place_frame(b, clear, f, x, y, a, 130.0, 130.0, 280.0, f"court table {block}", max_slope=10.0)
        if pf is not None:
            cafe_table(pf, rng, chairs=2)
    for sx in (-1.0, 1.0):
        flower_box(b, clear, f, sx * 1120.0, 0.0, rng, width=160.0)


def park_life(b, clear, rng, block):
    """A bike rack and a flower cart on the park's cross walks."""
    cx, cy = block_inner(block)
    f = Frame(b, cx, cy, 0.0, 0.0)
    bike_rack(b, clear, rng, f, 3900.0, 0.0, f"park bike rack {block}")
    flower_stand(b, clear, rng, f, -3900.0, 0.0, f"park flower cart {block}")


def oldtown_uses(blocks, centre):
    """The same whole-block use split r2_oldtown.py makes (same seeds), so this script knows which block is what."""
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
    clock = min(blocks, key=lambda bl: math.hypot(block_inner(bl)[0] - centre[0], block_inner(bl)[1] - centre[1]))
    if out.get(clock) != "clock_tower":
        other = next(bl for bl in out if out[bl] == "clock_tower")
        out[clock], out[other] = out[other], out[clock]
    return out


def dress_block(b, clear, rng, block, use):
    """One block: the band on every side, plus what its use leaves room for."""
    fy = front_yaw(block)
    walls = {"square": {"front"}, "clock_tower": {"back", "left", "right"}, "park": set()}.get(
        use, {"front", "left", "back", "right"})
    for side, yaw in side_yaws(fy).items():
        dress_band(b, clear, rng, block, side, yaw, wall=side in walls)
    if use == "square":
        market_square(b, clear, rng, block)
        cafe_row_tables(b, clear, rng, block, fy)
    elif use == "clock_tower":
        clock_market(b, clear, rng, block)
    elif use in ("wine_bar_row", "bistro_court"):
        court_tables(b, clear, rng, block, fy)
    elif use == "boutique_hotel":
        hotel_court(b, clear, rng, block, fy)
    elif use == "park":
        park_life(b, clear, rng, block)


# ------------------------------------------------------------------ run
def district_bounds():
    rs = [OP.block(bl) for bl in DP.theme_blocks(THEME)]
    return (min(r[0] for r in rs), max(r[1] for r in rs), min(r[2] for r in rs), max(r[3] for r in rs))


def run():
    global DISTRICT
    load_materials()            # before anything is destroyed: a missing material stops the run with the old build intact
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors (no other actor touched)")
    DISTRICT = district_bounds()
    log(f"Old Town district bounds: {DISTRICT}")
    clear = CC.Clearance(own_prefix=P, log=log)
    blocks = DP.theme_blocks(THEME)
    uses = oldtown_uses(blocks, DP.DISTRICTS[THEME]["centre"])
    log("uses: " + ", ".join(f"{bl}={uses[bl]}" for bl in sorted(blocks, key=OP.seed)))
    batch = Batch()
    for block in sorted(blocks, key=OP.seed):
        rng = random.Random(OP.seed(block) + 143)
        local = Batch()
        try:
            dress_block(local, clear, rng, block, uses[block])
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on {block} ({uses[block]}), nothing from it kept: {e}\n{traceback.format_exc()[-1500:]}")
            SKIPPED.append(f"{uses[block]} {block} (error)")
            continue
        batch.merge(local)
    batch.flush()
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
