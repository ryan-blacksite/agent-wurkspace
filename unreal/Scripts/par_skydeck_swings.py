"""Job 828, par_skydeck_swings: skydeck swings on the supertall (label prefix pssdx_,
folder City/Paradise/SkydeckSwings, existing project materials only, no new assets).

SWARM.md job table, row 828, word for word:
"| 828 | `par_skydeck_swings` | Skydeck swings on the supertall: a viewing deck with big outdoor swings
over the edge behind glass, and a bar | `pssdx_` | `City/Paradise/SkydeckSwings` |  | open |"

SWARM.md "### Passes on 752-789 and paradise layer 8 (797-837, Dec 13)", word for word (the part that
governs this job): "818-837 are add-only hangouts for every family, with the same rules as 739-758: own
prefix and folder, `city_clear.Clearance` before every piece, stand on `clear.ground(x, y)`, skip and log
where that finds nothing, invented names, no people, no real brands, no browns on furniture, never Ryan's
tower, clear of every earlier job's pieces. The rideable ones (819 wave rider park, 821 sky trams, 826
resort river rapids, 834 dune buggy park) must be usable by the user. Anything in the bay stays clear of
every boat lane. Every RULES.md pass holds. No final pass."

Ryan's utopia rule (top of SWARM.md): "Dubai + Vegas + Miami + bougie Chicago + Rodeo Drive + Hawaii
paradise ... all loaded with places to hang out and enjoy the ambiance of that place while talking to
others."

What it builds (add-only; destroys only its own pssdx_ actors; hides nothing; removes nothing):
- A high skydeck ring on the landmark supertall (job 16's towx_ tower on district_plan.OBS_TOWER_BLOCK,
  crowned by job 62's obsx_ crown): one deck segment per face (bay/east first, then the other three),
  seated mid-shaft at 360 m above the street, far below the setback gardens (420 m) and the crown (505 m+),
  hugging the real facade found at run time with horizontal traces. Nothing of the tower is moved, hidden
  or re-materialled; the deck meets the wall the way par_observation_decks.py meets its walls.
- Each segment: a stone deck slab with a dark fascia and a warm glow line, steel support struts back to
  the facade, a full-height glass balustrade on steel posts all round the outer and side edges, two big
  outdoor swings whose beams cantilever past the edge so the seats hang out over the 360 m drop beyond the
  glass (posed swung out, with safety lap bars), two chaise loungers facing the view, stone planters with
  pack shrubs, uplight pucks, and warm point lights (no shadows).
- A bar, VERTIGO, on the bay-facing segment (or the first segment built when the bay face is blocked): a
  quartz-topped counter with a lit front and footrail, stools, a back bar with lit bottle shelves, a
  canopy with a glowing edge, pendants, and lit invented-name signs.

Where (found at run time, nothing guessed): the supertall stands at the centre of OBS_TOWER_BLOCK (C-N1).
The street height comes from clear.ground() at that centre; the deck floor is street + 360 m. Each face's
wall comes from horizontal traces at deck - 600, deck and deck + 900; the deck starts 60 cm inside the
furthest wall hit and runs 1700 cm out. A face is skipped (logged) when a trace misses, hits something
that isn't the landmark tower, or when its box holds any earlier job's piece. Tower (towx_) overlaps are
allowed by design (the deck bolts to the tower); everything else blocks.

Run in the live editor (PC session only, with job 16's towers in the level):
    py "Scripts/par_skydeck_swings.py"
Log: par_skydeck_swings.txt next to this script.
"""
import math
import os
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402
import city_plan as CP  # noqa: E402
import district_plan as DP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

P = "pssdx_"
FOLDER = "City/Paradise/SkydeckSwings"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"
SHRUB = "/Game/Exterior/Props/SM_ext_shrub"
TEXT_MAT = "/Game/City/Storefronts/M_SF_Text"
TOWER = "towx_"                      # job 16's landmark: the only overlap the deck allows by design

