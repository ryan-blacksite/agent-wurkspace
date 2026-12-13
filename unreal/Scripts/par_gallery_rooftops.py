"""par_gallery_rooftops: gallery rooftops in the Arts District (job 713 of the office swarm).

SWARM.md job 713, word for word:
"Gallery rooftops in the Arts District: sculpture decks, a glass pavilion gallery, a bar, lounge seating, lit plinths"
Label prefix pglrx_, folder City/Paradise/GalleryRooftops.

Where (SWARM.md, "Paradise layer 5 (697-716, Dec 13): add-only", same rules as 650-669 / 630-649):
additions only, your own prefix and folder, city_clear.Clearance before every piece, stand on
clear.ground(x, y) / the traced roof, skip and log where that finds nothing, invented names, no people,
no real brands, no browns on furniture, never Ryan's tower, clear of every earlier job's pieces.
Every RULES.md pass holds. No final pass.

What it builds (add-only, nothing else touched):
- Finds bare Arts District building roofs at run time: a 10 m lattice over the 15 outskirts_plan "west"
  blocks (cols E,F,G x rows N2,N1,S1,S2,S3), traced down the way city_rooftops.py does (past World
  Partition HLOD stand-ins and hidden actors), keeping flat points on owesx_ / artix_ actors only, at
  least 5 m above the ring ground, grouped into roof planes per host building. Never Ryan's tower
  (far outside the scanned blocks, and a protected area to Clearance anyway). A roof plane carrying
  any already-dressed piece (hang_arts hartx_ rooftop terrace, amenities, night lights, paradise jobs,
  rtopx_ plant) is skipped whole. Up to 4 galleries, one per roof plane, at least 150 m apart.
- A gallery spot (26x18 m down to 20x15 m, either orientation) is searched centre-out inside the traced
  flat area and must pass all of: city_clear.Clearance over its footprint with a 4 m margin; a dense
  trace grid over the whole deck (plus a 2 m ring outside it) landing on the host roof at the one
  height, so parapets, penthouses and slab edges reject the spot; no dressed-roof piece within 4 m.
  The validated box is then claimed. Everything not validated is skipped and logged.
- Each gallery, on a pale paver deck with a dark border on a dark sub-slab and a glass balustrade
  round the edge (gate gap on the west side): a glass pavilion gallery (white frame, glass walls,
  solid art back wall, two free-standing art walls with framed canvases, bench, lit track bar); a bar
  along the south edge (finned dark counter, stone top, stocked back shelf with bottles, stools, a lit
  invented-name sign); lounge sofas and chairs with side tables; five lit sculpture plinths carrying
  abstract steel/stone sculptures; planters with shrubs; festoon poles with sagging string-light wires
  and warm bulbs; two low warm point lights. Invented names only, no people, no real brands, no browns.
- Additions only. Destroys only its own pglrx_ actors at the start (re-running is safe). Removes:
  nothing, hides nothing. Instanced: one actor per part across the whole job (engine shapes only).

Run in the live editor (PC session only, after the Arts District jobs 37/82 and hang_arts):
    py "Scripts/par_gallery_rooftops.py"
Log: par_gallery_rooftops.txt next to this script.
Model: Muse Spark 1.3 Contributor
"""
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
import outskirts_plan as OP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

P = "pglrx_"
FOLDER = "City/Paradise/GalleryRooftops"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPH = "/Engine/BasicShapes/Sphere"

SHRUB = "/Game/Exterior/Props/SM_ext_shrub"  # on main: unreal/Content/Exterior/Props/SM_ext_shrub.uasset

# Existing project materials only (every path checked under unreal/Content/ on this branch).
MATS = {
    "deck": "/Game/City/Plazas/M_PLZ_Stone",
    "deck_dark": "/Game/City/Plazas/M_PLZ_StoneDark",
    "stone": "/Game/City/Plazas/M_PLZ_White",
    "concrete": "/Game/City/Plazas/M_PLZ_Concrete",
    "granite": "/Game/City/RealBuildings/M_RB_PathGranite",
    "black": "/Game/City/Furniture/M_Furn_DarkMetal",
    "glass": "/Game/City/Storefronts/MI/MI_SF_Glass",
    "warm_glass": "/Game/City/Shops/M_SHOP_WarmGlass",
    "pale": "/Game/City/Storefronts/MI/MI_SF_PaleStone",
    "art_blue": "/Game/City/Storefronts/MI/MI_SF_Panel_boutique",
    "art_teal": "/Game/City/Storefronts/MI/MI_SF_Panel_jewel",
    "art_gold": "/Game/City/Storefronts/MI/MI_SF_Panel_cafe",
    "art_grey": "/Game/City/Storefronts/MI/MI_SF_Panel_upper",
    "bloom_red": "/Game/City/StreetLife/M_Lifex_FlowerRed",
    "bloom_gold": "/Game/City/StreetLife/M_Lifex_FlowerGold",
    "bloom_white": "/Game/City/StreetLife/M_Lifex_FlowerWhite",
    "slate": "/Game/City/RiverWalk/Life/M_Rwx_CushionCharcoal",
    "canvas": "/Game/City/RiverWalk/Life/M_Rwx_CanvasWhite",
    "glow": "/Game/City/Signage/M_SGN_GlowWarm",
}

# ------------------------------------------------------------------ roof finding (city_rooftops.py's method)
STEP = 1000.0            # scan lattice (10 m)
FLAT_TOL = 60.0          # neighbours / support samples count as the same roof within this (cm)
FLAT_R = 320.0           # neighbour sampling radius for the flat test
FLAT_NEED = 6            # of the 8 neighbours
MARGIN = 400.0           # keep 4 m clear of rooftop plant, parapets, cores and hatches
CHECK_H = 700.0          # clearance height over the deck (festoon poles top is deck + 330)
RISE_MIN = 500.0         # a roof must be at least this far above the ring ground (5 m)
MAX_GALLERIES = 4
MAX_LIGHTS = 8           # two per gallery
MIN_SEP = 15000.0        # galleries at least 150 m apart
SEED = 71317

HOST_PREFIXES = ("owesx_", "artix_")  # Arts District builders (jobs 37, 82)
# Words in a host label that mean a finished top, never a bare roof slab to build on.
ROOF_EXCLUDE = ("terrace", "deck", "bar", "pool", "lounge", "cinema", "cabana", "pergola", "lawn", "green",
                "plant", "glass", "rib", "edge", "parapet", "planter", "shrub", "light", "sign", "vent",
                "pipe", "rail", "canopy", "screen", "stage", "cafe", "halltop", "pave", "walk", "path",
                "court", "play", "bench", "tree", "grate", "lamp", "post", "stall", "mural", "sculpt",
                "table", "kiosk", "fountain", "pond", "market", "food", "bike", "rack", "fence", "gate")
