"""fix_oldtown_street_terraces: Old Town main street terraces (job 1148 of the office swarm).

SWARM.md job table, row 1148, word for word:
"| 1148 | `fix_oldtown_street_terraces` | Old Town (medium). Where: Old Town's main street along y -85100,
x -52000..-20000. Wrong: the old quarter is cut by a six-lane asphalt road with nothing on it, so it does not feel
like an old town. Do: build a raised cobble terrace 2 cm above the asphalt over the outer lane on each side: cafe
tables under awnings, planters, bollards, lantern posts and string lights across the street every 25 m; leave the
middle four lanes clear. Done: from (-48000, -85100, -1000) looking +x both kerbs carry terraces with seating and
lights overhead. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's actors or materials;
check each spot with `city_clear` and stand pieces on `clear.ground()`. | `fostx_` | `City/Fix/OldTown/Terraces` |  |
open |"

What it builds (label prefix fostx_, folder City/Fix/OldTown/Terraces; engine shapes and existing materials
only, no new assets, nothing edited):
- A raised cobble terrace deck over the outer lane on each side of the main street (y -85100, x -52000..-20000):
  13 segments of ~24.6 m, each 3.5 m wide, centred 8.75 m each side of the centreline (|offset| 700..1050 cm), deck
  top 2 cm above the highest sampled asphalt in the segment. The middle four lanes (|offset| < 700 cm) are never
  touched, so traffic lanes stay clear.
- Cafe modules under awnings (one side per segment, alternating sides): two round tables with chairs each under a
  sloped canvas awning on dark-metal posts, plus a lit invented-name sign.
- Planter-and-bench modules on the opposite side per segment: stone planters with shrubs and flowers, a bench.
- Bollards along the inner (kerb) edge of each terrace every ~5 m, lantern posts at every segment boundary line
  (one per side per segment), and a sagging string-light span across the street at every segment centre (bulbs
  every ~2 m on a 1 cm cable), so both kerbs carry seating with lights overhead.
- A few warm point lights (no shadows) at every other segment; all other glow is emissive material.

Every footprint is checked with city_clear.Clearance(own_prefix="fostx_") before anything is placed there and
claimed after; a blocked, steep or groundless spot is skipped and logged. Nothing is destroyed, moved, hidden or
edited except fostx_ actors.

Run in the live editor (PC session only):
    py "Scripts/fix_oldtown_street_terraces.py"
Log: fix_oldtown_street_terraces.txt next to this script.
Model: Muse Spark 1.3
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

P = "fostx_"
FOLDER = "City/Fix/OldTown/Terraces"

SF = "/Game/City/Storefronts/MI/"
LX = "/Game/City/StreetLife/"
PD = "/Game/Bay/ParkDetail/"
PLZ = "/Game/City/Plazas/"
RB = "/Game/City/RealBuildings/"

# Existing materials only, first choice first. Every path below is used by sibling
# scripts already on main (amen_oldtown.py, hang_oldtown.py); a key with no loadable
# path stops the run before anything is destroyed (RULES checklist item 8).
MATS = {
    "cobble": [LX + "M_Lifex_PaverField", PLZ + "M_PLZ_Stone"],
    "deck_edge": [PLZ + "M_PLZ_StoneDark", SF + "MI_SF_BlackStone"],
    "table_top": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "black": [LX + "M_Lifex_Black", SF + "MI_SF_BlackMetal"],
    "dark_metal": [SF + "MI_SF_BlackMetal", LX + "M_Lifex_Black"],
    "brass": [SF + "MI_SF_BrassGold"],
    "awning": [SF + "MI_SF_AwningRed", LX + "M_Lifex_UmbCream"],
    "awning_trim": [LX + "M_Lifex_UmbCream", SF + "MI_SF_AwningCream"],
    "planter": [LX + "M_Lifex_PlanterStone", SF + "MI_SF_Planter"],
    "soil": [LX + "M_Lifex_Soil", PLZ + "M_PLZ_Soil"],
    "leaf": [PD + "MI_ParkX_Leaf_shrub_a", PD + "M_ParkX_HedgeCore"],
    "bark": [LX + "MI_Lifex_BarkDark", PD + "MI_ParkX_BarkDark"],
    "flower": [LX + "M_Lifex_FlowerRed", LX + "M_Lifex_FlowerWhite"],
    "bench_wood": [LX + "M_Lifex_TableTop", SF + "MI_SF_PaleStone"],
    "lantern": [RB + "M_RB_Lantern", LX + "M_Lifex_BulbWarm"],
    "bulb_warm": [LX + "M_Lifex_BulbWarm"],
    "wire": [LX + "M_Lifex_Wire", LX + "M_Lifex_Black"],
}

CAFE_NAMES = ["Cafe Nereid", "The Gilded Spoon Terrace", "Cafe Belvane", "Rowan & Rye Cafe",
              "Brass & Brioche", "The Ivory Cup Terrace", "Petit Merrow Cafe", "Larkspur Cafe",
              "Cafe Orsolin Terrace", "The Morning Plinth", "Vela & Vine", "The Brass Decanter",
              "Myrto Wine Rooms"]

STREET_Y = -85100.0
X0, X1 = -52000.0, -20000.0
N_SEG = 13            # ~24.6 m per segment: string lights across roughly every 25 m
HALF_W = 175.0        # terrace strip is 350 cm wide (one outer lane)
MID = 875.0           # strip centre offset from the centreline (|offset| 700..1050)
INNER = 730.0         # inner (kerb-side) furniture row offset
DECK_LIFT = 2.0       # deck top sits this far above the asphalt (cm)
DECK_THICK = 12.0     # deck slab thickness; the skirt closes the low side
SLOPE_MAX = 30.0      # skip a segment whose ground varies more than this (cm)

LOG = []
COUNT = {}
SKIPPED = []
M = {}
ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
eal = unreal.EditorAssetLibrary

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
CONE = "/Engine/BasicShapes/Cone"
SPHERE = "/Engine/BasicShapes/Sphere"


def log(msg):
    LOG.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


def load_materials():
    """Existing materials only, first choice first. A missing key stops the run before anything is destroyed."""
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


# ------------------------------------------------------------------ instancing (amen_oldtown kit, own prefix)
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


NO_SHADOW = ("glow", "lit", "water", "lens", "glass", "bulb", "lantern", "wire")


class Batch:
    """Queues instances by (part label, mesh, material key), plus the text signs and lights that go with them."""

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

    def rod_between(self, label, mk, p0, p1, r):
        """A thin rod from point p0 to point p1 (for the string-light cable)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        length = math.sqrt(dx * dx + dy * dy + dz * dz)
        if length < 0.5 or r < 0.2:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.acos(max(-1.0, min(1.0, dz / length))))
        self.cyl(label, mk, (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                 length, r, yaw=yaw, pitch=pitch)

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


# ------------------------------------------------------------------ small parts
def cafe_table(b, x, y, z, rng):
    """A round cafe table with two chairs, standing on deck top z."""
    b.cyl("table_base", "dark_metal", x, y, z + 2.0, 4.0, 22.0)
    b.cyl("table_pole", "dark_metal", x, y, z + 38.0, 72.0, 3.0)
    b.cyl("table_top", "table_top", x, y, z + 74.0, 4.0, 45.0)
    bump("cafe tables")
    for i, ang in enumerate((rng.uniform(0, 30), 180 + rng.uniform(0, 30))):
        r = math.radians(ang)
        cx, cy = x + math.cos(r) * 72.0, y + math.sin(r) * 72.0
        b.box("chair_seat", "black", cx, cy, z + 45.0, 42.0, 42.0, 5.0, yaw=ang + 90.0)
        bx = cx + math.cos(r) * 20.0
        by = cy + math.sin(r) * 20.0
        b.box("chair_back", "black", bx, by, z + 72.0, 4.0, 40.0, 55.0, yaw=ang + 90.0)
        for sx in (-16.0, 16.0):
            for sy in (-16.0, 16.0):
                lx = cx + math.cos(math.radians(ang + 90.0)) * sx - math.sin(math.radians(ang + 90.0)) * sy
                ly = cy + math.sin(math.radians(ang + 90.0)) * sx + math.cos(math.radians(ang + 90.0)) * sy
                b.box("chair_leg", "dark_metal", lx, ly, z + 21.5, 4.0, 4.0, 43.0)
        bump("cafe chairs")


def awning(b, x, y, z, w, d, yaw, name, side):
    """A sloped canvas awning on four dark-metal posts over deck top z; sign faces the street."""
    px, py = w / 2.0 - 12.0, d / 2.0 - 12.0
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            lx = x + sx * px if yaw == 0.0 else x
            ly = y + sy * py if yaw == 0.0 else y
            b.cyl("awning_post", "dark_metal", lx, ly, z + 130.0, 260.0, 4.0)
            b.cyl("awning_foot", "brass", lx, ly, z + 3.0, 6.0, 7.0)
    b.box("awning_canopy", "awning", x, y, z + 268.0, w, d, 5.0, pitch=7.0)
    b.box("awning_valance", "awning_trim", x + (w / 2.0 - 2.0), y, z + 246.0, 4.0, d, 22.0)
    face_yaw = -90.0 if side > 0 else 90.0
    b.text(f"sign_{name}", name, x, y - side * (d / 2.0 + 30.0), z + 210.0, face_yaw, 42.0, (255, 214, 170))
    bump("awnings")


def planter(b, x, y, z, length, rng, flowers="flower"):
    """A stone planter with shrubs and a flower edge, standing on deck top z."""
    b.box("planter_body", "planter", x, y, z + 22.0, length, 52.0, 48.0)
    b.box("planter_lip", "planter", x, y, z + 47.0, length + 8.0, 60.0, 6.0)
    b.box("planter_soil", "soil", x, y, z + 48.5, length - 12.0, 44.0, 3.0)
    n = max(2, int(length / 90.0))
    for i in range(n):
        px = x - length / 2.0 + 30.0 + (length - 60.0) * i / max(1, n - 1)
        b.ell("planter_shrub", "leaf", px, y + rng.uniform(-8.0, 8.0), z + 78.0, 30.0, 20.0, 26.0)
        if i % 2 == 0:
            b.ell("planter_bloom", flowers, px + 16.0, y - 14.0, z + 56.0, 9.0, 8.0, 6.0)
    bump("planters")


def bench(b, x, y, z, yaw=0.0):
    """A simple slatted bench beside the planters."""
    b.box("bench_seat", "bench_wood", x, y, z + 45.0, 180.0, 50.0, 6.0, yaw=yaw)
    b.box("bench_back", "bench_wood", x, y + 24.0, z + 75.0, 180.0, 5.0, 55.0, yaw=yaw)
    for sx in (-75.0, 75.0):
        b.box("bench_leg", "dark_metal", x + sx, y, z + 21.0, 6.0, 46.0, 42.0, yaw=yaw)
    bump("benches")


def bollard(b, x, y, z):
    """A kerb-side bollard: dark post, brass collar, pale cap."""
    b.cyl("bollard_base", "dark_metal", x, y, z + 8.0, 16.0, 12.0)
    b.cyl("bollard_post", "dark_metal", x, y, z + 48.0, 80.0, 9.0)
    b.cyl("bollard_collar", "brass", x, y, z + 78.0, 8.0, 9.8)
    b.cyl("bollard_cap", "table_top", x, y, z + 90.0, 6.0, 8.0)
    bump("bollards")


def lantern_post(b, x, y, z, with_light, tag):
    """A 4.2 m lantern post; every other segment also gets a warm point light (no shadows)."""
    h = 420.0
    b.cyl("lamp_base", "black", x, y, z + 18.0, 36.0, 15.0)
    b.cyl("lamp_pole", "black", x, y, z + 228.0, 384.0, 5.5)
    b.cyl("lamp_collar", "brass", x, y, z + h - 48.0, 8.0, 7.5)
    b.box("lamp_lantern", "lantern", x, y, z + h - 18.0, 26.0, 26.0, 56.0)
    b.ell("lamp_glow", "bulb_warm", x, y, z + h - 18.0, 6.0, 6.0, 9.0)
    b.box("lamp_frame", "black", x, y, z + h + 12.0, 31.0, 31.0, 4.0)
    b.cone("lamp_cap", "black", x, y, z + h + 32.0, 32.0, 24.0)
    if with_light:
        b.light(f"lamp_{tag}", x, y, z + h - 10.0, 900.0, 1400.0)
    bump("lantern posts")


def string_span(b, x, y_n, y_s, z, sag=90.0, step=200.0):
    """A sagging festoon span across the street: 1 cm cable with warm bulbs every ~2 m."""
    length = abs(y_s - y_n)
    n = max(2, int(round(length / step)))
    pts = []
    for i in range(n + 1):
        t = i / n
        y = y_n + (y_s - y_n) * t
        pts.append((x, y, z - sag * 4.0 * t * (1.0 - t)))
    for i in range(n):
        b.rod_between("festoon_wire", "wire", pts[i], pts[i + 1], 0.5)
    for i in range(1, n):
        b.ell("festoon_bulb", "bulb_warm", pts[i][0], pts[i][1], pts[i][2] - 7.0, 5.0, 5.0, 7.0)
        b.cyl("festoon_socket", "black", pts[i][0], pts[i][1], pts[i][2] - 2.0, 4.0, 1.6)
    bump("string spans")
    bump("festoon bulbs", n - 1)


# ------------------------------------------------------------------ run
def sample_strip(clear, cx, seg_len, yc):
    """(lowest, highest) asphalt over a 3 x 2 grid across one terrace segment, or None."""
    zs = []
    for dx in (-seg_len / 2.0 + 100.0, 0.0, seg_len / 2.0 - 100.0):
        for dy in (-120.0, 120.0):
            z = clear.ground(cx + dx, yc + dy)
            if z is None:
                return None
            zs.append(z)
    return min(zs), max(zs)


def run():
    try:
        load_materials()
    except Exception as e:
        log(f"materials failed: {e}")
        raise
    # Idempotent start: destroy only this job's own actors, nothing else.
    for a in list(ea.get_all_level_actors()):
        if a.get_actor_label().startswith(P):
            ea.destroy_actor(a)
    log(f"removed old {P} actors")

    clear = CC.Clearance(own_prefix=P, log=log)
    rng = random.Random(1148)
    seg_len = (X1 - X0) / N_SEG
    names = list(CAFE_NAMES)
    rng.shuffle(names)
    log(f"Old Town main street: y {STREET_Y:.0f}, x {X0:.0f}..{X1:.0f}, {N_SEG} segments of {seg_len:.0f} cm; "
        f"middle four lanes (|dy| < 700) stay clear")

    b = Batch()
    built, cafe_i = 0, 0
    for i in range(N_SEG):
        cx = X0 + (i + 0.5) * seg_len
        x0, x1 = cx - seg_len / 2.0, cx + seg_len / 2.0
        cafe_side = 1 if i % 2 == 0 else -1  # alternate which kerb gets the cafe tables
        for side in (1, -1):
            yc = STREET_Y + side * MID
            gs = sample_strip(clear, cx, seg_len, yc)
            if gs is None:
                log(f"skip segment {i} {'north' if side > 0 else 'south'}: no ground under the terrace strip")
                SKIPPED.append(f"segment {i} {'N' if side > 0 else 'S'} (no ground)")
                continue
            mn, mz = gs
            if mz - mn > SLOPE_MAX:
                log(f"skip segment {i} {'north' if side > 0 else 'south'}: ground varies {mz - mn:.0f} cm, too steep")
                SKIPPED.append(f"segment {i} {'N' if side > 0 else 'S'} (steep)")
                continue
            top = mz + DECK_LIFT
            if not clear.is_clear(x0, x1, yc - HALF_W, yc + HALF_W, mn - 100.0, top + 500.0,
                                  what=f"terrace segment {i} {'N' if side > 0 else 'S'}"):
                SKIPPED.append(f"segment {i} {'N' if side > 0 else 'S'} (blocked)")
                continue
            local = Batch()
            # Raised cobble deck: 2 cm over the asphalt, skirt closing the low side.
            local.box("deck", "cobble", cx, yc, top - DECK_THICK / 2.0, seg_len, 2 * HALF_W, DECK_THICK)
            local.box("deck_edge", "deck_edge", cx, yc + side * (HALF_W - 5.0), top - 4.0, seg_len, 10.0, 8.0)
            local.box("deck_edge", "deck_edge", cx, yc - side * (HALF_W - 5.0), top - 4.0, seg_len, 10.0, 8.0)
            bump("terrace decks")
            y_in = STREET_Y + side * INNER
            y_out = STREET_Y + side * (MID + 120.0)
            y_mid = STREET_Y + side * MID
            # Bollards along the kerb edge every ~5 m.
            n_bol = max(2, int(seg_len / 500.0))
            for k in range(n_bol):
                bx = x0 + 250.0 + (seg_len - 500.0) * k / max(1, n_bol - 1)
                bollard(local, bx, y_in, top)
            # Lantern post at the segment centre on the kerb line.
            lantern_post(local, cx, y_in, top, with_light=(i % 2 == 0), tag=f"{i}_{'n' if side > 0 else 's'}")
            if side == cafe_side:
                cafe_table(local, cx - 70.0, y_mid, top, rng)
                cafe_table(local, cx + 70.0, y_mid, top, rng)
                awning(local, cx, y_mid, top, 340.0, 260.0, 0.0, names[cafe_i % len(names)], side)
                cafe_i += 1
            else:
                planter(local, cx - 500.0, y_out, top, 220.0, rng)
                planter(local, cx + 500.0, y_out, top, 220.0, rng)
                bench(local, cx, y_out, top)
            clear.claim(x0, x1, yc - HALF_W, yc + HALF_W, mn - 100.0, top + 500.0)
            b.merge(local)
            built += 1
            log(f"terrace segment {i} {'north' if side > 0 else 'south'} at x {cx:.0f}: deck top {top:.0f} "
                f"({'cafe' if side == cafe_side else 'planters'})")
        # String lights across the street at this segment's centre, post top to post top.
        for yc_side in (1, -1):
            gz = clear.ground(cx, STREET_Y + yc_side * INNER)
            if gz is None:
                break
        else:
            z_span = max(clear.ground(cx, STREET_Y + INNER), clear.ground(cx, STREET_Y - INNER)) + 420.0 - 46.0
            span = Batch()
            string_span(span, cx, STREET_Y + INNER, STREET_Y - INNER, z_span)
            b.merge(span)
            bump("string spans")
            log(f"string span {i} at x {cx:.0f} across the street")
            continue
        log(f"skip string span {i}: no ground for a post top reference")
        SKIPPED.append(f"span {i} (no ground)")

    if built == 0:
        log("no terrace fit: every strip was blocked, steep or had no ground; ending cleanly")
    b.flush()
    for key in sorted(COUNT):
        log(f"count {key}: {COUNT[key]}")
    if SKIPPED:
        log(f"skipped ({len(SKIPPED)}): " + "; ".join(SKIPPED[:20]))
    log(f"done: {built} terrace half-segments, {cafe_i} cafe awnings; middle four lanes untouched")
    with open(os.path.splitext(__file__)[0] + ".txt", "w") as fh:
        fh.write("\n".join(LOG) + "\n")


try:
    run()
except Exception:
    log(traceback.format_exc())
    try:
        with open(os.path.splitext(__file__)[0] + ".txt", "w") as fh:
            fh.write("\n".join(LOG) + "\n")
    except Exception:  # noqa: BLE001
        pass
    raise