MATS = {
    "deck": "/Game/City/Paradise/SkyPools/M_Pskx_DeckStone",
    "dark": "/Game/City/Paradise/SkyPools/M_Pskx_DarkMetal",
    "steel": "/Game/City/Paradise/SkyPools/M_Pskx_Steel",
    "glass": "/Game/City/Paradise/SkyPools/M_Pskx_Glass",
    "glow": "/Game/City/Paradise/SkyPools/M_Pskx_GlowWarm",
    "fabric": "/Game/City/Paradise/SkyPools/M_Pskx_Fabric",
    "stone": "/Game/City/Paradise/SkyPools/M_Pskx_WhiteStone",
    "soil": "/Game/City/Paradise/SkyPools/M_Pskx_Soil",
    "leaf": "/Game/City/Storefronts/M_SF_Foliage",
    "bottle_green": "/Game/City/Paradise/SkyPools/M_Pskx_BottleGreen",
    "bottle_clear": "/Game/City/Paradise/SkyPools/M_Pskx_BottleClear",
    "bottle_blue": "/Game/City/Paradise/SkyPools/M_Pskx_BottleBlue",
}

DECK_DH = 36000.0      # deck floor above the street: mid tier-3 shaft (300-420 m), clear of gardens/crown
FACE_HALF = 1600.0     # deck half width across the face
DEPTH = 1700.0         # deck depth out from the wall
EMBED = 60.0           # deck starts this far inside the traced wall (meets it, no gap)
PROBE_OUT = 4200.0     # horizontal probe start: inside C-N1, outside the shaft, above every neighbour roof
EDGE_OUT = 700.0       # face box runs this far past the deck edge (swing overhang)
BOX_Z_BELOW = 950.0    # face box below the deck (struts)
BOX_Z_ABOVE = 1200.0   # face box above the deck (swing frames)
BEAM_H = 740.0         # swing beam height over the deck
SWING_SY = 800.0       # the two swings sit at across-positions +-SWING_SY
DECK_NAME = "VERTIGO"  # invented
DECK_SUB = "SKYDECK SWINGS"

L = []
placed = {}
TEXT_Q = []
LIGHTS = [0]
MAX_LIGHTS = 8


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    placed[key] = placed.get(key, 0) + n