EXCLUDE_RE = re.compile("|".join(ROOF_EXCLUDE))
# Prefixes of jobs that dress roofs: a gallery never lands within 4 m of one of their pieces.
DRESSED_PREFIXES = (
    "hrtx_", "hbzx_", "hrwx_", "hstx_", "hnex_", "hmrx_", "hbcx_", "hupx_", "hartx_", "hnwx_", "hnbx_",
    "hotx_", "hspx_", "hgdx_", "htpx_", "hhlx_", "hwlx_", "hlkx_", "hcpx_", "hesx_", "hfsx_", "hmkx_",
    "hmux_", "hcnx_", "hrsx_", "hr3rx_",
    "amrx_", "amnwx_", "amnbx_", "amgdx_", "amhlx_", "amesx_", "amlkx_", "amupx_", "amdtx_", "amwpx_",
    "amcpx_", "amfsx_", "ammkx_", "ammux_", "amcix_", "amrsx_", "amolx_", "amtpx_", "amspx_",
    "pskx_", "ptrx_", "pisx_", "pbgx_", "phlx_", "pftx_", "pgax_", "pzlx_", "pskbx_", "pbdx_", "pcwx_",
    "pcbx_", "pmgx_", "pnmx_", "prgx_", "prcx_", "pinfx_", "pdjx_", "prhtx_", "prtx_",
    "nl332x_", "nl333x_", "nl334x_", "nl335x_", "nl336x_", "nl337x_", "nl338x_", "nr3lx_", "rtopx_",
)
DressedBox = []  # filled in run(): [(box, label)] for those prefixes, from the Clearance scan

SIZES = [(2600.0, 1800.0), (2300.0, 1700.0), (2000.0, 1500.0)]  # deck (w along x, d along y), largest first
NAMES = ["ATELIER SKY GALLERY", "MERIDIAN ROOF ATELIER", "THE HALO GALLERY DECK", "VESSEL SKY GALLERY"]

_IGN = []  # hidden actors the roof traces look through

L = []
placed = {}
LIGHTS = [0]
SKIPPED = [0]


def log(msg):
    L.append(str(msg))
    print(str(msg))


def count(key, n=1):
    placed[key] = placed.get(key, 0) + n


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def local(x, y, yaw, lx, ly):
    r = math.radians(yaw)
    return x + math.cos(r) * lx - math.sin(r) * ly, y + math.sin(r) * lx + math.cos(r) * ly


# ------------------------------------------------------------------ instancing (engine shapes only)
_sds = [None]
_flagged = set()


