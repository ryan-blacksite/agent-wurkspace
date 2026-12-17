"""amen_northwest: Northwest apartment amenities (job 291 of the office swarm).

SWARM.md job table, row 291, word for word:
"Apartment amenities (add-only): Northwest apartments: rooftop infinity pools and sky gardens on the midrises, a resident lagoon with a sand beach, a slide tower"

SWARM.md, "Apartment amenities (290-299, Dec 13): add-only", the rules that bind this job, word for word:
"Ryan's apartment rule (top of SWARM.md): over-the-top amenities people can explore and use, everything beautiful.
Every rule of the hangout layer (265-289) holds here too: additions only, your own prefix, Clearance, no people, no
real brands, logs, self-review passes, no final pass."
"Water that reads as water: the city's water material, tiled or stone pool edges, steps and ledges you can see
under the surface, sand beaches that slope into the water, wet-edge darkening. Never water hidden inside a solid
deck (see fix 264)."
"The amenities of the richest places in the world: lagoons and wave pools with beaches, slide towers, lazy rivers,
rooftop and cliff-edge infinity pools with glass edges, swim-up bars, sky gardens, cabanas, daybeds, fire pits,
palms, lifeguard stands, beach club lounges. Bright slide colours on steel towers with stairs to the top and a splash
pool at each exit."
"Rooftop pools: only on flat free roofs at least 15 m x 15 m, found the way city_rooftops.py finds roofs, 4 m
from rooftop plant, cranes, helipads and hatches, never on Ryan's tower."
"Rides (for job 290): for every slide or lazy river, write its centreline to unreal/Content/Rides/<prefix><n>.json
(points in cm along the middle of the water channel, tube or flume width, top and exit points), and put an actor
labelled <prefix>ride_<n> with the tag WurkRide at the top of the slide."

What it builds (label prefix amnwx_, folder City/Amenities/Northwest):
- Rooftop infinity pools (up to 3) on the flat roofs of job 38/83's apartment blocks (onwx_/nwix_ roof slabs),
  each at least 15 m above its block's street ground: a stone coping ring with an OPEN centre (never a solid slab
  over the water), the city's water plane below the coping, a wet dark band at the waterline, entry steps and an
  underwater ledge, a glass infinity edge on the view side, a paver sun deck (2 cm proud of the slab, never
  coplanar) with daybeds, umbrellas, planters, a glass roof-edge rail, a posted lit name sign and lanterns.
- Sky gardens (up to 3) on other flat roofs: a proud paver deck, lawn strips 8 cm proud of the pavers, planter rows
  with shrubs, a pergola with a lounge set, lanterns, a posted lit name sign and a glass edge rail.
- One resident lagoon complex on a clear flat ground lot: a sand beach deck ring with an OPEN water centre, the
  water 60 cm below the deck, a wet band at the rim, entry steps, a swim-up bar with stools in the shallows,
  cabanas with daybeds, beach daybeds and umbrellas, a lifeguard stand, fire pits, lanterns, a posted lit sign,
  and a slide tower on the same site: a steel tower on a skirted pad with solid stepped stairs to its top platform
  and two bright flumes running down into the lagoon shallows. Each flume's centreline is written to
  unreal/Content/Rides/amnwx_<n>.json and a tagged WurkRide actor stands at its top.

Where: only inside district_plan.theme_blocks("northwest") (outskirts E/F/G x N3/N4/N5). Every footprint is
checked with city_clear.Clearance(own_prefix="amnwx_") and claimed after; roofs keep 4 m from rtopx_ plant
(the clearance check sees it). Nothing is destroyed, moved, hidden or edited except amnwx_ actors.

Run in the live editor (PC session only):
    py "Scripts/amen_northwest.py"
Log: amen_northwest.txt next to this script.
Model: Muse Spark (job 291 original); photoreal pass job 492 by Muse Spark 1.3 Contributor.

Photoreal pass 492 keeps every pool, garden, lagoon and slide where it is, with these fixes:
- Roof pools: the paver deck used to run straight across the pool opening and the water sat
  22 cm under the host roof, so no water showed. The deck is now an open ring round the water,
  the water sits 6 cm under the deck, and new basin walls line the opening (fix 264 rule).
- Sky garden pergola: the beams ran across the posts and floated; they now rest post to post
  and the post-less middle beam is gone.
- Roof pool daybeds shift 50 cm outward so the turned beds no longer overhang the pool opening.
- Slide tower: run B's first tread floated 20 cm over the landing (now seated 4 cm into it),
  the landing gets two support legs, and a railed gangway with legs now bridges run B's top
  tread to the top platform (it used to stop 250 cm short and 64 cm low) with one gate tread up.
  Accepted: one tower leg passes through the gangway edge (reads as a structural column) and the
  gate tread meets the platform rail's corner post (reads as a gate post).
- Lagoon: skirt walls drop 6 cm so their tops no longer sit coplanar with the sand deck
  (flicker), the wet band rests 1 cm over the water instead of floating 4 cm, and the beach
  entry gains a fourth tread that lands under the water.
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
import re
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import district_plan as DP  # noqa: E402
import outskirts_plan as OP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary

P = "amnwx_"
FOLDER = "City/Amenities/Northwest"
ASSETS = "/Game/City/Amenities/Northwest"

GLASS_PATH = "/Game/City/Storefronts/MI/MI_SF_Glass"
WATER_PATH = "/Game/City/Plazas/M_PLZ_Water"
SAND_PATH = "/Game/City/Storefronts/MI/MI_SF_Sand"
SHRUB_PATH = "/Game/Exterior/Props/SM_ext_shrub"

POOL_NAMES = ["SKYLINE PLUNGE", "HIGHFIELD INFINITY", "ASTER ROOF POOL"]
GARDEN_NAMES = ["THE ROOF MEADOW", "ASTER SKY GARDEN", "HIGHFIELD GREENS"]
LAGOON_NAME = "THE HALDEN LAGOON"
SLIDE_NAMES = ["COVE RUN", "SKYFALL TWINS"]

MAX_ROOF_POOLS = 3
MAX_GARDENS = 3
ROOF_MIN_UP = 1500.0
ROOF_APART = 12000.0
ROOF_KEEP = 400.0
POOL_W, POOL_D = 1600.0, 700.0
GARDEN_W, GARDEN_D = 1500.0, 1100.0
DECK = 8.0

L = []
COUNT = {}
MAT = {}
MS = {}
MSH_LAWN = {}
MSH_STAIR = {}
SHRUB_OK = [False]


def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    COUNT[key] = COUNT.get(key, 0) + n


# ------------------------------------------------------------------ transforms / instancing
def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat_list, transforms):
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
    for i, m_ in enumerate(mat_list):
        if m_ is not None:
            comp.set_material(i, m_)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for m_ in comp.get_materials():
        if m_ is not None:
            mel.set_base_material_usage(m_.get_base_material(),
                                        unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    def __init__(self):
        self.q = {}

    def mesh(self, key, sm, mat, x, y, z, yaw=0.0, s=1.0):
        self.q.setdefault((key, sm), (mat, []))[1].append(xform(x, y, z, yaw, s))

    def flush(self):
        n = 0
        for (key, sm), (mat, ts) in sorted(self.q.items(), key=lambda kv: kv[0][0]):
            ism_actor(key, sm, [mat], ts)
            n += len(ts)
        log("instanced %d pieces in %d actors" % (n, len(self.q)))
        self.q = {}
        return n


def rel(ox, oy, yaw, lx, ly):
    r = math.radians(yaw)
    return ox + math.cos(r) * lx - math.sin(r) * ly, oy + math.sin(r) * lx + math.cos(r) * ly


def local_bounds(cx, cy, yaw, lx0, lx1, ly0, ly1):
    pts = [rel(cx, cy, yaw, lx, ly) for lx in (lx0, lx1) for ly in (ly0, ly1)]
    return (min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts))


def text_now(label, text, x, y, z, yaw, size, rgb=(255, 226, 180)):
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw % 360.0))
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
        log("text %s alignment not set (%s)" % (label, e))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb=(255, 196, 138)):
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    for prop, val in (("intensity", float(intensity)), ("attenuation_radius", float(radius)),
                      ("cast_shadows", False),
                      ("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))):
        try:
            c.set_editor_property(prop, val)
        except Exception:  # noqa: BLE001
            log("light %s: %s not set" % (label, prop))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def ride_marker(label, x, y, z):
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Rides")
    tagged = False
    try:
        cur = [str(t) for t in a.tags]
        if "WurkRide" not in cur:
            a.tags = cur + ["WurkRide"]
        tagged = True
    except Exception:  # noqa: BLE001
        pass
    if not tagged:
        try:
            a.add_tag("WurkRide")
            tagged = True
        except Exception as e:  # noqa: BLE001
            log("ride tag not set on %s (%s); PC must tag it WurkRide" % (label, e))
    bump("rides")
    return a


# ------------------------------------------------------------------ materials
def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log("note: %s ISM flag not set (%s)" % (name, e))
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
    mats = {
        "stone_pale": make_mat("M_Amnwx_StonePale", (0.72, 0.71, 0.68), 0.85, 0.0),
        "stone_dark": make_mat("M_Amnwx_StoneDark", (0.16, 0.16, 0.17), 0.70, 0.0),
        "wet_edge": make_mat("M_Amnwx_WetEdge", (0.23, 0.21, 0.18), 0.55, 0.0),
        "deck": make_mat("M_Amnwx_Deck", (0.66, 0.64, 0.60), 0.90, 0.0),
        "lawn": make_mat("M_Amnwx_Lawn", (0.13, 0.32, 0.10), 0.95, 0.0),
        "steel": make_mat("M_Amnwx_Steel", (0.52, 0.54, 0.56), 0.35, 0.9),
        "black": make_mat("M_Amnwx_Black", (0.030, 0.032, 0.036), 0.45, 0.7),
        "fabric_cream": make_mat("M_Amnwx_FabricCream", (0.80, 0.75, 0.66), 0.95, 0.0),
        "fabric_teal": make_mat("M_Amnwx_FabricTeal", (0.07, 0.30, 0.32), 0.95, 0.0),
        "leaf": make_mat("M_Amnwx_Leaf", (0.10, 0.26, 0.09), 0.90, 0.0),
        "soil": make_mat("M_Amnwx_Soil", (0.040, 0.038, 0.036), 0.95, 0.0),
        "slide_aqua": make_mat("M_Amnwx_SlideAqua", (0.05, 0.55, 0.65), 0.30, 0.0),
        "slide_coral": make_mat("M_Amnwx_SlideCoral", (0.85, 0.25, 0.20), 0.30, 0.0),
        "glow": make_mat("M_Amnwx_GlowWarm", (1.0, 0.62, 0.28), 0.5, 0.0, emit=6.0),
        "flame": make_mat("M_Amnwx_Flame", (1.0, 0.42, 0.10), 0.6, 0.0, emit=5.0),
    }
    for key, path in (("glass", GLASS_PATH), ("water", WATER_PATH), ("sand", SAND_PATH)):
        m = unreal.load_asset(path)
        if m is None:
            raise RuntimeError("existing material missing: %s" % path)
        mats[key] = m
    log("materials: %d made in %s + glass/water/sand" % (len(mats) - 3, ASSETS))
    return mats


# ------------------------------------------------------------------ generated meshes (MD kit as city_rooftops.py)
FLIP = True


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _norm(a):
    ln = math.sqrt(_dot(a, a)) or 1.0
    return (a[0] / ln, a[1] / ln, a[2] / ln)


def _rot(yaw=0.0, pitch=0.0, roll=0.0):
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    cr, sr = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    rz = ((cy, -sy, 0.0), (sy, cy, 0.0), (0.0, 0.0, 1.0))
    ry = ((cp, 0.0, sp), (0.0, 1.0, 0.0), (-sp, 0.0, cp))
    rx = ((1.0, 0.0, 0.0), (0.0, cr, -sr), (0.0, sr, cr))

    def mul(a, b):
        return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))
    return mul(rz, mul(ry, rx))


def _apply(m, p):
    return (m[0][0] * p[0] + m[0][1] * p[1] + m[0][2] * p[2],
            m[1][0] * p[0] + m[1][1] * p[1] + m[1][2] * p[2],
            m[2][0] * p[0] + m[2][1] * p[1] + m[2][2] * p[2])


class MD:
    def __init__(self):
        self.v, self.uv, self.t = [], [], []

    def _vert(self, p, uv=(0.0, 0.0)):
        self.v.append(tuple(float(c) for c in p))
        self.uv.append(uv)
        return len(self.v) - 1

    def quad(self, ps, face):
        i = [self._vert(p, u) for p, u in zip(ps, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)))]
        self.t += [(i[0], i[1], i[2], face), (i[0], i[2], i[3], face)]

    def add(self, other, off=(0.0, 0.0, 0.0), yaw=0.0, pitch=0.0, roll=0.0):
        m = _rot(yaw, pitch, roll)
        base = len(self.v)
        for p, u in zip(other.v, other.uv):
            q = _apply(m, p)
            self._vert((q[0] + off[0], q[1] + off[1], q[2] + off[2]), u)
        for a, b, c, (mode, ref) in other.t:
            if mode == "dir":
                ref2 = _apply(m, ref)
            else:
                q = _apply(m, ref)
                ref2 = (q[0] + off[0], q[1] + off[1], q[2] + off[2])
            self.t.append((a + base, b + base, c + base, (mode, ref2)))
        return self

    def box(self, x0, x1, y0, y1, z0, z1, e=1.0):
        sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
        e = max(0.0, min(e, sx / 2.2, sy / 2.2, sz / 2.2))
        a, b, c = sx / 2.0, sy / 2.0, sz / 2.0
        A, B, C = a - e, b - e, c - e
        o = ((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0)
        face = ("away", o)

        def Pp(x, y, z):
            return (o[0] + x, o[1] + y, o[2] + z)
        for s in (-1.0, 1.0):
            self.quad([Pp(s * a, -B, -C), Pp(s * a, B, -C), Pp(s * a, B, C), Pp(s * a, -B, C)], face)
            self.quad([Pp(-A, s * b, -C), Pp(A, s * b, -C), Pp(A, s * b, C), Pp(-A, s * b, C)], face)
            self.quad([Pp(-A, -B, s * c), Pp(A, -B, s * c), Pp(A, B, s * c), Pp(-A, B, s * c)], face)
        if e <= 0.0:
            return self
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                self.quad([Pp(s1 * a, s2 * B, -C), Pp(s1 * A, s2 * b, -C),
                           Pp(s1 * A, s2 * b, C), Pp(s1 * a, s2 * B, C)], face)
                self.quad([Pp(s1 * a, -B, s2 * C), Pp(s1 * A, -B, s2 * c),
                           Pp(s1 * A, B, s2 * c), Pp(s1 * a, B, s2 * C)], face)
                self.quad([Pp(-A, s1 * b, s2 * C), Pp(-A, s1 * B, s2 * c),
                           Pp(A, s1 * B, s2 * c), Pp(A, s1 * b, s2 * C)], face)
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                for s3 in (-1.0, 1.0):
                    i = [self._vert(Pp(s1 * a, s2 * B, s3 * C)), self._vert(Pp(s1 * A, s2 * b, s3 * C)),
                         self._vert(Pp(s1 * A, s2 * B, s3 * c))]
                    self.t.append((i[0], i[1], i[2], face))
        return self

    def bar(self, p0, p1, w, h=None, up=(0.0, 0.0, 1.0)):
        h = w if h is None else h
        d = _norm(_sub(p1, p0))
        s = _cross(d, up)
        if _dot(s, s) < 1e-6:
            s = _cross(d, (1.0, 0.0, 0.0))
        s = _norm(s)
        t = _cross(s, d)
        return self.prism(p0, p1, (s[0] * w / 2, s[1] * w / 2, s[2] * w / 2),
                          (t[0] * h / 2, t[1] * h / 2, t[2] * h / 2))

    def prism(self, p0, p1, sv, tv):
        mid = ((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0)
        face = ("away", mid)

        def corner(p, i, j):
            return (p[0] + i * sv[0] + j * tv[0], p[1] + i * sv[1] + j * tv[1], p[2] + i * sv[2] + j * tv[2])
        ring = ((-1, -1), (1, -1), (1, 1), (-1, 1))
        for k in range(4):
            i0, j0 = ring[k]
            i1, j1 = ring[(k + 1) % 4]
            self.quad([corner(p0, i0, j0), corner(p0, i1, j1), corner(p1, i1, j1), corner(p1, i0, j0)], face)
        self.quad([corner(p0, i, j) for i, j in ring], face)
        self.quad([corner(p1, i, j) for i, j in ring], face)
        return self

    def lathe(self, cx, cy, prof, n=24, top=True, bottom=False, inner=False):
        rows = []
        for (z, r) in prof:
            rows.append([self._vert((cx + r * math.cos(2 * math.pi * j / n), cy + r * math.sin(2 * math.pi * j / n), z),
                                    (j / float(n), z / 100.0)) for j in range(n + 1)])
        face = ("in" if inner else "out", (cx, cy, 0.0))
        for i in range(len(rows) - 1):
            for j in range(n):
                a, b, c, d = rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]
                self.t += [(a, b, c, face), (a, c, d, face)]
        for cap, (z, r), up in ((top, prof[-1], 1.0), (bottom, prof[0], -1.0)):
            if cap and r > 0.01:
                self.disc(cx, cy, z, r, n, up)
        return self

    def cyl(self, cx, cy, z0, z1, r, n=16, top=True, bottom=False):
        return self.lathe(cx, cy, [(z0, r), (z1, r)], n, top, bottom)

    def disc(self, cx, cy, z, r, n=20, up=1.0):
        c = self._vert((cx, cy, z))
        rim = [self._vert((cx + r * math.cos(2 * math.pi * j / n), cy + r * math.sin(2 * math.pi * j / n), z))
               for j in range(n)]
        for j in range(n):
            self.t.append((c, rim[j], rim[(j + 1) % n], ("dir", (0.0, 0.0, up))))
        return self

    def tube(self, cx, cy, z0, z1, ro, ri, n=16):
        self.lathe(cx, cy, [(z0, ro), (z1, ro)], n, top=False)
        self.lathe(cx, cy, [(z0, ri), (z1, ri)], n, top=False, inner=True)
        for j in range(n):
            a0, a1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
            c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
            self.quad([(cx + ri * c0, cy + ri * s0, z1), (cx + ro * c0, cy + ro * s0, z1),
                       (cx + ro * c1, cy + ro * s1, z1), (cx + ri * c1, cy + ri * s1, z1)], ("dir", (0.0, 0.0, 1.0)))
        return self


def oriented(md):
    out = []
    for a, b, c, (mode, ref) in md.t:
        pa, pb, pc = md.v[a], md.v[b], md.v[c]
        n = _cross(_sub(pb, pa), _sub(pc, pa))
        cen = ((pa[0] + pb[0] + pc[0]) / 3.0, (pa[1] + pb[1] + pc[1]) / 3.0, (pa[2] + pb[2] + pc[2]) / 3.0)
        if mode == "dir":
            want = ref
        elif mode in ("out", "in"):
            want = (cen[0] - ref[0], cen[1] - ref[1], 0.0)
            if mode == "in":
                want = (-want[0], -want[1], 0.0)
        else:
            want = _sub(cen, ref)
        out.append((a, b, c) if _dot(n, want) >= 0.0 else (a, c, b))
    return out


MESH_TRIS = {}


def mesh_asset(name, md):
    path = "%s/%s" % (ASSETS, name)
    sm = unreal.load_asset(path) if eal.does_asset_exist(path) else None
    if sm is None:
        sm = tools.create_asset(name, ASSETS, unreal.StaticMesh, None)
    if sm is None:
        raise RuntimeError("could not create mesh %s" % path)
    d = unreal.StaticMesh.create_static_mesh_description(sm)
    d.reserve_new_vertices(len(md.v))
    d.reserve_new_vertex_instances(len(md.v))
    d.reserve_new_triangles(len(md.t))
    vi = []
    for (x, y, z), (u, v) in zip(md.v, md.uv):
        vid = d.create_vertex()
        d.set_vertex_position(vid, unreal.Vector(x, y, z))
        ins = d.create_vertex_instance(vid)
        d.set_vertex_instance_uv(ins, unreal.Vector2D(u, v), 0)
        vi.append(ins)
    pg = d.create_polygon_group()
    d.set_polygon_group_material_slot_name(pg, "m")
    for a, b, c in oriented(md):
        d.create_triangle(pg, [vi[a], vi[c], vi[b]] if FLIP else [vi[a], vi[b], vi[c]])
    sm.build_from_static_mesh_descriptions([d], False, False)
    for _ in range(max(1, sm.get_num_sections(0)) - len(sm.static_materials)):
        sm.add_material(unreal.load_asset("/Engine/EngineMaterials/DefaultMaterial"))
    MESH_TRIS[name] = len(md.t)
    return sm


# -- piece meshes (local frame: base at z 0, centred on 0,0 unless noted)
def m_pavers(w, d):
    md = MD()
    nx = max(2, int(round(w / 112.0)))
    ny = max(2, int(round(d / 112.0)))
    tw, td = w / nx, d / ny
    for i in range(nx):
        for j in range(ny):
            x0 = -w / 2 + i * tw
            y0 = -d / 2 + j * td
            md.box(x0 + 1.6, x0 + tw - 1.6, y0 + 1.6, y0 + td - 1.6, -6.0, 0.0, 0.8)
    return [("pavers", md, "deck")]


def m_slab(w, d, depth, mat):
    return [("slab", MD().box(-w / 2, w / 2, -d / 2, d / 2, -depth, 0.0, 3.0), mat)]


def m_coping_strip(ln):
    return [("coping", MD().box(-ln / 2, ln / 2, -30.0, 30.0, -32.0, 0.0, 2.0), "stone_pale")]


def m_sand_strip(w, d):
    return [("sand", MD().box(-w / 2, w / 2, -d / 2, d / 2, -32.0, 0.0, 2.0), "sand")]


def m_water_plane(w, d):
    return [("water", MD().box(-w / 2, w / 2, -d / 2, d / 2, -2.0, 0.0, 0.0), "water")]


def m_wet_band(ln):
    return [("wet", MD().box(-ln / 2, ln / 2, -14.0, 14.0, -1.2, 0.0, 0.0), "wet_edge")]


def m_pool_step(w):
    return [("step", MD().box(-w / 2, w / 2, -15.0, 15.0, -20.0, 0.0, 1.5), "stone_pale")]


def m_poolwall(ln):
    return [("wall", MD().box(-ln / 2, ln / 2, -5.0, 5.0, -70.0, 0.0, 1.0), "stone_pale")]


def m_glass_pane(ln, h=107.0):
    return [("pane", MD().box(-ln / 2, ln / 2, -2.0, 2.0, 0.0, h, 0.4), "glass")]


def m_rail_post(h=107.0):
    return [("post", MD().box(-2.5, 2.5, -2.5, 2.5, 0.0, h, 0.4), "black")]


def m_rail_bar(ln):
    md = MD().bar((-ln / 2, 0.0, 107.0), (ln / 2, 0.0, 107.0), 5.0)
    md.bar((-ln / 2, 0.0, 55.0), (ln / 2, 0.0, 55.0), 3.0)
    return [("rail", md, "steel")]


def m_daybed():
    frame = MD().box(-100.0, 100.0, -40.0, 40.0, 18.0, 34.0, 2.0)
    for dx in (-85.0, 85.0):
        for dy in (-30.0, 30.0):
            frame.cyl(dx, dy, 0.0, 18.0, 3.0, 8)
    fabric = MD().box(-104.0, 104.0, -44.0, 44.0, 34.0, 52.0, 4.0)
    fabric.box(-104.0, -60.0, -44.0, 44.0, 52.0, 78.0, 4.0)
    return [("frame", frame, "black"), ("pad", fabric, "fabric_cream")]


def m_umbrella():
    canopy = MD().lathe(0.0, 0.0, [(196.0, 150.0), (222.0, 70.0), (238.0, 26.0)], 8, top=True)
    pole = MD().cyl(0.0, 0.0, 0.0, 254.0, 2.6, 8)
    pole.cyl(0.0, 0.0, 0.0, 5.0, 26.0, 12)
    return [("canopy", canopy, "fabric_teal"), ("pole", pole, "black")]


def m_cabana_post():
    return [("post", MD().box(-6.0, 6.0, -6.0, 6.0, 0.0, 260.0, 1.0), "black")]


def m_cabana_roof():
    md = MD().box(-190.0, 190.0, -150.0, 150.0, 260.0, 272.0, 2.0)
    md.box(-190.0, 190.0, -150.0, -138.0, 248.0, 260.0, 1.0)
    md.box(-190.0, 190.0, 138.0, 150.0, 248.0, 260.0, 1.0)
    return [("roof", md, "fabric_cream")]


def m_planter():
    body = MD().box(-46.0, 46.0, -46.0, 46.0, 0.0, 56.0, 2.0)
    body.box(-46.0, 46.0, -46.0, -36.0, 56.0, 66.0, 1.0)
    body.box(-46.0, 46.0, 36.0, 46.0, 56.0, 66.0, 1.0)
    body.box(-46.0, -36.0, -36.0, 36.0, 56.0, 66.0, 1.0)
    body.box(36.0, 46.0, -36.0, 36.0, 56.0, 66.0, 1.0)
    soil = MD().box(-38.0, 38.0, -38.0, 38.0, 58.0, 63.0, 1.0)
    return [("body", body, "stone_dark"), ("soil", soil, "soil")]


def m_shrub_blob():
    md = MD().cyl(0.0, 0.0, 0.0, 14.0, 3.0, 8, top=False)
    md.lathe(0.0, 0.0, [(10.0, 24.0), (26.0, 34.0), (44.0, 30.0), (60.0, 16.0), (68.0, 3.0)], 12,
              top=True, bottom=True)
    return [("blob", md, "leaf")]


def m_fire_pit():
    stone = MD().cyl(0.0, 0.0, 0.0, 6.0, 58.0, 16)
    stone.tube(0.0, 0.0, 4.0, 38.0, 56.0, 42.0, 16)
    flame = MD().lathe(0.0, 0.0, [(36.0, 12.0), (52.0, 15.0), (68.0, 8.0), (80.0, 2.0)], 10, top=False, bottom=True)
    return [("stone", stone, "stone_dark"), ("flame", flame, "flame")]


def m_lantern():
    pole = MD().cyl(0.0, 0.0, 0.0, 260.0, 3.5, 8)
    head = MD().box(-14.0, 14.0, -14.0, 14.0, 260.0, 300.0, 1.0)
    glow = MD().box(-10.0, 10.0, -10.0, 10.0, 264.0, 296.0, 0.5)
    cap = MD().box(-17.0, 17.0, -17.0, 17.0, 300.0, 306.0, 1.0)
    return [("pole", pole, "black"), ("head", head, "black"), ("glow", glow, "glow"), ("cap", cap, "black")]


def m_lifeguard():
    legs = MD()
    for sx in (-70.0, 70.0):
        for sy in (-50.0, 50.0):
            legs.box(sx - 5, sx + 5, sy - 5, sy + 5, 0.0, 240.0, 0.8)
    hut = MD().box(-90.0, 90.0, -70.0, 70.0, 240.0, 330.0, 2.0)
    hut.box(-100.0, 100.0, -80.0, 80.0, 330.0, 342.0, 2.0)
    hut.box(-100.0, 100.0, -80.0, 80.0, 236.0, 240.0, 1.0)
    rail = MD()
    rail.bar((-90.0, 74.0, 240.0), (90.0, 74.0, 240.0), 4.0)
    rail.bar((-90.0, 74.0, 240.0), (-90.0, 74.0, 290.0), 4.0)
    rail.bar((90.0, 74.0, 240.0), (90.0, 74.0, 290.0), 4.0)
    return [("legs", legs, "steel"), ("hut", hut, "fabric_cream"), ("rail", rail, "black")]


def m_swim_bar(ln):
    body = MD().box(-ln / 2, ln / 2, -29.0, 29.0, -70.0, 40.0, 2.0)
    top = MD().box(-ln / 2 - 12.0, ln / 2 + 12.0, -40.0, 40.0, 40.0, 46.0, 2.0)
    return [("body", body, "stone_dark"), ("top", top, "stone_pale")]


def m_stool():
    seat = MD().cyl(0.0, 0.0, 20.0, 27.0, 19.5, 14)
    frame = MD().cyl(0.0, 0.0, -60.0, 20.0, 3.5, 8)
    return [("seat", seat, "fabric_teal"), ("frame", frame, "steel")]


def m_tower_leg(h):
    return [("leg", MD().box(-14.0, 14.0, -14.0, 14.0, 0.0, h, 1.5), "steel")]


def m_platform(w, d):
    md = MD().box(-w / 2, w / 2, -d / 2, d / 2, -10.0, 0.0, 1.5)
    rail = MD()
    for y in (-d / 2, d / 2):
        for x in (-w / 2, 0.0, w / 2):
            rail.box(x - 2.5, x + 2.5, y - 2.5, y + 2.5, 0.0, 100.0, 0.5)
        rail.bar((-w / 2, y, 100.0), (w / 2, y, 100.0), 4.0)
    for x in (-w / 2, w / 2):
        for y in (-d / 2, d / 2):
            rail.box(x - 2.5, x + 2.5, y - 2.5, y + 2.5, 0.0, 100.0, 0.5)
        rail.bar((x, -d / 2, 100.0), (x, d / 2, 100.0), 4.0)
    return [("deck", md, "steel"), ("rail", rail, "black")]


def m_landing():
    return [("landing", MD().box(-200.0, 200.0, -200.0, 200.0, 0.0, 60.0, 1.5), "steel")]


def m_bent_post(h):
    return [("bent", MD().box(-9.0, 9.0, -9.0, 9.0, 0.0, h, 1.0), "steel")]


def m_splash_rim(r=260.0):
    return [("rim", MD().tube(0.0, 0.0, 0.0, 40.0, r, r - 50.0, 24), "stone_pale")]


def m_pergola_post():
    return [("post", MD().box(-8.0, 8.0, -8.0, 8.0, 0.0, 280.0, 1.2), "black")]


def m_pergola_beam(ln):
    return [("beam", MD().box(-ln / 2, ln / 2, -6.0, 6.0, 0.0, 12.0, 1.0), "black")]


def m_bench():
    slats = MD().box(-90.0, 90.0, -22.0, 22.0, 45.0, 49.0, 1.0)
    frame = MD()
    for fx in (-70.0, 70.0):
        frame.box(fx - 4.0, fx + 4.0, -20.0, 20.0, 0.0, 45.0, 1.0)
    return [("slats", slats, "deck"), ("frame", frame, "black")]


def m_sofa():
    frame = MD().box(-100.0, 100.0, -40.0, 40.0, 12.0, 30.0, 1.5)
    fabric = MD().box(-104.0, 104.0, -44.0, 44.0, 30.0, 56.0, 4.0)
    back = MD().box(-104.0, 104.0, -9.0, 9.0, -32.0, 32.0, 4.0)
    fabric.add(back, (0.0, -37.0, 66.0), roll=12.0)
    return [("frame", frame, "black"), ("fabric", fabric, "fabric_cream")]


def m_sign_panel(w=560.0):
    board = MD().box(-w / 2, w / 2, -4.0, 4.0, 0.0, 90.0, 1.5)
    glow = MD().box(-w / 2 + 12.0, w / 2 - 12.0, 4.0, 6.0, 12.0, 78.0, 0.5)
    return [("board", board, "stone_dark"), ("glow", glow, "glow")]


def m_flume_between(p0, p1, slide_mk):
    # open flume trough from p0 to p1 in world space: floor + two side walls + a water strip
    d = _norm(_sub(p1, p0))
    up = (0.0, 0.0, 1.0)
    s = _cross(d, up)
    if _dot(s, s) < 1e-6:
        s = (1.0, 0.0, 0.0)
    s = _norm(s)
    wall_lo0 = (p0[0] + s[0] * 60.0, p0[1] + s[1] * 60.0, p0[2] + 3.0)
    wall_lo1 = (p1[0] + s[0] * 60.0, p1[1] + s[1] * 60.0, p1[2] + 3.0)
    wall_hi0 = (p0[0] - s[0] * 60.0, p0[1] - s[1] * 60.0, p0[2] + 3.0)
    wall_hi1 = (p1[0] - s[0] * 60.0, p1[1] - s[1] * 60.0, p1[2] + 3.0)
    shell = MD().prism(p0, p1, (s[0] * 60.0, s[1] * 60.0, 0.0), (0.0, 0.0, 3.0))
    shell.prism(wall_lo0, wall_lo1, (0.0, 0.0, 21.0), (s[0] * 6.0, s[1] * 6.0, 0.0))
    shell.prism(wall_hi0, wall_hi1, (0.0, 0.0, 21.0), (s[0] * 6.0, s[1] * 6.0, 0.0))
    water = MD().prism((p0[0], p0[1], p0[2] + 4.0), (p1[0], p1[1], p1[2] + 4.0),
                       (s[0] * 50.0, s[1] * 50.0, 0.0), (0.0, 0.0, 1.5))
    return [(shell, slide_mk), (water, "water")]


def build_meshes():
    out = {}

    def reg(piece, parts):
        out[piece] = []
        for key, md, mk in parts:
            name = "SM_Amnwx_" + "".join(w.capitalize() for w in key.split("_"))
            tag = piece + "/" + key
            if tag not in MESH_TRIS:
                MSH_TMP[tag] = mesh_asset(name, md)
            out[piece].append((key, MSH_TMP[tag], mk))

    MSH_TMP = {}
    reg("deckpoolNS", m_pavers(POOL_W + 1200.0, 600.0))
    reg("deckpoolEW", m_pavers(600.0, POOL_D))
    reg("poolwallL", m_poolwall(POOL_W))
    reg("poolwallS", m_poolwall(POOL_D))
    reg("deckgarden", m_pavers(GARDEN_W, GARDEN_D))
    reg("copingL", m_coping_strip(POOL_W + 120.0))
    reg("copingS", m_coping_strip(POOL_D))
    reg("sandNS", m_sand_strip(4800.0, 300.0))
    reg("sandEW", m_sand_strip(300.0, 2800.0))
    reg("sandLink", m_sand_strip(500.0, 3400.0))
    reg("poolwater", m_water_plane(POOL_W, POOL_D))
    reg("lagoonwater", m_water_plane(4200.0, 2800.0))
    reg("wetL", m_wet_band(POOL_W + 60.0))
    reg("lagoonwet", m_wet_band(4300.0))
    reg("step", m_pool_step(300.0))
    reg("lagoonstep", m_pool_step(600.0))
    reg("pane200", m_glass_pane(200.0))
    reg("paneinf", m_glass_pane(POOL_D, 150.0))
    reg("post", m_rail_post())
    reg("rail200", m_rail_bar(200.0))
    reg("daybed", m_daybed())
    reg("umbrella", m_umbrella())
    reg("cpost", m_cabana_post())
    reg("croof", m_cabana_roof())
    reg("planter", m_planter())
    reg("blob", m_shrub_blob())
    reg("fire", m_fire_pit())
    reg("lantern", m_lantern())
    reg("lifeguard", m_lifeguard())
    reg("swimbar", m_swim_bar(600.0))
    reg("stool", m_stool())
    reg("leg", m_tower_leg(1200.0))
    reg("platform", m_platform(500.0, 500.0))
    reg("skirtL", m_slab(7300.0, 40.0, 230.0, "stone_dark"))
    reg("skirtS", m_slab(40.0, 3400.0, 230.0, "stone_dark"))
    reg("pad", m_slab(2000.0, 2000.0, 220.0, "stone_dark"))
    reg("landing", m_landing())
    reg("bent", m_bent_post(700.0))
    reg("splash", m_splash_rim())
    reg("ppost", m_pergola_post())
    reg("pbeam4", m_pergola_beam(400.0))
    reg("bench", m_bench())
    reg("sofa", m_sofa())
    reg("sign", m_sign_panel())
    reg("signwide", m_sign_panel(760.0))
    for i in range(10):
        name = "SM_Amnwx_Stair%d" % i
        if ("stair/%d" % i) not in MESH_TRIS:
            MSH_STAIR[i] = mesh_asset(name, MD().box(-200.0, 200.0, -50.0, 50.0, 0.0, 60.0 * (i + 1), 1.5))
    log("meshes: " + ", ".join("%s %d" % (k, v) for k, v in sorted(MESH_TRIS.items())))
    return out


# ------------------------------------------------------------------ site helpers
def ground_grid(clear, cx, cy, w, d, yaw=0.0, n=5, m=3):
    pts = []
    for i in range(n):
        for j in range(m):
            lx = -w / 2 + w * i / max(1, n - 1)
            ly = -d / 2 + d * j / max(1, m - 1)
            wx, wy = rel(cx, cy, yaw, lx, ly)
            z = clear.ground(wx, wy)
            if z is None:
                return None
            pts.append(z)
    return pts


def roof_at(clear, x, y):
    for _ in range(8):
        r = unreal.SystemLibrary.line_trace_single(clear.world, unreal.Vector(x, y, 60000.0),
                                                   unreal.Vector(x, y, -20000.0),
                                                   unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                                                   True, [], unreal.DrawDebugTrace.NONE, True)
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
            continue
        lab = actor.get_actor_label() if actor is not None else ""
        return t[5].z, lab
    return None, ""


def is_host_roof(label):
    return label.startswith(("onwx_", "nwix_")) and "roof" in label.lower()


def roof_flat(clear, x, y, z, r=750.0):
    for k in range(8):
        a = math.radians(k * 45.0)
        zn, who = roof_at(clear, x + r * math.cos(a), y + r * math.sin(a))
        if zn is None or abs(zn - z) > 80.0 or not is_host_roof(who):
            return False
    return True


def street_ground(clear, x, y, r=6000.0):
    """Lowest ground on a ring round (x, y): the street/plaza level near a building (traces on the roof itself
    would read the roof, so the roof's own height is never the answer). None when nothing hits."""
    zs = []
    for k in range(8):
        a = math.radians(k * 45.0)
        z = clear.ground(x + r * math.cos(a), y + r * math.sin(a))
        if z is not None:
            zs.append(z)
    return min(zs) if zs else None


def deck_supported(clear, x, y, z, hw, hd):
    """Every corner and edge midpoint of a roof deck sits on the same host roof slab (no cantilever past an edge)."""
    for lx, ly in ((-hw, -hd), (hw, -hd), (-hw, hd), (hw, hd),
                   (0.0, -hd), (0.0, hd), (-hw, 0.0), (hw, 0.0)):
        zn, who = roof_at(clear, x + lx, y + ly)
        if zn is None or abs(zn - z) > 80.0 or not is_host_roof(who):
            return False
    return True


def find_roofs(clear):
    cands = []
    for bname in DP.theme_blocks("northwest"):
        try:
            x0, x1, y0, y1 = OP.block(bname)
        except Exception:  # noqa: BLE001
            continue
        rng = random.Random(OP.seed(bname))
        for _ in range(14):
            x = rng.uniform(x0 + OP.EDGE_KEEP, x1 - OP.EDGE_KEEP)
            y = rng.uniform(y0 + OP.EDGE_KEEP, y1 - OP.EDGE_KEEP)
            z, who = roof_at(clear, x, y)
            if z is None or not is_host_roof(who):
                continue
            street = street_ground(clear, x, y)
            if street is None or z - street < ROOF_MIN_UP:
                continue
            if not roof_flat(clear, x, y, z):
                continue
            cands.append((z, x, y, bname))
    cands.sort(key=lambda c: (-c[0], c[1], c[2]))
    log("roof candidates: %d on onwx_/nwix_ roof slabs" % len(cands))
    return cands


# ------------------------------------------------------------------ place helpers (local frame at cx, cy, z0 turned yaw)
def put_shrub(b, cx, cy, z0, yaw, lx, ly, rng):
    wx, wy = rel(cx, cy, yaw, lx, ly)
    for key, sm, mk in MS["planter"]:
        b.mesh("planter_%s" % key, sm, MAT[mk], wx, wy, z0)
    if SHRUB_OK[0]:
        try:
            sm = unreal.load_asset(SHRUB_PATH)
        except Exception:  # noqa: BLE001
            sm = None
        if sm is not None:
            b.mesh("shrub_live", sm, None, wx, wy, z0 + 63.0, rng.uniform(0.0, 360.0), rng.uniform(0.45, 0.6))
            return
    for key, sm, mk in MS["blob"]:
        b.mesh("shrub_%s" % key, sm, MAT[mk], wx, wy, z0 + 10.0)


def glass_run(b, cx, cy, z0, yaw, lx0, lx1, ly, tag):
    n = max(1, int(math.ceil((lx1 - lx0) / 200.0)))
    step = (lx1 - lx0) / n
    for i in range(n + 1):
        wx, wy = rel(cx, cy, yaw, lx0 + i * step, ly)
        for key, sm, mk in MS["post"]:
            b.mesh("%s_post" % tag, sm, MAT[mk], wx, wy, z0)
    for i in range(n):
        wx, wy = rel(cx, cy, yaw, lx0 + (i + 0.5) * step, ly)
        for key, sm, mk in MS["pane200"]:
            b.mesh("%s_pane" % tag, sm, MAT[mk], wx, wy, z0, yaw, step / 200.0)
        for key, sm, mk in MS["rail200"]:
            b.mesh("%s_rail" % tag, sm, MAT[mk], wx, wy, z0, yaw, step / 200.0)


def put_sign(b, texts, cx, cy, z0, yaw, lx, ly, words, wide=False):
    wx, wy = rel(cx, cy, yaw, lx, ly)
    for k, ox in enumerate((-140.0, 140.0)):
        px, py = rel(wx, wy, yaw, ox, -12.0)
        for key, sm, mk in MS["cpost"]:
            b.mesh("sign_post%d_%s" % (k, key), sm, MAT[mk], px, py, z0)
    for key, sm, mk in MS["signwide" if wide else "sign"]:
        b.mesh("sign_%s" % key, sm, MAT[mk], wx, wy, z0 + 120.0, yaw)
    texts.append((words, words, wx, wy, z0 + 172.0, yaw + 90.0, 44.0))


# ------------------------------------------------------------------ builders
def build_roof_pool(clear, b, texts, lights, x, y, z, name):
    yaw = 0.0
    hw, hd = (POOL_W + 1200.0) / 2, (POOL_D + 1200.0) / 2
    x0, x1, y0, y1 = x - hw, x + hw, y - hd, y + hd
    if not clear.is_clear(x0, x1, y0, y1, z + 1.0, z + 320.0, margin=ROOF_KEEP,
                          what="roof pool at (%.0f,%.0f)" % (x, y)):
        return False
    if not roof_flat(clear, x, y, z, r=900.0):
        return False
    if not deck_supported(clear, x, y, z, hw, hd):
        return False
    # deck as an open ring round the water (never a slab over it): N/S strips full width,
    # E/W strips between them; basin walls line the opening with tops 2 cm under the deck
    for sy in (-1.0, 1.0):
        for key, sm, mk in MS["deckpoolNS"]:
            wx, wy = rel(x, y, yaw, 0.0, sy * (POOL_D / 2 + 300.0))
            b.mesh("rpool_deckNS_%d_%s" % (int(sy), key), sm, MAT[mk], wx, wy, z + DECK, yaw)
    for sx in (-1.0, 1.0):
        for key, sm, mk in MS["deckpoolEW"]:
            wx, wy = rel(x, y, yaw, sx * (POOL_W / 2 + 300.0), 0.0)
            b.mesh("rpool_deckEW_%d_%s" % (int(sx), key), sm, MAT[mk], wx, wy, z + DECK, yaw)
    for sy in (-1.0, 1.0):
        for key, sm, mk in MS["poolwallL"]:
            wx, wy = rel(x, y, yaw, 0.0, sy * POOL_D / 2)
            b.mesh("rpool_wallL_%d_%s" % (int(sy), key), sm, MAT[mk], wx, wy, z + 6.0, yaw)
    for sx in (-1.0, 1.0):
        for key, sm, mk in MS["poolwallS"]:
            wx, wy = rel(x, y, yaw, sx * POOL_W / 2, 0.0)
            b.mesh("rpool_wallS_%d_%s" % (int(sx), key), sm, MAT[mk], wx, wy, z + 6.0, yaw + 90.0)
    for sy in (-1.0, 1.0):
        for key, sm, mk in MS["copingL"]:
            wx, wy = rel(x, y, yaw, 0.0, sy * (POOL_D / 2 + 30.0))
            b.mesh("rpool_copingL_%s" % key, sm, MAT[mk], wx, wy, z + 38.0, yaw)
    for sx in (-1.0, 1.0):
        for key, sm, mk in MS["copingS"]:
            wx, wy = rel(x, y, yaw, sx * (POOL_W / 2 + 30.0), 0.0)
            b.mesh("rpool_copingS_%s" % key, sm, MAT[mk], wx, wy, z + 38.0, yaw + 90.0)
    for key, sm, mk in MS["poolwater"]:
        b.mesh("rpool_%s" % key, sm, MAT[mk], x, y, z + 2.0, yaw)
    for sy in (-1.0, 1.0):
        for key, sm, mk in MS["wetL"]:
            wx, wy = rel(x, y, yaw, 0.0, sy * (POOL_D / 2 - 20.0))
            b.mesh("rpool_wet_%s" % key, sm, MAT[mk], wx, wy, z + 3.0, yaw)
    for i, dz in enumerate((0.0, -18.0, -36.0)):
        for key, sm, mk in MS["step"]:
            wx, wy = rel(x, y, yaw, -POOL_W / 2 + 60.0 + i * 32.0, 0.0)
            b.mesh("rpool_step%d_%s" % (i, key), sm, MAT[mk], wx, wy, z + 3.0 + dz, yaw + 90.0)
    for key, sm, mk in MS["paneinf"]:
        wx, wy = rel(x, y, yaw, POOL_W / 2 + 30.0, 0.0)
        b.mesh("rpool_inf_%s" % key, sm, MAT[mk], wx, wy, z + 38.0, yaw + 90.0)
    rng = random.Random(int(round(x)) * 73856093 ^ int(round(y)) * 19349663 ^ 915)
    for i, (lx, ly) in enumerate(((-POOL_W / 2 - 350.0, -470.0), (-POOL_W / 2 - 350.0, 470.0),
                                  (POOL_W / 2 + 350.0, -470.0), (POOL_W / 2 + 350.0, 470.0))):
        wx, wy = rel(x, y, yaw, lx, ly)
        for key, sm, mk in MS["daybed"]:
            b.mesh("rpool_bed%d_%s" % (i, key), sm, MAT[mk], wx, wy, z + DECK, yaw + (90.0 if i % 2 else 0.0))
    for i, (lx, ly) in enumerate(((-POOL_W / 2 - 350.0, 260.0), (POOL_W / 2 + 350.0, 260.0))):
        wx, wy = rel(x, y, yaw, lx, ly)
        for key, sm, mk in MS["umbrella"]:
            b.mesh("rpool_um%d_%s" % (i, key), sm, MAT[mk], wx, wy, z + DECK)
    for i, (lx, ly) in enumerate(((-hw + 120.0, -hd + 120.0), (hw - 120.0, -hd + 120.0),
                                  (-hw + 120.0, hd - 120.0), (hw - 120.0, hd - 120.0))):
        put_shrub(b, x, y, z + DECK, yaw, lx, ly, rng)
    glass_run(b, x, y, z + DECK, yaw, -hw + 60.0, hw - 60.0, -hd + 60.0, "rpoolN")
    glass_run(b, x, y, z + DECK, yaw, -hw + 60.0, hw - 60.0, hd - 60.0, "rpoolS")
    glass_run(b, x, y, z + DECK, 90.0, -hd + 60.0, hd - 60.0, hw - 60.0, "rpoolW")
    put_sign(b, texts, x, y, z + DECK, yaw, 0.0, -hd + 170.0, name)
    for i, (lx, ly) in enumerate(((-hw + 300.0, -hd + 300.0), (hw - 300.0, hd - 300.0))):
        wx, wy = rel(x, y, yaw, lx, ly)
        for key, sm, mk in MS["lantern"]:
            b.mesh("rpool_lamp%d_%s" % (i, key), sm, MAT[mk], wx, wy, z + DECK)
        lights.append(("rpool_lamp%d" % (int(wx) + i), wx, wy, z + 320.0, 900.0, 1400.0))
    clear.claim(x0, x1, y0, y1, z + 1.0, z + 320.0)
    bump("roof_pools")
    log("roof pool '%s' on roof at (%.0f,%.0f,%.0f)" % (name, x, y, z))
    return True


def build_sky_garden(clear, b, texts, lights, x, y, z, name):
    yaw = 0.0
    hw, hd = GARDEN_W / 2, GARDEN_D / 2
    x0, x1, y0, y1 = x - hw, x + hw, y - hd, y + hd
    if not clear.is_clear(x0, x1, y0, y1, z + 1.0, z + 320.0, margin=ROOF_KEEP,
                          what="sky garden at (%.0f,%.0f)" % (x, y)):
        return False
    if not roof_flat(clear, x, y, z, r=800.0):
        return False
    if not deck_supported(clear, x, y, z, hw, hd):
        return False
    for key, sm, mk in MS["deckgarden"]:
        b.mesh("gard_deck_%s" % key, sm, MAT[mk], x, y, z + DECK, yaw)
    rng = random.Random(int(round(x)) * 19349663 ^ int(round(y)) * 83492791 ^ 441)
    for i, ly in enumerate((-300.0, 0.0, 300.0)):
        name_m = "SM_Amnwx_GardLawn%d" % i
        if ("gardlawn/%d" % i) not in MESH_TRIS:
            MSH_LAWN[("gardlawn/%d" % i)] = mesh_asset(name_m, MD().box(-560.0, 560.0, -90.0, 90.0, 0.0, 8.0, 0.6))
        wx, wy = rel(x, y, yaw, -500.0, ly)
        b.mesh("gard_lawn%d" % i, MSH_LAWN[("gardlawn/%d" % i)], MAT["lawn"], wx, wy, z + DECK + 0.5, yaw)
    for i in range(6):
        lx = -hw + 150.0 + (i % 3) * ((GARDEN_W - 300.0) / 2)
        ly = -hd + 150.0 if i < 3 else hd - 150.0
        put_shrub(b, x, y, z + DECK, yaw, lx, ly, rng)
    for i, (lx, ly) in enumerate(((-200.0, -160.0), (200.0, -160.0), (-200.0, 160.0), (200.0, 160.0))):
        wx, wy = rel(x, y, yaw, 480.0 + lx, ly)
        for key, sm, mk in MS["ppost"]:
            b.mesh("gard_pgpost%d_%s" % (i, key), sm, MAT[mk], wx, wy, z + DECK)
    # beams run post to post along x, seated on the post tops (the middle beam had no posts)
    for i, off in enumerate((-160.0, 160.0)):
        wx, wy = rel(x, y, yaw, 480.0, off)
        for key, sm, mk in MS["pbeam4"]:
            b.mesh("gard_pgbeam%d_%s" % (i, key), sm, MAT[mk], wx, wy, z + DECK + 280.0, yaw)
    wx, wy = rel(x, y, yaw, 480.0, 0.0)
    for key, sm, mk in MS["sofa"]:
        b.mesh("gard_sofa_%s" % key, sm, MAT[mk], wx, wy, z + DECK, yaw + 180.0)
    for i, ly in enumerate((-260.0, 260.0)):
        wx, wy = rel(x, y, yaw, 480.0, ly)
        for key, sm, mk in MS["bench"]:
            b.mesh("gard_bench%d_%s" % (i, key), sm, MAT[mk], wx, wy, z + DECK, yaw)
    for i, (lx, ly) in enumerate(((-hw + 200.0, -hd + 200.0), (hw - 200.0, -hd + 200.0),
                                  (-hw + 200.0, hd - 200.0), (hw - 200.0, hd - 200.0))):
        wx, wy = rel(x, y, yaw, lx, ly)
        for key, sm, mk in MS["lantern"]:
            b.mesh("gard_lamp%d_%s" % (i, key), sm, MAT[mk], wx, wy, z + DECK)
        lights.append(("gard_lamp%d" % (int(wx) + i), wx, wy, z + 320.0, 700.0, 1200.0))
    put_sign(b, texts, x, y, z + DECK, yaw, -hw + 400.0, hd - 200.0, name)
    glass_run(b, x, y, z + DECK, yaw, -hw + 60.0, hw - 60.0, -hd + 60.0, "gardN")
    glass_run(b, x, y, z + DECK, yaw, -hw + 60.0, hw - 60.0, hd - 60.0, "gardS")
    glass_run(b, x, y, z + DECK, 90.0, -hd + 60.0, hd - 60.0, hw - 60.0, "gardW")
    clear.claim(x0, x1, y0, y1, z + 1.0, z + 320.0)
    bump("sky_gardens")
    log("sky garden '%s' on roof at (%.0f,%.0f,%.0f)" % (name, x, y, z))
    return True


# Lagoon + slide tower on one site (local frame: lagoon water centred at (-1300, 0), tower at (+2600, 0)).
LAG_WATER_W, LAG_WATER_D = 4200.0, 2800.0
LAG_CX, TOW_CX = -1300.0, 2600.0
SITE_X0, SITE_X1, SITE_Y0, SITE_Y1 = -3700.0, 3600.0, -1700.0, 1700.0


def flume_points(top, yaw_deg, length=2600.0, drop=1150.0, sway=700.0, segs=7):
    pts = []
    r = math.radians(yaw_deg)
    dx, dy = math.cos(r), math.sin(r)
    px, py = -dy, dx
    for i in range(segs + 1):
        t = i / float(segs)
        along = t * length
        z = top[2] - t * drop
        sw = math.sin(t * math.pi) * sway
        pts.append((top[0] + dx * along + px * sw, top[1] + dy * along + py * sw, z))
    return pts


def build_lagoon_complex(clear, b, texts, lights, cx, cy, z0, yaw):
    x0, x1, y0, y1 = local_bounds(cx, cy, yaw, SITE_X0, SITE_X1, SITE_Y0, SITE_Y1)
    top_z = z0 + 1220.0
    if not clear.is_clear(x0, x1, y0, y1, z0 - 200.0, top_z + 300.0, margin=50.0,
                          what="lagoon complex at (%.0f,%.0f)" % (cx, cy)):
        return False
    # check both flume runs BEFORE placing anything, so a blocked flume rejects the site with nothing half-built
    tx0, ty0 = rel(cx, cy, yaw, TOW_CX, 0.0)
    flume_defs = [(2600.0, 700.0), (3000.0, -700.0)]
    flume_pts = []
    for (ox, oy), length, sway in [((250.0, -150.0),) + flume_defs[0], ((250.0, 150.0),) + flume_defs[1]]:
        txx, tyy = rel(tx0, ty0, yaw, ox, oy)
        pts = flume_points((txx, tyy, top_z - 60.0), yaw + 180.0, length=length, drop=1150.0, sway=sway)
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        if not clear.is_clear(min(xs) - 150.0, max(xs) + 150.0, min(ys) - 150.0, max(ys) + 150.0,
                              pts[-1][2] - 100.0, pts[0][2] + 150.0, margin=50.0,
                              what="flume run at (%.0f,%.0f)" % (cx, cy)):
            return False
        flume_pts.append(pts)
    # sand deck ring with an OPEN centre (fix 264: never a solid slab over the water)
    for sy in (-1.0, 1.0):
        for key, sm, mk in MS["sandNS"]:
            wx, wy = rel(cx, cy, yaw, LAG_CX, sy * (LAG_WATER_D / 2 + 150.0))
            b.mesh("lagoon_sandNS_%d_%s" % (int(sy), key), sm, MAT[mk], wx, wy, z0 + 30.0, yaw)
    for sx in (-1.0, 1.0):
        for key, sm, mk in MS["sandEW"]:
            wx, wy = rel(cx, cy, yaw, LAG_CX + sx * (LAG_WATER_W / 2 + 150.0), 0.0)
            b.mesh("lagoon_sandEW_%d_%s" % (int(sx), key), sm, MAT[mk], wx, wy, z0 + 30.0, yaw)
    for key, sm, mk in MS["sandLink"]:
        wx, wy = rel(cx, cy, yaw, 1350.0, 0.0)
        b.mesh("lagoon_link_%s" % key, sm, MAT[mk], wx, wy, z0 + 30.0, yaw)
    # skirt walls round the site so the deck never floats over a dip (tops 6 cm under the
    # sand deck so no faces sit coplanar with it)
    for sy in (-1.0, 1.0):
        for key, sm, mk in MS["skirtL"]:
            wx, wy = rel(cx, cy, yaw, (SITE_X0 + SITE_X1) / 2, sy * SITE_Y1)
            b.mesh("lagoon_skirtL_%d_%s" % (int(sy), key), sm, MAT[mk], wx, wy, z0 + 24.0, yaw)
    for sx in (-1.0, 1.0):
        for key, sm, mk in MS["skirtS"]:
            wx, wy = rel(cx, cy, yaw, SITE_X0 if sx < 0 else SITE_X1, 0.0)
            b.mesh("lagoon_skirtS_%d_%s" % (int(sx), key), sm, MAT[mk], wx, wy, z0 + 24.0, yaw)
    # water 60 cm below the deck + wet dark band at the rim (long sides only, butted: no overlap flicker)
    wx, wy = rel(cx, cy, yaw, LAG_CX, 0.0)
    for key, sm, mk in MS["lagoonwater"]:
        b.mesh("lagoon_%s" % key, sm, MAT[mk], wx, wy, z0 - 30.0, yaw)
    for sy in (-1.0, 1.0):
        for key, sm, mk in MS["lagoonwet"]:
            wx, wy = rel(cx, cy, yaw, LAG_CX, sy * LAG_WATER_D / 2)
            b.mesh("lagoon_wet_%d_%s" % (int(sy), key), sm, MAT[mk], wx, wy, z0 - 29.0, yaw)
    # entry steps at the west end, the last tread landing under the water
    for i, dz in enumerate((0.0, -18.0, -36.0, -54.0)):
        for key, sm, mk in MS["lagoonstep"]:
            wx, wy = rel(cx, cy, yaw, LAG_CX - LAG_WATER_W / 2 + 200.0 + i * 34.0, 0.0)
            b.mesh("lagoon_step%d_%s" % (i, key), sm, MAT[mk], wx, wy, z0 + 10.0 + dz, yaw + 90.0)
    wx, wy = rel(cx, cy, yaw, LAG_CX, -1000.0)
    for key, sm, mk in MS["swimbar"]:
        b.mesh("lagoon_bar_%s" % key, sm, MAT[mk], wx, wy, z0 + 10.0, yaw)
    for i in range(5):
        sx, sy = rel(cx, cy, yaw, LAG_CX - 240.0 + i * 120.0, -700.0)
        for key, sm, mk in MS["stool"]:
            b.mesh("lagoon_stool%d_%s" % (i, key), sm, MAT[mk], sx, sy, z0 - 20.0, yaw)
    # cabanas + daybeds on the north sand strip, beach daybeds + umbrellas on the south strip,
    # lifeguard on the west strip, fire pits + lanterns at the deck corners
    for i in range(2):
        lx = LAG_CX - 1050.0 + i * 2100.0
        ly = LAG_WATER_D / 2 + 150.0
        wx, wy = rel(cx, cy, yaw, lx, ly)
        for k, (ox, oy) in enumerate(((-170.0, -130.0), (170.0, -130.0), (-170.0, 130.0), (170.0, 130.0))):
            px, py = rel(wx, wy, yaw, ox, oy)
            for key, sm, mk in MS["cpost"]:
                b.mesh("lagoon_cab%d_post%d_%s" % (i, k, key), sm, MAT[mk], px, py, z0 + 30.0)
        for key, sm, mk in MS["croof"]:
            b.mesh("lagoon_cab%d_%s" % (i, key), sm, MAT[mk], wx, wy, z0 + 30.0, yaw)
        for k, ox in enumerate((-80.0, 80.0)):
            px, py = rel(wx, wy, yaw, ox, 0.0)
            for key, sm, mk in MS["daybed"]:
                b.mesh("lagoon_cabbed%d_%d_%s" % (i, k, key), sm, MAT[mk], px, py, z0 + 30.0, yaw)
    for i in range(4):
        lx = -2800.0 + i * 933.0
        wx, wy = rel(cx, cy, yaw, lx, -LAG_WATER_D / 2 - 150.0)
        for key, sm, mk in MS["daybed"]:
            b.mesh("lagoon_bed%d_%s" % (i, key), sm, MAT[mk], wx, wy, z0 + 30.0, yaw + 90.0)
        ux, uy = rel(cx, cy, yaw, lx + 300.0, -LAG_WATER_D / 2 - 150.0)
        for key, sm, mk in MS["umbrella"]:
            b.mesh("lagoon_um%d_%s" % (i, key), sm, MAT[mk], ux, uy, z0 + 30.0)
    ex, ey = rel(cx, cy, yaw, LAG_CX - LAG_WATER_W / 2 - 150.0, 0.0)
    for key, sm, mk in MS["lifeguard"]:
        b.mesh("lagoon_guard_%s" % key, sm, MAT[mk], ex, ey, z0 + 30.0, yaw - 90.0)
    for i, (lx, ly) in enumerate(((-3550.0, -1550.0), (950.0, -1550.0), (-3550.0, 1550.0), (950.0, 1550.0))):
        wx, wy = rel(cx, cy, yaw, lx, ly)
        if i < 2:
            for key, sm, mk in MS["fire"]:
                b.mesh("lagoon_fire%d_%s" % (i, key), sm, MAT[mk], wx, wy, z0 + 30.0)
            lights.append(("lagoon_fire%d" % i, wx, wy, z0 + 140.0, 800.0, 1200.0))
        else:
            for key, sm, mk in MS["lantern"]:
                b.mesh("lagoon_lamp%d_%s" % (i, key), sm, MAT[mk], wx, wy, z0 + 30.0)
            lights.append(("lagoon_lamp%d" % i, wx, wy, z0 + 330.0, 800.0, 1300.0))
    put_sign(b, texts, cx, cy, z0 + 30.0, yaw, LAG_CX, LAG_WATER_D / 2 + 150.0, LAGOON_NAME, wide=True)
    # --- slide tower on the east pad: skirted pad, 4 legs, top platform, solid switchback stairs
    tx, ty = rel(cx, cy, yaw, TOW_CX, 0.0)
    for key, sm, mk in MS["pad"]:
        b.mesh("slide_%s" % key, sm, MAT[mk], tx, ty, z0 + 20.0, yaw)
    for i, (ox, oy) in enumerate(((-200.0, -200.0), (200.0, -200.0), (-200.0, 200.0), (200.0, 200.0))):
        wx, wy = rel(tx, ty, yaw, ox, oy)
        for key, sm, mk in MS["leg"]:
            b.mesh("slide_leg%d_%s" % (i, key), sm, MAT[mk], wx, wy, z0 + 20.0, yaw)
    for key, sm, mk in MS["platform"]:
        b.mesh("slide_%s" % key, sm, MAT[mk], tx, ty, top_z, yaw)
    stair_x = TOW_CX - 700.0
    for i in range(10):
        wx, wy = rel(cx, cy, yaw, stair_x, -750.0 + i * 100.0)
        b.mesh("slide_stairA%d" % i, MSH_STAIR[i], MAT["steel"], wx, wy, z0 + 20.0, yaw)
    wx, wy = rel(cx, cy, yaw, stair_x, 350.0)
    for key, sm, mk in MS["landing"]:
        b.mesh("slide_%s" % key, sm, MAT[mk], wx, wy, z0 + 620.0, yaw)
    for i, (ox, oy) in enumerate(((-150.0, 150.0), (150.0, 150.0))):
        lx, ly = rel(cx, cy, yaw, stair_x + ox, 350.0 + oy)
        b.mesh("slide_land_leg%d" % i, MS["leg"][0][1], MAT["steel"], lx, ly, z0 + 20.0, yaw, 0.5)
    for i in range(8):
        wx, wy = rel(cx, cy, yaw, stair_x, 350.0 - i * 100.0)
        b.mesh("slide_stairB%d" % i, MSH_STAIR[i], MAT["steel"], wx, wy, z0 + 676.0, yaw)
    # run B used to stop 250 cm short of the top platform and 64 cm under it: a steel gangway
    # on legs bridges the last tread to the platform, with one gate tread up through the rail line
    gx, gy = rel(cx, cy, yaw, stair_x + 350.0, -300.0)
    for key, sm, mk in MS["landing"]:
        b.mesh("slide_gangway_%s" % key, sm, MAT[mk], gx, gy, z0 + 1156.0, yaw)
    for i, (ox, oy) in enumerate(((-150.0, -200.0), (150.0, -200.0), (-150.0, 200.0), (150.0, 200.0))):
        lx, ly = rel(gx, gy, yaw, ox, oy)
        b.mesh("slide_gangway_leg%d" % i, MS["leg"][0][1], MAT["steel"], lx, ly, z0 + 20.0, yaw,
               (1156.0 - 20.0) / 1200.0)
    wx, wy = rel(cx, cy, yaw, TOW_CX - 450.0, -300.0)
    b.mesh("slide_gate_step", MSH_STAIR[1], MAT["steel"], wx, wy, z0 + 1100.0, yaw)
    put_sign(b, texts, cx, cy, z0 + 20.0, yaw, TOW_CX - 900.0, 0.0, "SLIDE TOWER")
    # --- two flumes off the top platform, running west into the lagoon shallows
    for k, pts in enumerate(flume_pts):
        slide_mk = "slide_aqua" if k == 0 else "slide_coral"
        for i in range(len(pts) - 1):
            for k2, (md, mk) in enumerate(m_flume_between(pts[i], pts[i + 1], slide_mk)):
                name_m = "SM_Amnwx_Fl%dSg%d%s" % (k, i, "W" if k2 else "")
                if ("fl%d/sg%d/%d" % (k, i, k2)) not in MESH_TRIS:
                    MSH_TMP_FL[("fl%d/sg%d/%d" % (k, i, k2))] = mesh_asset(name_m, md)
                b.mesh("slide_fl%d_%d_%d" % (k, i, k2), MSH_TMP_FL[("fl%d/sg%d/%d" % (k, i, k2))],
                       MAT[mk], 0.0, 0.0, 0.0)
        ex, ey, ez = pts[-1]
        for key, sm, mk in MS["splash"]:
            b.mesh("slide_splash%d_%s" % (k, key), sm, MAT[mk], ex, ey, ez - 40.0)
        # support bent under each flume's middle where the ground allows
        mx, my, mz = pts[len(pts) // 2]
        gz = clear.ground(mx, my)
        if gz is not None and 400.0 <= mz - gz <= 1000.0:
            s = (mz - gz) / 700.0
            b.mesh("slide_bent%d" % k, MS["bent"][0][1], MAT["steel"], mx, my, gz, yaw, s)
        data = {"name": "amnwx_slide_%d" % k, "width": 120.0,
                "top": [pts[0][0], pts[0][1], pts[0][2]],
                "exit": [pts[-1][0], pts[-1][1], pts[-1][2]],
                "points": [[p[0], p[1], p[2]] for p in pts]}
        try:
            rdir = os.path.abspath(os.path.join(HERE, "..", "Content", "Rides"))
            os.makedirs(rdir, exist_ok=True)
            with open(os.path.join(rdir, "amnwx_%d.json" % k), "w", encoding="utf-8") as f:
                json.dump(data, f)
        except Exception as e:  # noqa: BLE001
            log("ride json amnwx_%d not written (%s)" % (k, e))
            clear.rollback()
            return False
        ride_marker("ride_%d" % k, pts[0][0], pts[0][1], pts[0][2] + 120.0)
        log("slide '%s' top (%.0f,%.0f,%.0f) exit (%.0f,%.0f,%.0f)" %
            (SLIDE_NAMES[k], pts[0][0], pts[0][1], pts[0][2], ex, ey, ez))
    clear.claim(x0, x1, y0, y1, z0 - 200.0, top_z + 300.0)
    bump("lagoon_complex")
    log("lagoon complex '%s' at (%.0f,%.0f,%.0f)" % (LAGOON_NAME, cx, cy, z0))
    return True


MSH_TMP_FL = {}


def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    for path in (GLASS_PATH, WATER_PATH, SAND_PATH):
        if unreal.load_asset(path) is None:
            raise RuntimeError("existing material missing: %s" % path)
    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log("removed %d old %s actors" % (len(gone), P))

    clear = CC.Clearance(own_prefix=P, log=log)
    MAT.update(build_materials())
    SHRUB_OK[0] = eal.does_asset_exist(SHRUB_PATH)
    log("shrub %s: %s" % (SHRUB_PATH, "found" if SHRUB_OK[0] else "missing, blob fallback"))
    MS.update(build_meshes())

    b = Batch()
    texts = []
    lights = []

    # --- rooftops: pools and sky gardens on the apartment roofs
    roofs = find_roofs(clear)
    pool_names = list(POOL_NAMES)
    garden_names = list(GARDEN_NAMES)
    used = []
    n_pool = 0
    for (z, x, y, _bname) in roofs:
        if n_pool >= MAX_ROOF_POOLS or not pool_names:
            break
        if any(math.hypot(x - px, y - py) < ROOF_APART for px, py in used):
            continue
        if build_roof_pool(clear, b, texts, lights, x, y, z, pool_names.pop(0)):
            used.append((x, y))
            n_pool += 1
    n_gard = 0
    for (z, x, y, _bname) in roofs:
        if n_gard >= MAX_GARDENS or not garden_names:
            break
        if any(math.hypot(x - px, y - py) < ROOF_APART for px, py in used):
            continue
        if build_sky_garden(clear, b, texts, lights, x, y, z, garden_names.pop(0)):
            used.append((x, y))
            n_gard += 1
    if n_pool == 0 and n_gard == 0:
        log("no flat free apartment roof found; rooftop pools/gardens skipped")

    # --- ground: one resident lagoon + slide tower complex on a flat clear lot
    rng = random.Random(91291)
    order = sorted(DP.theme_blocks("northwest"), key=lambda _nm: rng.random())
    lagoon_done = False
    for bname in order:
        try:
            bx0, bx1, by0, by1 = OP.block(bname)
        except Exception:  # noqa: BLE001
            continue
        cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
        yaw = 0.0 if (bx1 - bx0) >= (by1 - by0) else 90.0
        gs = ground_grid(clear, cx, cy, SITE_X1 - SITE_X0, SITE_Y1 - SITE_Y0, yaw=yaw)
        if gs is None:
            log("skip lagoon complex on %s: no ground" % bname)
            continue
        if max(gs) - min(gs) > 150.0:
            log("skip lagoon complex on %s: ground varies %.0f over the site" % (bname, max(gs) - min(gs)))
            continue
        x0, x1, y0, y1 = local_bounds(cx, cy, yaw, SITE_X0, SITE_X1, SITE_Y0, SITE_Y1)
        if x0 < bx0 + 300.0 or x1 > bx1 - 300.0 or y0 < by0 + 300.0 or y1 > by1 - 300.0:
            log("skip lagoon complex on %s: site crosses the block line" % bname)
            continue
        if build_lagoon_complex(clear, b, texts, lights, cx, cy, max(gs) + 40.0, yaw):
            lagoon_done = True
            break
    if not lagoon_done:
        log("no clear flat ground lot for the resident lagoon; lagoon and slide tower skipped")

    b.flush()
    for idx, (words, _w, x, y, z, yaw, size) in enumerate(texts):
        slug = re.sub(r"[^a-z0-9]+", "_", words.lower()).strip("_")[:24]
        text_now("t%d_%s_%d" % (idx, slug, int(x)), words, x, y, z, yaw, size)
    for label, x, y, z, intensity, radius in lights:
        light_now("l_%s" % re.sub(r"[^a-z0-9]+", "_", label.lower())[:24], x, y, z, intensity, radius)
    log("placed: " + (", ".join("%s %d" % (k, v) for k, v in sorted(COUNT.items())) or "nothing"))
    log("skipped %d spots that were not clear" % clear.skipped)


try:
    run()
except Exception as e:  # noqa: BLE001
    log("FAILED: %s\n%s" % (e, traceback.format_exc()[-1800:]))
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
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