def xform(x, y, z, yaw=0.0, pitch=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def pol(r, a):
    t = math.radians(a)
    return r * math.cos(t), r * math.sin(t)


# ------------------------------------------------------------------ instancing
_sds = [None]


def ism_actor(label, sm, mat, transforms):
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
    if mat is not None:
        comp.set_material(0, mat)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (part, mesh, material); one ISM actor per queue at the end."""

    def __init__(self):
        self.q = {}
        self.warned = 0

    def _add(self, key, mesh, mat, t):
        mname = mat.get_name() if mat is not None else "-"
        self.q.setdefault((key, mesh, mname), (mat, []))[1].append(t)

    def box(self, key, mat, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0):
        if sx < 0.3 or sy < 0.3 or sz < 0.3:
            if self.warned < 20:
                log(f"WARNING: degenerate box {key} at ({x:.0f},{y:.0f},{z:.0f}) {sx:.1f}x{sy:.1f}x{sz:.1f}, skipped")
            self.warned += 1
            return
        self._add(key, CUBE, mat, xform(x, y, z, yaw, pitch, sx / 100.0, sy / 100.0, sz / 100.0))

    def cyl(self, key, mat, x, y, z0, z1, r):
        h = abs(z1 - z0)
        if h < 0.3 or r < 0.3:
            return
        self._add(key, CYL, mat, xform(x, y, (z0 + z1) / 2.0, 0.0, 0.0, r / 50.0, r / 50.0, h / 100.0))

    def ell(self, key, mat, x, y, z, rx, ry, rz, yaw=0.0):
        if rx < 0.3 or ry < 0.3 or rz < 0.3:
            return
        self._add(key, SPHERE, mat, xform(x, y, z, yaw, 0.0, rx / 50.0, ry / 50.0, rz / 50.0))

    def mesh(self, key, mesh, mat, x, y, z, yaw=0.0, s=1.0):
        if s <= 0.0:
            return
        self._add(key, mesh, mat, xform(x, y, z, yaw, 0.0, s, s, s))

    def seg(self, key, mat, x0, y0, z0, x1, y1, z1, w, t=None):
        """A box from (x0,y0,z0) to (x1,y1,z1), width w (thick t, default w). Positive pitch raises +x."""
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        h = math.hypot(dx, dy)
        ln = math.hypot(h, dz)
        if ln < 0.3:
            return
        yaw = math.degrees(math.atan2(dy, dx))
        pitch = math.degrees(math.asin(max(-1.0, min(1.0, dz / ln))))
        self.box(key, mat, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0,
                 ln, w, t if t is not None else w, yaw=yaw, pitch=pitch)

    def flush(self):
        n = 0
        names = {}
        for (key, mesh, mname), (mat, ts) in self.q.items():
            names[key] = names.get(key, 0) + 1
            label = key if names[key] == 1 else f"{key}_{mname}"
            ism_actor(label, mesh, mat, ts)
            n += len(ts)
        log(f"instanced {n} pieces in {len(self.q)} actors")
        count("instances", n)
        count("ism_actors", len(self.q))
        self.q = {}


class Frame:
    """Local frame: +x out from the tower wall, +y along the face, z up from the deck floor."""

    def __init__(self, b, ox, oy, oz, yaw=0.0):
        self.b, self.ox, self.oy, self.oz, self.yaw = b, ox, oy, oz, yaw
        r = math.radians(yaw)
        self.c, self.s = math.cos(r), math.sin(r)

    def w(self, lx, ly):
        return self.ox + self.c * lx - self.s * ly, self.oy + self.s * lx + self.c * ly

    def sub(self, lx, ly, yaw=0.0, dz=0.0):
        x, y = self.w(lx, ly)
        return Frame(self.b, x, y, self.oz + dz, self.yaw + yaw)

    def box(self, key, mat, lx, ly, lz, sx, sy, sz, yaw=0.0, pitch=0.0):
        x, y = self.w(lx, ly)
        self.b.box(key, mat, x, y, self.oz + lz, sx, sy, sz, self.yaw + yaw, pitch)

    def slab(self, key, mat, lx0, lx1, ly0, ly1, z0, z1):
        self.box(key, mat, (lx0 + lx1) / 2.0, (ly0 + ly1) / 2.0, (z0 + z1) / 2.0,
                 abs(lx1 - lx0), abs(ly1 - ly0), abs(z1 - z0))

    def cyl(self, key, mat, lx, ly, z0, z1, r):
        x, y = self.w(lx, ly)
        self.b.cyl(key, mat, x, y, self.oz + z0, self.oz + z1, r)

    def ell(self, key, mat, lx, ly, lz, rx, ry, rz, yaw=0.0):
        x, y = self.w(lx, ly)
        self.b.ell(key, mat, x, y, self.oz + lz, rx, ry, rz, self.yaw + yaw)

    def seg(self, key, mat, lx0, ly0, lz0, lx1, ly1, lz1, w, t=None):
        x0, y0 = self.w(lx0, ly0)
        x1, y1 = self.w(lx1, ly1)
        self.b.seg(key, mat, x0, y0, self.oz + lz0, x1, y1, self.oz + lz1, w, t)

    def mesh(self, key, mesh, mat, lx, ly, lz, yaw=0.0, s=1.0):
        x, y = self.w(lx, ly)
        self.b.mesh(key, mesh, mat, x, y, self.oz + lz, self.yaw + yaw, s)

    def text(self, label, string, lx, ly, lz, yaw, size):
        x, y = self.w(lx, ly)
        TEXT_Q.append((label, string, x, y, self.oz + lz, self.yaw + yaw, size))


def spawn_texts(M):
    n = 0
    for label, string, x, y, z, yaw, size in TEXT_Q:
        try:
            a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                          unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
            c = a.text_render
            try:
                c.set_editor_property("text", string)
            except Exception:  # noqa: BLE001
                c.set_text(string)
            c.set_editor_property("world_size", float(size))
            c.set_editor_property("text_render_color", unreal.Color(r=255, g=226, b=180, a=255))
            try:
                c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
                c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
            except Exception as e:  # noqa: BLE001
                log(f"  text alignment not set for {label}: {e}")
            if M.get("textmat") is not None:
                try:
                    c.set_editor_property("text_material", M["textmat"])
                except Exception as e:  # noqa: BLE001
                    log(f"  text material not set for {label}: {e}")
            try:
                c.set_editor_property("cast_shadow", False)
            except Exception:  # noqa: BLE001
                pass
            a.set_actor_label(P + label)
            a.set_folder_path(FOLDER + "/Text")
            n += 1
        except Exception as e:  # noqa: BLE001
            log(f"text {label} not made: {e}")
    log(f"text: {n} lit signs")
    count("sign_text", n)


def point_light(label, x, y, z, cd, radius):
    if LIGHTS[0] >= MAX_LIGHTS:
        log(f"  light budget used up: {label} skipped")
        return
    try:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        c = a.point_light_component
        c.set_editor_property("intensity", float(cd))
        c.set_editor_property("attenuation_radius", float(radius))
        c.set_editor_property("light_color", unreal.Color(r=255, g=214, b=170, a=255))
        c.set_editor_property("cast_shadows", False)
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Lights")
        LIGHTS[0] += 1
        count("light")
    except Exception as e:  # noqa: BLE001
        log(f"light {label} not made: {e}")


# ------------------------------------------------------------------ traces
def trace_side(world, ignore, cx, cy, dx, dy, hz):
    """Horizontal trace from outside the shaft to the centre at height hz: (reach, label) or None."""
    r = unreal.SystemLibrary.line_trace_single(
        world, unreal.Vector(cx + dx * PROBE_OUT, cy + dy * PROBE_OUT, hz), unreal.Vector(cx, cy, hz),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, list(ignore), unreal.DrawDebugTrace.NONE, True)
    h = CC.hit_of(r)
    if h is None:
        return None
    t = h.to_tuple()
    if not t[0]:
        return None
    z = t[5]
    a = t[9] if len(t) > 9 else None
    if a is None:
        return None
    reach = abs((z.x - cx) * dx + (z.y - cy) * dy)
    return reach, a.get_actor_label()


def obstacles(clear, box, margin=50.0):
    """Every live obstacle label overlapping box (plan grown by margin)."""
    try:
        return [(clear.boxes[i][1], clear._is_veg(i)) for i in clear._hits(box, margin)]
    except AttributeError:      # an older city_clear: fall back to its one-line answer
        why = clear.blocked_by(*box, margin=margin)
        return [] if why is None else [(why, False)]


def protected_hit(box):
    for name, r in CC.PROTECTED.items():
        if box[0] < r[1] and r[0] < box[1] and box[2] < r[3] and r[2] < box[3]:
            return name
    return None


# ------------------------------------------------------------------ furniture
def lounger(f, M, shrub_ok, lx, ly):
    """A chaise facing the view (+x): low base, pitched backrest, cushion, side table, candle."""
    g = f.sub(lx, ly, 0.0)
    g.slab("lounger_base", M["dark"], -10.0, 120.0, -35.0, 35.0, 0.0, 28.0)
    g.box("lounger_back", M["dark"], -6.0, 0.0, 62.0, 12.0, 70.0, 86.0, pitch=-24.0)
    g.box("lounger_cushion", M["fabric"], 0.0, 0.0, 34.0, 118.0, 64.0, 10.0)
    g.box("lounger_pillow", M["fabric"], 8.0, 0.0, 66.0, 30.0, 50.0, 16.0, pitch=-24.0)
    g.cyl("lounger_table_base", M["dark"], 60.0, 78.0, 0.0, 2.0, 22.0)
    g.cyl("lounger_table_post", M["steel"], 60.0, 78.0, 2.0, 48.0, 3.0)
    g.cyl("lounger_table_top", M["stone"], 60.0, 78.0, 48.0, 52.0, 30.0)
    g.cyl("lounger_candle", M["glow"], 60.0, 78.0, 52.0, 58.0, 3.0)
    count("lounger")


def planter(f, M, shrub_ok, lx, ly, seed):
    """A stone planter with soil and pack shrubs (leaf ellipsoids when the pack mesh is missing)."""
    g = f.sub(lx, ly, 0.0)
    g.slab("planter_wall", M["stone"], -80.0, 80.0, -35.0, -29.0, 0.0, 55.0)
    g.slab("planter_wall", M["stone"], -80.0, 80.0, 29.0, 35.0, 0.0, 55.0)
    g.slab("planter_wall", M["stone"], -80.0, -74.0, -29.0, 29.0, 0.0, 55.0)
    g.slab("planter_wall", M["stone"], 74.0, 80.0, -29.0, 29.0, 0.0, 55.0)
    g.slab("planter_soil", M["soil"], -74.0, 74.0, -29.0, 29.0, 48.0, 54.0)
    for k, dx in enumerate((-40.0, 40.0)):
        if shrub_ok:
            g.mesh("planter_shrub", M["shrubmesh"], None, dx, 0.0, 54.0,
                   yaw=float((seed * 37 + k * 83) % 360), s=0.45)
            count("shrub")
        else:
            g.ell("planter_shrub", M["leaf"], dx, 0.0, 78.0, 30.0, 18.0, 24.0)
    count("planter")


def swing(f, M, edge, sy):
    """One big outdoor swing: inclined legs, a beam cantilevered past the deck edge, chains to a seat
    posed swung out over the drop beyond the glass."""
    tip_x = edge + 250.0
    for s in (-1.0, 1.0):
        f.seg("swing_leg", M["dark"], edge - 850.0, sy + s * 170.0, 0.0,
              tip_x, sy + s * 170.0, BEAM_H, 22.0)
        f.slab("swing_foot", M["dark"], edge - 890.0, edge - 810.0, sy + s * 170.0 - 20.0,
               sy + s * 170.0 + 20.0, 0.0, 8.0)
    f.box("swing_beam", M["steel"], tip_x, sy, BEAM_H, 30.0, 400.0, 26.0)
    f.box("swing_beam_cap", M["dark"], tip_x, sy - 200.0, BEAM_H, 34.0, 8.0, 30.0)
    f.box("swing_beam_cap", M["dark"], tip_x, sy + 200.0, BEAM_H, 34.0, 8.0, 30.0)
    f.box("swing_beam_glow", M["glow"], tip_x + 15.0, sy, BEAM_H - 4.0, 3.0, 360.0, 6.0)
    seat_x = edge + 400.0
    for s in (-1.0, 1.0):
        f.seg("swing_chain", M["steel"], tip_x, sy + s * 60.0, BEAM_H - 13.0,
              seat_x, sy + s * 60.0, 225.0, 5.0)
    f.box("swing_seat", M["dark"], seat_x, sy, 205.0, 55.0, 150.0, 10.0)
    f.box("swing_cushion", M["fabric"], seat_x, sy, 213.0, 48.0, 140.0, 8.0)
    f.box("swing_back", M["dark"], seat_x - 26.0, sy, 250.0, 10.0, 150.0, 70.0, pitch=-18.0)
    f.box("swing_bar", M["steel"], seat_x + 10.0, sy, 300.0, 6.0, 150.0, 6.0)
    for s in (-1.0, 1.0):
        f.box("swing_bar_post", M["steel"], seat_x + 10.0, sy + s * 72.0, 262.0, 6.0, 6.0, 80.0)
    count("swing")


def build_bar(f, M, inner, seed):
    """VERTIGO: counter with lit front, stools, back bar with lit bottle shelves, canopy, signs."""
    cx0, cx1 = inner + 480.0, inner + 560.0
    f.slab("bar_body", M["dark"], cx0, cx1, -220.0, 220.0, 0.0, 104.0)
    f.slab("bar_front_glow", M["glow"], cx1 - 0.5, cx1 + 2.0, -210.0, 210.0, 30.0, 90.0)
    f.slab("bar_top", M["stone"], cx0 - 6.0, cx1 + 10.0, -230.0, 230.0, 104.0, 110.0)
    f.box("bar_footrail", M["steel"], cx1 + 45.0, 0.0, 24.0, 4.0, 420.0, 4.0)
    for i in range(4):
        sy = -165.0 + i * 110.0
        f.cyl("bar_stool_base", M["steel"], cx1 + 110.0, sy, 0.0, 2.0, 20.0)
        f.cyl("bar_stool_post", M["steel"], cx1 + 110.0, sy, 2.0, 68.0, 3.0)
        f.cyl("bar_stool_seat", M["dark"], cx1 + 110.0, sy, 68.0, 76.0, 20.0)
    count("bar_stool", 4)
    bx = inner + 150.0
    f.slab("backbar_cabinet", M["dark"], bx - 25.0, bx + 25.0, -200.0, 200.0, 0.0, 90.0)
    f.slab("backbar_top", M["stone"], bx - 28.0, bx + 28.0, -204.0, 204.0, 90.0, 96.0)
    f.slab("backbar_back", M["dark"], bx - 32.0, bx - 28.0, -200.0, 200.0, 96.0, 290.0)
    for zs in (150.0, 215.0):
        f.slab("backbar_shelf", M["glow"], bx - 28.0, bx + 2.0, -196.0, 196.0, zs, zs + 3.0)
        for k in range(12):
            sy = -181.5 + k * 33.0
            key = ("bottle_green", "bottle_clear", "bottle_blue")[(seed + k) % 3]
            f.cyl("backbar_bottle", M[key], bx - 13.0, sy, zs + 3.0, zs + 32.0, 3.6)
    count("backbar_bottle", 24)
    for s in (-1.0, 1.0):
        for px in (inner + 120.0, inner + 940.0):
            f.box("bar_canopy_post", M["dark"], px, s * 380.0, 0.0, 12.0, 12.0, 300.0)
    f.slab("bar_canopy", M["dark"], inner + 80.0, inner + 980.0, -420.0, 420.0, 300.0, 314.0)
    f.slab("bar_canopy_glow", M["glow"], inner + 976.0, inner + 980.0, -420.0, 420.0, 288.0, 296.0)
    f.slab("bar_sign_panel", M["dark"], inner + 974.0, inner + 980.0, -260.0, 260.0, 140.0, 300.0)
    for s in (-1.0, 1.0):
        f.cyl("bar_pendant_cord", M["dark"], inner + 530.0, s * 120.0, 250.0, 300.0, 0.8)
        f.cyl("bar_pendant_shade", M["dark"], inner + 530.0, s * 120.0, 228.0, 250.0, 14.0)
        f.cyl("bar_pendant_glow", M["glow"], inner + 530.0, s * 120.0, 226.0, 228.0, 12.0)
    f.text("sign_main", DECK_NAME, inner + 982.0, 0.0, 250.0, 0.0, 85.0)
    f.text("sign_sub", DECK_SUB, inner + 982.0, 0.0, 175.0, 0.0, 36.0)
    count("bar")


# ------------------------------------------------------------------ one face
def build_face(b, M, shrub_ok, ox, oy, oz, yaw, edge, hf, is_bar, seed):
    # hf is this face's half width: min(FACE_HALF, inner - 20). With every face inside its own
    # inner distance, two neighbouring decks only ever meet edge to edge on the 45-degree diagonal,
    # never overlapping in plan (no shared top faces, no flicker).
    f = Frame(b, ox, oy, oz, yaw)
    inner = 0.0
    # deck slab, border course, soffit, fascia with a warm glow line
    f.slab("deck_slab", M["deck"], inner, edge, -hf, hf, -30.0, 0.0)
    f.slab("deck_border", M["stone"], edge - 130.0, edge, -hf, hf, 0.0, 1.2)
    f.slab("deck_soffit", M["dark"], inner, edge, -hf, hf, -36.0, -30.0)
    f.slab("deck_fascia", M["dark"], edge - 2.0, edge + 6.0, -hf, hf, -70.0, 2.0)
    f.slab("deck_fascia_glow", M["glow"], edge + 5.5, edge + 8.0, -hf + 60.0, hf - 60.0,
           -62.0, -54.0)
    # support struts back to the facade on mounting cleats
    strut_ys = [0.0, -min(1100.0, hf - 250.0), min(1100.0, hf - 250.0)]
    for sy in strut_ys:
        f.slab("strut_cleat", M["dark"], -70.0, -10.0, sy - 60.0, sy + 60.0, -640.0, -560.0)
        f.seg("strut", M["dark"], -30.0, sy, -600.0, edge - 180.0, sy, -36.0, 26.0)
    # glass balustrade: outer edge and both sides, posts + panes + top rail + shoe
    n_out = max(6, int(2.0 * hf / 200.0))
    step = 2.0 * hf / n_out
    for i in range(n_out + 1):
        sy = -hf + i * step
        f.box("rail_post", M["steel"], edge - 14.0, sy, 76.0, 8.0, 8.0, 152.0)
    for i in range(n_out):
        sy = -hf + (i + 0.5) * step
        f.box("rail_glass", M["glass"], edge - 14.0, sy, 76.0, 2.0, step - 10.0, 132.0)
    f.box("rail_top", M["steel"], edge - 14.0, 0.0, 156.0, 12.0, 2.0 * hf, 8.0)
    f.box("rail_shoe", M["dark"], edge - 14.0, 0.0, 5.0, 14.0, 2.0 * hf, 10.0)
    for s in (-1.0, 1.0):
        n_side = 8
        run = (inner + 40.0, edge - 14.0)
        sstep = (run[1] - run[0]) / n_side
        for i in range(n_side):  # skip the last: the outer corner post already stands there
            sx = run[0] + i * sstep
            f.box("rail_post", M["steel"], sx, s * hf, 76.0, 8.0, 8.0, 152.0)
        for i in range(n_side):
            sx = run[0] + (i + 0.5) * sstep
            f.box("rail_glass", M["glass"], sx, s * hf, 76.0, sstep - 10.0, 2.0, 132.0)
        f.box("rail_top", M["steel"], (run[0] + run[1]) / 2.0, s * hf, 156.0,
              run[1] - run[0], 12.0, 8.0)
        f.box("rail_shoe", M["dark"], (run[0] + run[1]) / 2.0, s * hf, 5.0,
              run[1] - run[0], 14.0, 10.0)
    # uplight pucks along the balustrade base
    for i in range(5):
        sy = -hf + 100.0 + i * (2.0 * hf - 200.0) / 4.0
        f.box("uplight", M["glow"], edge - 70.0, sy, 3.0, 14.0, 8.0, 4.0)
        f.box("uplight_body", M["dark"], edge - 70.0, sy, 1.2, 18.0, 12.0, 3.0)
    # the two swings over the edge
    sy0 = min(SWING_SY, hf - 300.0)
    for sy in (-sy0, sy0):
        swing(f, M, edge, sy)
    # loungers only on wide faces (they need room clear of the swing legs); planters tuck by the wall
    if hf >= 1250.0:
        lounger(f, M, shrub_ok, edge - 1150.0, -(hf - 350.0))
        lounger(f, M, shrub_ok, edge - 1150.0, hf - 350.0)
    else:
        log(f"face yaw {yaw:.0f}: narrow deck (half width {hf:.0f}), loungers skipped")
    planter(f, M, shrub_ok, inner + 150.0, -(hf - 150.0), seed)
    planter(f, M, shrub_ok, inner + 150.0, hf - 150.0, seed + 1)
    if is_bar:
        build_bar(f, M, inner, seed)
    x, y = f.w(edge - 600.0, 0.0)
    point_light(f"deck_wash_{seed}", x, y, oz + 420.0, 1400.0, 2400.0)
    log(f"face yaw {yaw:.0f}: deck {2.0 * hf:.0f}x{edge:.0f} cm, 2 swings"
        + (", 2 loungers" if hf >= 1250.0 else "") + ", 2 planters"
        + (", VERTIGO bar" if is_bar else ""))


# ------------------------------------------------------------------ run
def run():
    M = {}
    missing = []
    for key, path in MATS.items():
        m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
        if m is None:
            missing.append(path)
        M[key] = m
    M["textmat"] = unreal.load_asset(TEXT_MAT) if unreal.EditorAssetLibrary.does_asset_exist(TEXT_MAT) else None
    if M["textmat"] is None:
        missing.append(TEXT_MAT)
    shrub_ok = unreal.EditorAssetLibrary.does_asset_exist(SHRUB)
    M["shrubmesh"] = unreal.load_asset(SHRUB) if shrub_ok else None
    if M["shrubmesh"] is None:
        shrub_ok = False
        log(f"{SHRUB} not found or not loadable: planters get leaf-coloured shrubs instead")
    if missing:
        raise RuntimeError(f"missing assets, nothing built: {', '.join(missing)}")

    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    clear = CC.Clearance(own_prefix=P, log=log)
    world = clear.world
    block = DP.OBS_TOWER_BLOCK
    x0, x1, y0, y1 = CP.block(block)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    log(f"{block}: x {x0:.0f}..{x1:.0f}, y {y0:.0f}..{y1:.0f}; the landmark stands at its centre {cx:.0f}, {cy:.0f}")
    # the street height: never trace at the tower centre (that hits the spire, not the street). Sample the
    # streets round the block instead and take the first solid hit, else the plan ground.
    street = None
    for sx, sy in ((x1 + 1500.0, cy), (cx, y1 + 1500.0), (x0 - 1500.0, cy), (cx, y0 - 1500.0)):
        street = clear.ground(sx, sy)
        if street is not None:
            log(f"street z {street:.0f} at ({sx:.0f}, {sy:.0f})")
            break
    if street is None:
        street = CP.G
        log(f"no ground trace on the streets round the block: deck height from plan street z {street:.0f}")
    deck = street + DECK_DH
    log(f"skydeck floor z {deck:.0f} ({DECK_DH / 100.0:.0f} m above the street)")

    ignore = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    faces = [((1.0, 0.0), 0.0, "bay/east"), ((0.0, 1.0), 90.0, "north"),
             ((-1.0, 0.0), 180.0, "west"), ((0.0, -1.0), -90.0, "south")]
    walls = []
    for (dx, dy), yaw, name in faces:
        reaches = []
        ok = True
        for hz in (deck - 600.0, deck, deck + 900.0):
            hit = trace_side(world, ignore, cx, cy, dx, dy, hz)
            if hit is None:
                log(f"face {name}: skipped, no facade hit at z {hz:.0f} (tower not built there?)")
                ok = False
                break
            reach, label = hit
            if not label.startswith(TOWER):
                log(f"face {name}: skipped, facade trace at z {hz:.0f} hit {label}, not the landmark")
                ok = False
                break
            reaches.append(reach)
        if ok:
            wall = max(reaches)
            log(f"face {name}: facade at {min(reaches):.0f}..{max(reaches):.0f} cm from the centre")
            walls.append((yaw, name, wall, dx, dy))
    if not walls:
        log("no faces found the landmark facade: nothing built")
        return

    b = Batch()
    built = []
    for idx, (yaw, name, wall, dx, dy) in enumerate(walls):
        inner_d = wall - EMBED
        edge = inner_d + DEPTH
        hf = min(FACE_HALF, inner_d - 20.0)
        if hf < 950.0:
            clear.skipped += 1
            log(f"face {name}: skipped, facade only {wall:.0f} cm out (deck half width {hf:.0f}, too narrow)")
            continue
        if dx != 0.0:
            box = (cx + dx * (inner_d - 250.0) if dx > 0.0 else cx + dx * (edge + EDGE_OUT),
                   cx + dx * (edge + EDGE_OUT) if dx > 0.0 else cx + dx * (inner_d - 250.0),
                   cy - hf - 50.0, cy + hf + 50.0,
                   deck - BOX_Z_BELOW, deck + BOX_Z_ABOVE)
            ox, oy = cx + dx * inner_d, cy
        else:
            box = (cx - hf - 50.0, cx + hf + 50.0,
                   cy + dy * (inner_d - 250.0) if dy > 0.0 else cy + dy * (edge + EDGE_OUT),
                   cy + dy * (edge + EDGE_OUT) if dy > 0.0 else cy + dy * (inner_d - 250.0),
                   deck - BOX_Z_BELOW, deck + BOX_Z_ABOVE)
            ox, oy = cx, cy + dy * inner_d
        prot = protected_hit(box)
        others = sorted({lb for lb, _ in obstacles(clear, box)
                         if not lb.startswith(TOWER) and not lb.startswith(P)})
        if prot or others:
            clear.skipped += 1
            log(f"face {name}: skipped, blocked by {prot or ', '.join(others[:4])}")
            continue
        try:
            clear.claim(*box)
            build_face(b, M, shrub_ok, ox, oy, deck, yaw, edge, hf, False, seed=idx * 131 + 7)
            built.append((yaw, name, ox, oy, edge, hf, idx))
        except Exception as e:  # noqa: BLE001
            log(f"FAILED on face {name}: {e}\n{traceback.format_exc()[-1500:]}")
    if not built:
        log("every face was blocked: nothing built")
        return
    # the bar goes on the bay face, else the first face built
    bar_on = next((i for i, (_, name, _, _, _, _, _) in enumerate(built) if name == "bay/east"), 0)
    yaw, name, ox, oy, edge, hf, idx = built[bar_on]
    try:
        f = Frame(b, ox, oy, deck, yaw)
        build_bar(f, M, 0.0, seed=idx * 131 + 7)
        x, y = f.w(530.0, 0.0)
        point_light("bar_wash", x, y, deck + 340.0, 1200.0, 2000.0)
        log(f"VERTIGO bar on the {name} face")
    except Exception as e:  # noqa: BLE001
        log(f"FAILED on the bar: {e}\n{traceback.format_exc()[-1500:]}")
    b.flush()
    spawn_texts(M)
    log(f"lights: {LIGHTS[0]} point lights, no shadows")
    log("placed: " + ", ".join(f"{k} {v}" for k, v in sorted(placed.items())))
    log(f"built {len(built)} of {len(walls)} faces ({', '.join(n for _, n, _, _, _, _, _ in built)}); "
        f"skipped {clear.skipped} spots that were not clear")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
unreal.log("SKYDECKSWINGS " + " | ".join(L)[-1500:])