def ism_actor(label, sm_path, mat, transforms, no_shadow=False):
    sm = unreal.load_asset(sm_path)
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
    if no_shadow:
        try:
            comp.set_editor_property("cast_shadow", False)
        except Exception as e:  # noqa: BLE001
            log(f"  note: {label}: cast_shadow not set ({e})")
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    if mat is not None:  # Map Check: ISM use flagged on the base material
        base = mat.get_base_material()
        if base is not None and base.get_path_name() not in _flagged:
            _flagged.add(base.get_path_name())
            try:
                unreal.MaterialEditingLibrary.set_base_material_usage(
                    base, unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
            except Exception as e:  # noqa: BLE001
                log(f"  note: ISM usage not flagged on {mat.get_name()}: ({e})")
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """One InstancedStaticMeshComponent actor per (part, mesh, material): transforms queued, flushed once."""

    def __init__(self):
        self.q = {}

    def put(self, key, mesh, mat, x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None):
        sy = sx if sy is None else sy
        sz = sx if sz is None else sz
        self.q.setdefault((key, mesh, mat), (mat, []))[1].append(xform(x, y, z, yaw, sx, sy, sz))

    def box(self, key, mat, x0, x1, y0, y1, z0, z1, yaw=0.0):
        self.put(key, CUBE, mat, (x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, yaw,
                 abs(x1 - x0) / 100.0, abs(y1 - y0) / 100.0, abs(z1 - z0) / 100.0)

    def cyl(self, key, mat, x, y, z0, z1, r, yaw=0.0):
        self.put(key, CYL, mat, x, y, (z0 + z1) / 2.0, yaw, r / 50.0, r / 50.0, abs(z1 - z0) / 100.0)

    def sph(self, key, mat, x, y, z, r, yaw=0.0):
        self.put(key, SPH, mat, x, y, z, yaw, r / 50.0, r / 50.0, r / 50.0)

    def seg(self, key, mat, p0, p1, w):
        mx, my, mz = (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0
        ln = math.sqrt((p1[0] - p0[0]) ** 2 + (p1[1] - p0[1]) ** 2 + (p1[2] - p0[2]) ** 2)
        yaw = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
        pitch = math.degrees(math.asin(max(-1.0, min(1.0, (p1[2] - p0[2]) / ln)))) if ln > 0.01 else 0.0
        t = xform(mx, my, mz, 0.0, 1.0, 1.0, 1.0)
        t.rotation = unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw)
        t.scale = unreal.Vector(ln / 100.0, w / 100.0, w / 100.0)
        self.q.setdefault((key, CUBE, mat), (mat, []))[1].append(t)

    def flush(self):
        n = 0
        for (key, mesh, _m), (mat, ts) in self.q.items():
            ism_actor(key, mesh, mat, ts, no_shadow=(mat is not None and mat.get_name().endswith("GlowWarm")))
            n += len(ts)
        k = len(self.q)
        self.q = {}
        log(f"instanced {n} pieces in {k} actors")
        return n


# ------------------------------------------------------------------ lights and text
def point_light(label, x, y, z, cd, radius, temp=2700.0):
    if LIGHTS[0] >= MAX_LIGHTS:
        log(f"  light budget used up: {label} skipped")
        return
    try:
        a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
        c = a.point_light_component
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        c.set_editor_property("intensity", float(cd))
        c.set_editor_property("attenuation_radius", float(radius))
        c.set_editor_property("use_temperature", True)
        c.set_editor_property("temperature", float(temp))
        c.set_editor_property("cast_shadows", False)
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Lights")
        LIGHTS[0] += 1
        count("light")
    except Exception as e:  # noqa: BLE001
        log(f"light {label} not made: {e}")


def spawn_text(label, text, x, y, z, yaw, size):
    """Lit name lettering just off a sign panel's face (yaw = the way the text faces, its outward normal)."""
    try:
        a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                      unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        c = a.text_render
        try:
            c.set_editor_property("text", text)
        except Exception:  # noqa: BLE001
            c.set_text(text)
        c.set_editor_property("world_size", float(size))
        c.set_editor_property("text_render_color", unreal.Color(r=255, g=214, b=160, a=255))
        try:
            c.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
            c.set_editor_property("vertical_alignment", unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        except Exception as e:  # noqa: BLE001
            log(f"  text alignment not set for {label}: {e}")
        a.set_actor_label(P + label)
        a.set_folder_path(FOLDER + "/Text")
        count("sign_text")
    except Exception as e:  # noqa: BLE001
        log(f"text {label} not made: {e}")


# ------------------------------------------------------------------ roof scan
def hidden_actors():
    """Actors the roof traces look through: every actor whose meshes are all hidden."""
    out = []
    for a in ea.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        if comps and not any(c.is_visible() for c in comps):
            out.append(a)
    return out


def roof_at(clear, x, y):
    """(top z, label of the actor hit) under (x, y): downward complex trace past HLOD stand-ins and
    hidden actors (city_rooftops.py's method)."""
    ignore = list(_IGN)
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
        if actor is not None and ("HLOD" in actor.get_actor_label() or "HLOD" in actor.get_class().get_name()):
            ignore.append(actor)
            continue
        return t[5].z, (actor.get_actor_label() if actor is not None else "")
    return None, ""


def is_roof_host(label):
    """A bare Arts District building roof: an owesx_/artix_ actor that is not already a finished top."""
    if not label.startswith(HOST_PREFIXES):
        return False
    return EXCLUDE_RE.search(label.lower()) is None


def scan(clear):
    """Flat roof points on Arts District buildings, grouped into (host, height) roof planes."""
    blocks = [OP.block(f"{c}-{r}") for c in OP.DISTRICTS["west"]["cols"] for r in OP.DISTRICTS["west"]["rows"]]
    log(f"scanning {len(blocks)} Arts District blocks (outskirts_plan 'west')")
    cand = []
    for (x0, x1, y0, y1) in blocks:
        nx = max(1, int((x1 - x0) / STEP))
        ny = max(1, int((y1 - y0) / STEP))
        for i in range(nx):
            x = x0 + (i + 0.5) * STEP
            for j in range(ny):
                y = y0 + (j + 0.5) * STEP
                z, who = roof_at(clear, x, y)
                if z is None or not is_roof_host(who):
                    continue
                good = 0
                for k in range(8):
                    a = math.radians(k * 45.0)
                    zn, whon = roof_at(clear, x + FLAT_R * math.cos(a), y + FLAT_R * math.sin(a))
                    if zn is not None and abs(zn - z) <= FLAT_TOL and is_roof_host(whon):
                        good += 1
                if good < FLAT_NEED:
                    continue
                cand.append((z, x, y, who))
    # Height above the ring ground: the ring samples land on street/plaza/soil, not on this roof.
    roofs = []
    for (z, x, y, who) in cand:
        gs = []
        for k in range(8):
            a = math.radians(k * 45.0 + 22.5)
            gz = clear.ground(x + 5500.0 * math.cos(a), y + 5500.0 * math.sin(a))
            if gz is not None:
                gs.append(gz)
        if len(gs) < 3:
            continue
        gs.sort()
        if z - gs[len(gs) // 2] < RISE_MIN:
            continue
        roofs.append((z, x, y, who))
    log(f"roof candidates: {len(roofs)} flat points on Arts roofs (from {len(cand)} flat owesx_/artix_ points)")
    planes = {}
    for (z, x, y, who) in roofs:
        planes.setdefault((who, round(z / FLAT_TOL)), []).append((x, y, z))
    out = []
    for (who, _zb), pts in planes.items():
        if len(pts) < 6:
            continue
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        out.append({"label": who, "z": sum(p[2] for p in pts) / len(pts), "n": len(pts),
                    "x0": min(xs), "x1": max(xs), "y0": min(ys), "y1": max(ys)})
    out.sort(key=lambda c: (-(c["x1"] - c["x0"]) * (c["y1"] - c["y0"]), c["label"]))
    log(f"roof planes: {len(out)} on Arts hosts")
    return out


def dressed_near(x0, x1, y0, y1, pad=400.0):
    """True when an already-dressed roof piece sits within pad of the box (another job owns that roof)."""
    for (b, label) in DressedBox:
        if x0 - pad < b[1] and b[0] < x1 + pad and y0 - pad < b[3] and b[2] < y1 + pad:
            return label
    return None


def support_grid(clear, cx, cy, z, w, d, yaw, host):
    """True when a dense grid over the deck plus a 2 m ring outside it all lands on the host roof at z."""
    pts = []
    nx = max(2, int(round(w / 400.0)))
    ny = max(2, int(round(d / 400.0)))
    for i in range(nx + 1):
        for j in range(ny + 1):
            lx = -w / 2 - 200.0 + (w + 400.0) * i / nx
            ly = -d / 2 - 200.0 + (d + 400.0) * j / ny
            pts.append((lx, ly))
    for (lx, ly) in pts:
        wx, wy = local(cx, cy, yaw, lx, ly)
        zn, whon = roof_at(clear, wx, wy)
        if zn is None or abs(zn - z) > FLAT_TOL or whon != host:
            return False
    return True


def validate(clear, plane, w, d, yaw):
    """Centre-out search for a deck spot inside the plane: clearance, dressed-roof keep-out, support grid.
    The search window reaches 6 m past the traced points (the lattice under-samples the true roof); the
    support grid and the clearance check are what reject spots past the roof edge."""
    cx0 = (plane["x0"] + plane["x1"]) / 2.0
    cy0 = (plane["y0"] + plane["y1"]) / 2.0
    hw, hd = (w / 2.0, d / 2.0) if abs((yaw % 180.0)) < 1.0 else (d / 2.0, w / 2.0)
    lim_x = (plane["x1"] - plane["x0"]) / 2.0 - hw + 600.0
    lim_y = (plane["y1"] - plane["y0"]) / 2.0 - hd + 600.0
    if lim_x < 0.0 or lim_y < 0.0:
        return None
    rings = [(0.0, 0.0)]
    step = 400.0
    kx = int(lim_x // step)
    ky = int(lim_y // step)
    for r in range(1, max(kx, ky) + 1):
        for ix in range(-min(r, kx), min(r, kx) + 1):
            for iy in (-min(r, ky), min(r, ky)):
                rings.append((ix * step, iy * step))
        for iy in range(-min(r, ky) + 1, min(r, ky)):
            for ix in (-min(r, kx), min(r, kx)):
                rings.append((ix * step, iy * step))
    z = plane["z"]
    ex0, ex1, ey0, ey1 = plane["x0"] - 600.0, plane["x1"] + 600.0, plane["y0"] - 600.0, plane["y1"] + 600.0
    for (ox, oy) in rings:
        cx, cy = cx0 + ox, cy0 + oy
        if cx - hw < ex0 or cx + hw > ex1 or cy - hd < ey0 or cy + hd > ey1:
            continue
        x0, x1, y0, y1 = cx - hw, cx + hw, cy - hd, cy + hd
        if not clear.is_clear(x0, x1, y0, y1, z + 1.0, z + CHECK_H, margin=MARGIN,
                              what=f"gallery deck at ({cx:.0f},{cy:.0f},{z:.0f})"):
            SKIPPED[0] += 1
            continue
        hit = dressed_near(x0, x1, y0, y1)
        if hit is not None:
            log(f"skip deck at ({cx:.0f},{cy:.0f}): dressed roof piece {hit} within 4 m")
            SKIPPED[0] += 1
            continue
        if not support_grid(clear, cx, cy, z, w, d, yaw, plane["label"]):
            SKIPPED[0] += 1
            continue
        if not clear.claim(x0, x1, y0, y1, z + 1.0, z + CHECK_H):
            SKIPPED[0] += 1
            continue
        return (cx, cy, z)
    return None


# ------------------------------------------------------------------ builders (deck-local frame, base = roof slab top)
def build_deck(b, M, cx, cy, z, w, d, yaw):
    """Pale paver deck on a dark sub-slab with a jointed dark border; tops: pavers z +14."""
    n = 0
    nx = max(1, int(round(w / 110.0)))
    ny = max(1, int(round(d / 110.0)))
    pw, pd = w / nx, d / ny
    for i in range(nx):
        for j in range(ny):
            lx0, ly0 = -w / 2 + i * pw, -d / 2 + j * pd
            wx0, wy0 = local(cx, cy, yaw, lx0 + 1, ly0 + 1)
            wx1, wy1 = local(cx, cy, yaw, lx0 + pw - 1, ly0 + pd - 1)
            b.box("deck_pave", M["deck"], min(wx0, wx1), max(wx0, wx1), min(wy0, wy1), max(wy0, wy1),
                  z + 8, z + 14, yaw)
            n += 1
    count("deck_paver", n)
    for (lx0, lx1, ly0, ly1) in ((-w / 2, w / 2, -d / 2, -d / 2 + 26), (-w / 2, w / 2, d / 2 - 26, d / 2),
                                (-w / 2, -w / 2 + 26, -d / 2 + 26, d / 2 - 26),
                                (w / 2 - 26, w / 2, -d / 2 + 26, d / 2 - 26)):
        for s in range(max(1, int(round(((lx1 - lx0) + (ly1 - ly0)) / 210.0)))):
            fx0 = lx0 + (lx1 - lx0) * s / max(1, int(round(((lx1 - lx0) + (ly1 - ly0)) / 210.0)))
            fx1 = lx0 + (lx1 - lx0) * (s + 1) / max(1, int(round(((lx1 - lx0) + (ly1 - ly0)) / 210.0))) - 0.6
            fy0 = ly0 + (ly1 - ly0) * s / max(1, int(round(((lx1 - lx0) + (ly1 - ly0)) / 210.0)))
            fy1 = ly0 + (ly1 - ly0) * (s + 1) / max(1, int(round(((lx1 - lx0) + (ly1 - ly0)) / 210.0))) - 0.6
            wx0, wy0 = local(cx, cy, yaw, fx0, fy0)
            wx1, wy1 = local(cx, cy, yaw, fx1, fy1)
            b.box("deck_border", M["deck_dark"], min(wx0, wx1), max(wx0, wx1), min(wy0, wy1), max(wy0, wy1),
                  z + 8, z + 15, yaw)
            count("deck_border")
    wx0, wy0 = local(cx, cy, yaw, -w / 2, -d / 2)
    wx1, wy1 = local(cx, cy, yaw, w / 2, d / 2)
    b.box("deck_sub", M["deck_dark"], min(wx0, wx1), max(wx0, wx1), min(wy0, wy1), max(wy0, wy1), z, z + 8, yaw)
    count("deck_sub")
    return z + 14  # deck top


def build_rail(b, M, cx, cy, zt, w, d, yaw):
    """Glass balustrade round the deck on the border tops, gate gap in the west rail."""
    inset = 14.0
    hw, hd = w / 2 - inset, d / 2 - inset
    gw = 85.0
    runs = [((-hw, -hd), (-hw, -gw)), ((-hw, gw), (-hw, hd)),
            ((-hw, hd), (hw, hd)), ((hw, hd), (hw, -hd)), ((hw, -hd), (-hw, -hd))]
    done_posts = set()
    for (ax, ay), (bx, by) in runs:
        ln = math.hypot(bx - ax, by - ay)
        if ln < 1.0:
            continue
        n = max(1, int(round(ln / 145.0)))
        pts = [(ax + (bx - ax) * i / n, ay + (by - ay) * i / n) for i in range(n + 1)]
        for (lx, ly) in pts:
            key = (round(lx), round(ly))
            if key not in done_posts:
                wx, wy = local(cx, cy, yaw, lx, ly)
                b.box("rail_post", M["black"], wx - 3, wx + 3, wy - 3, wy + 3, zt, zt + 112, yaw)
                count("rail_post")
                done_posts.add(key)
        for pa, pb in zip(pts[:-1], pts[1:]):
            horiz = abs(pb[0] - pa[0]) > abs(pb[1] - pa[1])
            pax, pay = local(cx, cy, yaw, pa[0], pa[1])
            pbx, pby = local(cx, cy, yaw, pb[0], pb[1])
            if horiz:
                x0, x1 = min(pax, pbx) + 4, max(pax, pbx) - 4
                if x1 - x0 < 4:
                    continue
                b.box("rail_shoe", M["black"], x0, x1, pay - 4, pay + 4, zt, zt + 13, yaw)
                b.box("rail_rail", M["pale"], x0, x1, pay - 4.5, pay + 4.5, zt + 106, zt + 113, yaw)
                b.box("rail_glass", M["glass"], x0, x1, pay - 0.7, pay + 0.7, zt + 13, zt + 106, yaw)
            else:
                y0, y1 = min(pay, pby) + 4, max(pay, pby) - 4
                if y1 - y0 < 4:
                    continue
                b.box("rail_shoe", M["black"], pax - 4, pax + 4, y0, y1, zt, zt + 13, yaw)
                b.box("rail_rail", M["pale"], pax - 4.5, pax + 4.5, y0, y1, zt + 106, zt + 113, yaw)
                b.box("rail_glass", M["glass"], pax - 0.7, pax + 0.7, y0, y1, zt + 13, zt + 106, yaw)
            count("rail_run", 3)
    for gy in (-gw, gw):  # gate posts with warm cap lights
        wx, wy = local(cx, cy, yaw, -hw, gy)
        b.box("rail_gatecap", M["glow"], wx - 5, wx + 5, wy - 5, wy + 5, zt + 112, zt + 120, yaw)
        count("rail_gatecap")


def build_pavilion(b, M, cx, cy, zt, yaw, rng):
    """Glass pavilion gallery 1000 x 720: white frame, glass walls, art back wall, two art
    walls with framed canvases, bench, lit track bar. Door opening in the south wall."""
    W, D = 1000.0, 720.0
    hw, hd = W / 2, D / 2

    def W2(lx0, lx1, ly0, ly1, z0, z1, key, mat):
        a0, b0 = local(cx, cy, yaw, lx0, ly0)
        a1, b1 = local(cx, cy, yaw, lx1, ly1)
        b.box(key, mat, min(a0, a1), max(a0, a1), min(b0, b1), max(b0, b1), z0, z1, yaw)
        count(key)

    W2(-hw, hw, -hd, -hd + 8, zt, zt + 18, "pav_curb", M["stone"])          # curbs
    W2(-hw, hw, hd - 8, hd, zt, zt + 18, "pav_curb", M["stone"])
    W2(-hw, -hw + 8, -hd, hd, zt, zt + 18, "pav_curb", M["stone"])
    W2(hw - 8, hw, -hd, hd, zt, zt + 18, "pav_curb", M["stone"])
    for sx in (-1.0, 1.0):                                                  # corner posts
        for sy in (-1.0, 1.0):
            W2(sx * hw - 4, sx * hw + 4, sy * hd - 4, sy * hd + 4, zt + 18, zt + 300, "pav_post", M["stone"])
    for mx in (-375.0, -250.0, -125.0, 125.0, 250.0, 375.0):                # south/north mullions
        W2(mx - 3, mx + 3, -hd, -hd + 6, zt + 18, zt + 300, "pav_mull", M["stone"])
        W2(mx - 3, mx + 3, hd - 6, hd, zt + 18, zt + 300, "pav_mull", M["stone"])
    for my in (-240.0, -120.0, 0.0, 120.0, 240.0):                          # east/west mullions
        W2(-hw, -hw + 6, my - 3, my + 3, zt + 18, zt + 300, "pav_mull", M["stone"])
        W2(hw - 6, hw, my - 3, my + 3, zt + 18, zt + 300, "pav_mull", M["stone"])
    for sy in (-1.0, 1.0):                                                  # eave beams + roof slab + parapet
        W2(-hw - 6, hw + 6, sy * hd - 5, sy * hd + 5, zt + 300, zt + 312, "pav_beam", M["stone"])
    W2(-hw - 6, -hw + 2, -hd, hd, zt + 300, zt + 312, "pav_beam", M["stone"])
    W2(hw - 2, hw + 6, -hd, hd, zt + 300, zt + 312, "pav_beam", M["stone"])
    W2(-hw - 6, hw + 6, -hd - 6, hd + 6, zt + 312, zt + 326, "pav_roof", M["concrete"])
    W2(-hw - 6, hw + 6, -hd - 6, -hd + 2, zt + 326, zt + 352, "pav_parapet", M["stone"])
    W2(-hw - 6, hw + 6, hd - 2, hd + 6, zt + 326, zt + 352, "pav_parapet", M["stone"])
    W2(-hw - 6, -hw + 2, -hd, hd, zt + 326, zt + 352, "pav_parapet", M["stone"])
    W2(hw - 2, hw + 6, -hd, hd, zt + 326, zt + 352, "pav_parapet", M["stone"])
    # Glass walls (door opening 170 wide in the south wall, centred x 0).
    for (x0, x1) in ((-hw + 8, -88.0), (88.0, hw - 8)):
        W2(x0, x1, -hd + 0.6, -hd + 1.8, zt + 18, zt + 300, "pav_glass", M["glass"])
    W2(-88.0, 88.0, -hd + 0.6, -hd + 1.8, zt + 248, zt + 300, "pav_glass", M["glass"])  # door header glass
    W2(-hw + 8, hw - 8, hd - 1.8, hd - 0.6, zt + 18, zt + 300, "pav_glass", M["glass"])
    W2(-hw + 1.8, -hw + 0.6, -hd + 8, hd - 8, zt + 18, zt + 300, "pav_glass", M["glass"])
    W2(hw - 0.6, hw - 1.8, -hd + 8, hd - 8, zt + 18, zt + 300, "pav_glass", M["glass"])
    for dx in (-88.0, 88.0):                                                # door posts + pull handle
        W2(dx - 3, dx + 3, -hd, -hd + 6, zt + 18, zt + 250, "pav_post", M["stone"])
    W2(-88.0, 88.0, -hd, -hd + 6, zt + 242, zt + 250, "pav_post", M["stone"])
    hx, hy = local(cx, cy, yaw, 120.0, -hd + 1.0)
    b.box("pav_handle", M["black"], hx - 1.5, hx + 1.5, hy - 2, hy + 2, zt + 110, zt + 150, yaw)
    count("pav_handle")
    # Solid art back wall inside the north glass (white, proud of the glass).
    W2(-hw + 20, hw - 20, hd - 60, hd - 48, zt + 18, zt + 290, "pav_artwall", M["canvas"])
    arts = [M["art_blue"], M["art_teal"], M["art_gold"], M["art_grey"]]
    for i, ax in enumerate((-330.0, -110.0, 110.0, 330.0)):                 # four framed canvases
        mat = arts[i % len(arts)]
        W2(ax - 85, ax + 85, hd - 62, hd - 60, zt + 120, zt + 240, "pav_canvas", mat)
        W2(ax - 89, ax + 89, hd - 63, hd - 60, zt + 116, zt + 120, "pav_frame", M["black"])
        W2(ax - 89, ax + 89, hd - 63, hd - 60, zt + 240, zt + 244, "pav_frame", M["black"])
        W2(ax - 89, ax - 85, hd - 63, hd - 60, zt + 116, zt + 244, "pav_frame", M["black"])
        W2(ax + 85, ax + 89, hd - 63, hd - 60, zt + 116, zt + 244, "pav_frame", M["black"])
    # Two free-standing double-sided art walls with two canvases each.
    for k, wx in enumerate((-190.0, 190.0)):
        W2(wx - 160, wx + 160, -14, 14, zt + 18, zt + 250, "pav_island", M["canvas"])
        W2(wx - 170, wx + 170, -20, 20, zt + 18, zt + 26, "pav_islandbase", M["black"])
        for j, off in enumerate((-80.0, 80.0)):
            mat = arts[(k * 2 + j + 1) % len(arts)]
            W2(wx + off - 62, wx + off + 62, 14.0, 15.4, zt + 90, zt + 200, "pav_canvas2", mat)
            W2(wx + off - 62, wx + off + 62, -15.4, -14.0, zt + 90, zt + 200, "pav_canvas2", mat)
            W2(wx + off - 66, wx + off + 66, 14.0, 15.0, zt + 86, zt + 204, "pav_frame2", M["black"])
            W2(wx + off - 66, wx + off + 66, -15.0, -14.0, zt + 86, zt + 204, "pav_frame2", M["black"])
    # Bench + lit track bar with three spots, hung from the roof slab on rods.
    W2(-140, 140, -180, -140, zt + 44, zt + 52, "pav_benchseat", M["slate"])
    for sx in (-110.0, 110.0):
        W2(sx - 6, sx + 6, -176, -144, zt, zt + 44, "pav_benchleg", M["black"])
    W2(-260, 260, -40, -32, zt + 288, zt + 294, "pav_track", M["black"])
    for tx in (-200.0, 0.0, 200.0):
        W2(tx - 8, tx + 8, -48, -24, zt + 272, zt + 288, "pav_spot", M["black"])
        W2(tx - 4, tx + 4, -44, -28, zt + 266, zt + 272, "pav_spotglow", M["glow"])
        W2(tx - 2, tx + 2, -36, -34, zt + 294, zt + 312, "pav_hanger", M["black"])
    W2(-260, 260, -hd + 8, -hd + 12, zt + 296, zt + 300, "pav_strip", M["glow"])  # warm strip over the door


def build_bar(b, M, cx, cy, zt, yaw, name, rng):
    """Bar along the south edge: finned dark counter, stone top, stocked back shelf, stools, lit name."""
    BL = 700.0

    def W2(lx0, lx1, ly0, ly1, z0, z1, key, mat):
        a0, b0 = local(cx, cy, yaw, lx0, ly0)
        a1, b1 = local(cx, cy, yaw, lx1, ly1)
        b.box(key, mat, min(a0, a1), max(a0, a1), min(b0, b1), max(b0, b1), z0, z1, yaw)
        count(key)

    W2(-BL / 2, BL / 2, -35, 35, zt + 8, zt + 104, "bar_body", M["black"])
    W2(-BL / 2 + 12, BL / 2 - 12, -28, 28, zt, zt + 8, "bar_body", M["black"])
    x = -BL / 2 + 20
    while x <= BL / 2 - 20:                                                 # fins proud of the front (+y)
        W2(x - 3, x + 3, 35, 40, zt + 10, zt + 100, "bar_fins", M["pale"])
        x += 36.0
    W2(-BL / 2 - 12, BL / 2 + 12, -46, 46, zt + 104, zt + 111, "bar_top", M["granite"])
    W2(-BL / 2 + 10, BL / 2 - 10, 38, 44, zt + 22, zt + 27, "bar_foot", M["pale"])  # footrail
    # Back shelf unit behind the counter (-y), stocked bottles, warm strips, glass upstand.
    W2(-BL / 2, BL / 2, -120, -100, zt, zt + 200, "bar_back", M["black"])
    W2(-BL / 2, BL / 2, -100, -97, zt + 60, zt + 200, "bar_backglass", M["warm_glass"])
    for sz in (70.0, 130.0):
        W2(-BL / 2 + 10, BL / 2 - 10, -112, -100, zt + sz, zt + sz + 5, "bar_shelf", M["pale"])
        W2(-BL / 2 + 10, BL / 2 - 10, -111, -109, zt + sz - 4, zt + sz, "bar_strip", M["glow"])
    W2(-BL / 2, BL / 2, -112, -100, zt + 196, zt + 200, "bar_strip", M["glow"])
    bottles = [M["art_teal"], M["bloom_red"], M["bloom_gold"], M["art_blue"]]
    for i in range(14):
        bx = -BL / 2 + 40 + i * 44.0
        shelf = zt + 75 if i % 2 == 0 else zt + 135
        h = 22.0 + (i * 37 % 18)
        W2(bx - 6, bx + 6, -110, -102, shelf, shelf + h, "bar_bottle", bottles[i % len(bottles)])
    # Four stools north of the counter.
    for i, sx in enumerate((-252.0, -84.0, 84.0, 252.0)):
        W2(sx - 20, sx + 20, 120, 160, zt + 62, zt + 70, "bar_seat", M["slate"])
        a0, b0 = local(cx, cy, yaw, sx, 140)
        b.cyl("bar_stem", M["black"], a0, b0, zt, zt + 62, 3.0, yaw)
        count("bar_stem")
        b.cyl("bar_base", M["black"], a0, b0, zt, zt + 4, 18.0, yaw)
        count("bar_base")
    # Name posts + panel + lettering over the working gap.
    for px in (-BL / 2 - 10, BL / 2 + 10):
        W2(px - 5, px + 5, -20, 20, zt, zt + 300, "bar_signpost", M["black"])
    W2(-BL / 2 - 10, BL / 2 + 10, -14, 14, zt + 252, zt + 300, "bar_sign", M["black"])
    W2(-BL / 2 - 6, BL / 2 + 6, 14.4, 15.2, zt + 258, zt + 294, "bar_signface", M["warm_glass"])
    sx, sy = local(cx, cy, yaw, 0, 16.5)
    wyaw = (yaw + 90.0) % 360.0
    spawn_text(f"bar_name_{name.split()[0].lower()}", name, sx, sy, zt + 276, wyaw, 34.0)


def build_lounge(b, M, cx, cy, zt, yaw, rng):
    """Lounge cluster: two facing sofas, two chairs, side tables with tray + vase, rug inlay."""
    def W2(lx0, lx1, ly0, ly1, z0, z1, key, mat):
        a0, b0 = local(cx, cy, yaw, lx0, ly0)
        a1, b1 = local(cx, cy, yaw, lx1, ly1)
        b.box(key, mat, min(a0, a1), max(a0, a1), min(b0, b1), max(b0, b1), z0, z1, yaw)
        count(key)

    W2(-260, 260, -210, 210, zt, zt + 2, "lounge_rug", M["concrete"])        # rug inlay, 2 cm proud
    for sy in (-1.0, 1.0):                                                  # two facing sofas (220 long)
        W2(-110, 110, sy * 150 - 42, sy * 150 + 42, zt + 16, zt + 48, "sofa_base", M["slate"])
        W2(-110, 110, sy * 150 + 42, sy * 150 + 62, zt + 16, zt + 110, "sofa_back", M["slate"])
        W2(-110, -90, sy * 150 - 42, sy * 150 + 62, zt + 16, zt + 96, "sofa_arm", M["slate"])
        W2(90, 110, sy * 150 - 42, sy * 150 + 62, zt + 16, zt + 96, "sofa_arm", M["slate"])
        for px in (-80.0, 80.0):                                            # loose pillows
            W2(px - 26, px + 26, sy * 150 + 30, sy * 150 + 52, zt + 48, zt + 86, "sofa_pillow", M["canvas"])
        for lx in (-95.0, 95.0):                                            # steel feet
            for ly in (sy * 150 - 34, sy * 150 + 34):
                W2(lx - 3, lx + 3, ly - 3, ly + 3, zt + 2, zt + 16, "sofa_foot", M["black"])
    for sx in (-1.0, 1.0):                                                  # two end chairs facing in
        W2(sx * 200 - 40, sx * 200 + 40, -40, 40, zt + 2, zt + 46, "chair_base", M["slate"])
        W2(sx * 200 + 40, sx * 200 + 58, -40, 40, zt + 2, zt + 104, "chair_back", M["slate"])
        W2(sx * 200 - 40, sx * 200 + 58, -40, -30, zt + 2, zt + 88, "chair_arm", M["slate"])
        W2(sx * 200 - 40, sx * 200 + 58, 30, 40, zt + 2, zt + 88, "chair_arm", M["slate"])
    for tx in (-170.0, 170.0):                                              # side tables with tray, vase, bloom
        a0, b0 = local(cx, cy, yaw, tx, 0)
        b.cyl("table_top", M["granite"], a0, b0, zt + 50, zt + 55, 30.0, yaw)
        count("table_top")
        b.cyl("table_stem", M["black"], a0, b0, zt, zt + 50, 3.5, yaw)
        count("table_stem")
        b.cyl("table_tray", M["pale"], a0, b0, zt + 55, zt + 57, 22.0, yaw)
        count("table_tray")
        v0, v1 = local(cx, cy, yaw, tx + 12, 6)
        b.cyl("table_vase", M["art_teal"], v0, v1, zt + 57, zt + 74, 4.5, yaw)
        count("table_vase")
        b.sph("table_bloom", M["bloom_white"], v0, v1, zt + 78, 5.0, yaw)
        count("table_bloom")


def build_festoon(b, M, cx, cy, zt, yaw, lx0, lx1, ly0, ly1):
    """Four corner poles with sagging wires and warm bulbs over a rectangle."""
    tops = []
    for (lx, ly) in ((lx0, ly0), (lx1, ly0), (lx1, ly1), (lx0, ly1)):
        px, py = local(cx, cy, yaw, lx, ly)
        b.cyl("fest_pole", M["black"], px, py, zt, zt + 330, 4.0, yaw)
        count("fest_pole")
        b.sph("fest_cap", M["glow"], px, py, zt + 334, 6.0, yaw)
        count("fest_cap")
        tops.append((px, py, zt + 328))
    for (a, c) in ((0, 1), (1, 2), (2, 3), (3, 0), (0, 2)):
        p0, p1 = tops[a], tops[c]
        n = 8
        prev = None
        for i in range(n + 1):
            t = i / n
            sag = 42.0 * math.sin(math.pi * t)
            pt = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, p0[2] + (p1[2] - p0[2]) * t - sag)
            if prev is not None:
                b.seg("fest_wire", M["black"], prev, pt, 1.6)
                count("fest_wire")
            prev = pt
        dist = math.sqrt((p1[0] - p0[0]) ** 2 + (p1[1] - p0[1]) ** 2)
        nb = max(2, int(dist / 130.0))
        for i in range(nb):
            t = (i + 0.5) / nb
            sag = 42.0 * math.sin(math.pi * t)
            bx, by = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
            bz = p0[2] + (p1[2] - p0[2]) * t - sag
            b.sph("fest_bulb", M["glow"], bx, by, bz - 6, 3.2, 0.0)
            count("fest_bulb")
            b.seg("fest_drop", M["black"], (bx, by, bz), (bx, by, bz - 4), 0.8)
            count("fest_drop")


def build_gallery(b, M, shrub_mesh, gi, name, cx, cy, z, w, d, yaw, rng):
    """One gallery deck and everything on it. Returns the deck top z."""
    zt = build_deck(b, M, cx, cy, z, w, d, yaw)
    build_rail(b, M, cx, cy, zt, w, d, yaw)
    # Pavilion toward the north half, bar along the south, lounge east, sculptures in the gaps.
    pvx, pvy = local(cx, cy, yaw, 0, d / 2 - 560)
    build_pavilion(b, M, pvx, pvy, zt, yaw, rng)
    barx, bary = local(cx, cy, yaw, 0, -d / 2 + 420)
    build_bar(b, M, barx, bary, zt, yaw, name, rng)
    loux, louy = local(cx, cy, yaw, w / 2 - 620, -120)
    build_lounge(b, M, loux, louy, zt, yaw, rng)
    # Five sculpture plinths: deck corners (inside the rail) + one by the pavilion door.
    hw, hd = w / 2 - 320, d / 2 - 320
    corners = [(-hw, -hd), (hw, -hd), (-hw, hd), (hw, hd)]
    doorx, doory = local(cx, cy, yaw, 560, d / 2 - 560)
    plinths = [local(cx, cy, yaw, lx, ly) for (lx, ly) in corners] + [(doorx, doory)]
    for k, (px, py) in enumerate(plinths):
        b.box("plin", M["stone"], px - 45, px + 45, py - 45, py + 45, zt, zt + 110, yaw)
        count("plin")
        b.box("plin_cap", M["glow"], px - 45, px + 45, py - 45, py + 45, zt + 110, zt + 114, yaw)
        count("plin_cap")
        b.box("plin_base", M["deck_dark"], px - 55, px + 55, py - 55, py + 55, zt, zt + 6, yaw)
        count("plin_base")
        kind = (gi + k) % 5
        if kind == 0:
            for (dyaw, dz, ss) in ((12.0, 0.0, 64.0), (-9.0, 62.0, 52.0), (18.0, 112.0, 40.0)):
                t = xform(px, py, zt + 114 + dz + ss / 2, (yaw + dyaw) % 360.0, ss / 100.0, ss / 100.0, ss / 100.0)
                b.q.setdefault(("sculp_stack", CUBE, M["pale"]), (M["pale"], []))[1].append(t)
                count("sculp_stack")
        elif kind == 1:
            b.cyl("sculp_col", M["black"], px, py, zt + 114, zt + 260, 16.0, yaw)
            count("sculp_col")
            b.sph("sculp_orb", M["pale"], px, py, zt + 300, 42.0, yaw)
            count("sculp_orb")
        elif kind == 2:
            b.box("sculp_foot", M["black"], px - 40, px + 40, py - 12, py + 12, zt + 114, zt + 124, yaw)
            count("sculp_foot")
            for dyaw in (24.0, -24.0):
                t = xform(px, py, zt + 210, (yaw + dyaw) % 360.0, 2.4, 0.14, 0.14)
                b.q.setdefault(("sculp_bar", CUBE, M["pale"]), (M["pale"], []))[1].append(t)
                count("sculp_bar")
        elif kind == 3:
            b.box("sculp_slab", M["concrete"], px - 10, px + 10, py - 55, py + 55, zt + 114, zt + 330, yaw)
            count("sculp_slab")
            b.box("sculp_cross", M["black"], px - 55, px + 55, py - 8, py + 8, zt + 250, zt + 264, yaw)
            count("sculp_cross")
        else:
            b.cyl("sculp_twin", M["pale"], px - 22, py, zt + 114, zt + 250, 13.0, yaw)
            count("sculp_twin")
            b.cyl("sculp_twin", M["black"], px + 22, py, zt + 114, zt + 250, 13.0, yaw)
            count("sculp_twin")
            b.cyl("sculp_disc", M["pale"], px, py, zt + 250, zt + 262, 48.0, yaw)
            count("sculp_disc")
    # Planters with shrubs flanking the pavilion and the lounge.
    for (lx, ly) in ((-760, d / 2 - 560), (760, d / 2 - 560), (w / 2 - 620 - 330, -120 + 280),
                     (w / 2 - 620 + 330, -120 - 280)):
        px, py = local(cx, cy, yaw, lx, ly)
        b.box("planter", M["deck_dark"], px - 90, px + 90, py - 45, py + 45, zt, zt + 55, yaw)
        count("planter")
        b.box("planter_soil", M["deck_dark"], px - 82, px + 82, py - 37, py + 37, zt + 48, zt + 53, yaw)
        count("planter_soil")
        if shrub_mesh is not None:
            for ox in (-45.0, 45.0):
                ox2, oy2 = local(px, py, yaw, ox, 0)
                b.put("shrub", shrub_mesh, None, ox2, oy2, zt + 53, rng.uniform(0.0, 360.0),
                      rng.uniform(0.8, 1.1))
                count("shrub")
    # Festoon rectangle over the middle strip between the bar stools and the pavilion.
    band_lo, band_hi = -d / 2 + 640, d / 2 - 980
    if band_hi - band_lo >= 240.0:
        build_festoon(b, M, cx, cy, zt, yaw, -w / 2 + 120, w / 2 - 120, band_lo, band_hi)
    else:
        log(f"  gallery '{name}': no festoon (middle strip only {band_hi - band_lo:.0f} cm deep)")
    # Two low warm lights: pavilion interior and over the bar stools.
    point_light(f"g{gi}_pav", pvx, pvy, zt + 250, 60, 1400)
    stx, sty = local(cx, cy, yaw, 0, -d / 2 + 560)
    point_light(f"g{gi}_bar", stx, sty, zt + 280, 50, 1200)
    return zt


# ------------------------------------------------------------------ run
def run():
    unreal.SystemLibrary.execute_console_command(None, "DisableAllScreenMessages")
    M = {}
    for key, path in MATS.items():
        m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
        if m is None:
            raise RuntimeError(f"required material missing on this branch: {path}")
        M[key] = m
    log(f"materials: {len(M)} existing project materials reused, none built")
    shrub_mesh = None
    if unreal.EditorAssetLibrary.does_asset_exist(SHRUB):
        shrub_mesh = unreal.load_asset(SHRUB)
        log(f"shrub mesh: {SHRUB}")
    else:
        log(f"{SHRUB} not found: planters get soil only")

    gone = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in gone:
        ea.destroy_actor(a)
    log(f"removed {len(gone)} old {P}* actors")

    clear = CC.Clearance(own_prefix=P, log=log)
    _IGN[:] = hidden_actors()
    log(f"roof traces look through {len(_IGN)} hidden actors (and HLOD stand-ins)")
    for box, label in clear.boxes:
        who = label[1] if isinstance(label, tuple) else label
        if box is not None and isinstance(who, str) and who.startswith(DRESSED_PREFIXES):
            DressedBox.append((box, who))
    log(f"dressed-roof keep-out: {len(DressedBox)} pieces from hangout/amenity/night/paradise/rooftop jobs")

    planes = scan(clear)
    if not planes:
        log("no Arts roofs validate: nothing built")
        return

    b = Batch()
    built = []
    for plane in planes:
        if len(built) >= MAX_GALLERIES:
            break
        if any(math.hypot((plane["x0"] + plane["x1"]) / 2 - q[0], (plane["y0"] + plane["y1"]) / 2 - q[1]) < MIN_SEP
               for q in built):
            log(f"skip roof plane {plane['label']}: within {MIN_SEP / 100:.0f} m of a gallery already placed")
            continue
        spot = None
        sw, sd, syaw = SIZES[0][0], SIZES[0][1], 0.0
        for (w, d) in SIZES:
            for yaw in (0.0, 90.0):
                spot = validate(clear, plane, w, d, yaw)
                if spot is not None:
                    sw, sd, syaw = w, d, yaw
                    break
            if spot is not None:
                break
        if spot is None:
            log(f"skip roof plane {plane['label']}: no {SIZES[-1][0] / 100:.0f}x{SIZES[-1][1] / 100:.0f} m+ "
                f"clear deck fits")
            SKIPPED[0] += 1
            continue
        cx, cy, z = spot
        rng = random.Random(SEED + len(built) * 977 + int(round(cx)) + int(round(cy)))
        zt = build_gallery(b, M, shrub_mesh, len(built), NAMES[len(built) % len(NAMES)], cx, cy, z, sw, sd, syaw, rng)
        built.append((cx, cy))
        log(f"gallery {len(built)}: '{NAMES[(len(built) - 1) % len(NAMES)]}' on {plane['label']} roof at "
            f"({cx:.0f},{cy:.0f}) z {z:.0f} (deck top {zt:.0f}), {sw / 100:.0f}x{sd / 100:.0f} m, yaw {syaw:.0f}")

    b.flush()
    log("placed counts: " + (", ".join(f"{k} {v}" for k, v in sorted(placed.items())) or "nothing"))
    log(f"galleries built: {len(built)} (target up to {MAX_GALLERIES} on Arts District roofs)")
    log(f"skipped {SKIPPED[0]} roofs/spots that were not clear or not validated; "
        f"clearance skipped {clear.skipped} spot checks")


try:
    run()
except Exception as e:  # noqa: BLE001
    log(f"FAILED: {e}\n{traceback.format_exc()[-1800:]}")
try:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w", encoding="utf-8") as _f:
        _f.write("\n".join(L))
except Exception:  # noqa: BLE001
    pass
