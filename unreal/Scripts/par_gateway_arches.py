"""par_gateway_arches (SWARM.md job 375): lit landmark gateway arches at district entrances.

SWARM.md job table, row 375, word for word:
"A lit landmark gateway arch or sign where each main avenue enters a district, with the district's invented name"

SWARM.md, "Paradise hangouts (369-375, Dec 13): add-only", word for word (the part that binds this job):
"More of Ryan's utopia rule ("Dubai + Vegas + Miami + bougie Chicago + Rodeo Drive + Hawaii paradise ... loaded with
places to hang out"), in new places only. Additions only, your own prefix and folder, `city_clear.Clearance` before
every piece, stand on `clear.ground(x, y)` (on the water's surface for 371-372), invented names, no people, no real
brands, no browns on furniture. Never build on Ryan's tower or inside another job's footprint; skip and log instead.
... 375 reads the avenues from `outskirts_plan.py`."

What it builds (label prefix pgax_, folder City/Paradise/Gateways, engine shapes and existing materials only):
- One principal gateway per district on the outskirts grid (outskirts_plan.DISTRICTS: rings 1-3, 19 districts) plus
  the Business District on the AXIS at the Paseo: 20 gateways attempted.
- Avenue and cross-street centrelines are read from city_plan.AVENUES / CROSS_STREETS as carried out in
  outskirts_plan.NEW_AVENUES, NEW_CROSS_STREETS, RING2_AVENUES, RING2_CROSS_STREETS, RING3_AVENUES and
  RING3_CROSS_STREETS. A gateway whose centre is not in those lists is skipped and logged, never guessed.
  District names are district_plan.DISTRICTS names (invented, no real brands).
- Each gateway: two pylons on the sidewalks (centres 13.5 m either side of the centreline, inside the 5 m sidewalk,
  clear of the carriageway and its lamps), reached by a twin-rib curved steel arch (segmented tube, joints closed),
  a hanging fascia panel with the district name in lit letters on both faces, emissive edge bars and one shadowless
  point light under the arch. The fascia underside is 6.7 m over the street: buses and trucks pass under, nothing
  stands in a lane.
- Each spot is searched at run time just inside the district boundary (6 m to 77 m along the block face): both
  pylon footprints must stand on traced ground that is level enough, and Clearance must pass both pylons and the
  overhead arch box before anything is queued; all three boxes are claimed only after all three checks pass.
  No clear paired spot: the gateway is skipped and logged. Tram roads are not used (the overhead check would
  reject the guideway in any case, and no gateway here spans one).
- The Neon District, the Marina and the River Walk are not on outskirts_plan avenues (their streets are the bayx_
  pad grids and RW_SITE), so 375 builds no gateway for them; they are not guessed at here.
- Safe to re-run: destroys only pgax_ actors first, then rebuilds. Removes: nothing. Hides nothing.

Run in the live editor (PC session only):
    py "Scripts/par_gateway_arches.py"
Log: par_gateway_arches.txt next to this script.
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
import outskirts_plan as OP  # noqa: E402

ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

P = "pgax_"
FOLDER = "City/Paradise/Gateways"
CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"

MAT_PATHS = {
    "white": "/Game/City/Plazas/M_PLZ_White",
    "stone": "/Game/City/Plazas/M_PLZ_Stone",
    "stonedark": "/Game/City/Plazas/M_PLZ_StoneDark",
    "steel": "/Game/City/Plazas/M_PLZ_Steel",
    "dark": "/Game/City/Plazas/M_PLZ_DarkMetal",
    "panel": "/Game/City/Signage/M_SGN_Charcoal",
    "glowwarm": "/Game/City/Signage/M_SGN_GlowWarm",
    "glowcool": "/Game/City/Signage/M_SGN_GlowCool",
    "glowgreen": "/Game/City/Signage/M_SGN_GlowGreen",
    "neonpink": "/Game/City/Storefronts/M_SF_NeonPink",
    "neoncyan": "/Game/City/Storefronts/M_SF_NeonCyan",
    "neonamber": "/Game/City/Storefronts/M_SF_NeonAmber",
}

# Accent by district mood: (material key, TextRender colour). Whites/greys/metal carry the structure; the accent
# is only the emissive strips and the lettering colour. No browns anywhere.
ACCENTS = {
    "warm": ("glowwarm", (255, 214, 160)),
    "cool": ("glowcool", (190, 220, 255)),
    "green": ("glowgreen", (170, 255, 190)),
    "amber": ("neonamber", (255, 180, 90)),
    "pink": ("neonpink", (255, 150, 210)),
    "cyan": ("neoncyan", (140, 230, 255)),
}

# (tag, district_plan key, sign words, kind, street centre, boundary along, travel yaw, search reach, accent)
# kind "ave": the road runs along y, centre is its x, boundary is the y where the district starts, yaw 90 = northbound
# into the district, 270 = southbound. kind "cross": the road runs along x, centre is its y, boundary is the x where
# the district's column starts, yaw 180 = westbound into the district. Search reach is how far into the district
# (past the boundary, along the block face) a paired pylon spot may be.
GATEWAYS = [
    ("business", "business", "BUSINESS DISTRICT", "cross", 0.0, -7330.0, 180.0, 5200.0, "warm"),
    ("uptown", "uptown", "UPTOWN", "ave", -29830.0, 25500.0, 90.0, 7700.0, "warm"),
    ("strip", "strip", "THE STRIP", "ave", -29830.0, -37500.0, 270.0, 7700.0, "pink"),
    ("arts", "arts", "ARTS DISTRICT", "cross", 0.0, -55330.0, 180.0, 5200.0, "cool"),
    ("northwest", "northwest", "NORTHWEST", "ave", -65830.0, 25500.0, 90.0, 7700.0, "cool"),
    ("neighborhoods", "neighborhoods", "NEIGHBORHOODS", "ave", -65830.0, -37500.0, 270.0, 7700.0, "warm"),
    ("oldtown", "oldtown", "OLD TOWN", "ave", -29830.0, -73500.0, 270.0, 7700.0, "amber"),
    ("sports", "sports", "SPORTS QUARTER", "ave", -65830.0, -73500.0, 270.0, 7700.0, "cool"),
    ("gardens", "gardens", "GARDEN DISTRICT", "cross", -12000.0, -91330.0, 180.0, 7700.0, "green"),
    ("techpark", "techpark", "TECH PARK", "cross", 12000.0, -91330.0, 180.0, 7700.0, "cyan"),
    ("hillside", "hillside", "HILLSIDE", "ave", -65830.0, 61500.0, 90.0, 7700.0, "warm"),
    ("wellness", "wellness", "WELLNESS QUARTER", "ave", -29830.0, 61500.0, 90.0, 7700.0, "green"),
    ("lakeside", "lakeside", "LAKESIDE", "ave", -29830.0, 85500.0, 90.0, 7700.0, "cool"),
    ("campus", "campus", "CAMPUS", "ave", -65830.0, 85500.0, 90.0, 7700.0, "amber"),
    ("estates", "estates", "ESTATES", "ave", -101830.0, 85500.0, 90.0, 7700.0, "warm"),
    ("fashion", "fashion", "FASHION ROW", "cross", 24000.0, -115330.0, 180.0, 7700.0, "pink"),
    ("market", "market", "NIGHT MARKET", "cross", -12000.0, -115330.0, 180.0, 7700.0, "amber"),
    ("music", "music", "MUSIC ROW", "cross", -48000.0, -115330.0, 180.0, 7700.0, "cool"),
    ("cinema", "cinema", "CINEMA QUARTER", "ave", -29830.0, -97500.0, 270.0, 7700.0, "amber"),
    ("resort", "resort", "LAGOON RESORT", "ave", -65830.0, -97500.0, 270.0, 7700.0, "cyan"),
]

PYLON_OFF = 1350.0     # pylon centre each side of the centreline: back of the 5 m sidewalk (1.5 m from the block
                       # line, clear of the lamp line at 10.65 m and the tree line, leaving a 2 m walking lane)
SPAN_A = 1350.0        # arch half-span (pylon centre to centre)
RISE = 380.0           # arch rise over the spring line
SPRING = 680.0         # arch spring line height over the frame origin (the higher pylon's ground)
TUBE_R = 30.0          # arch rib tube radius
RIB_DX = 110.0         # twin ribs this far either side of the centreline
PANEL_W = 2100.0
PANEL_H = 200.0
PANEL_C = 790.0        # fascia centre: panel bottom 690, bottom rail to 676, top rail to 904
PANEL_TOP = PANEL_C + PANEL_H / 2.0
PANEL_BOT = PANEL_C - PANEL_H / 2.0
HANG_LY = (-950.0, -650.0, -325.0, 0.0, 325.0, 650.0, 950.0)
SPACER_LY = (-800.0, 0.0, 800.0)   # where the ribs run parallel; they converge into the pylons past |ly| 900

SEARCH_FROM = 600.0    # first candidate this far past the boundary (clear of the junction mouth)
SEARCH_STEP = 250.0
FLAT_TOL = 260.0       # ground under one gateway (both plinths) must be this level, cm
SAMPLE_OFF = 100.0     # plinth corner samples this far from each pylon centre
PYLON_BOX = 260.0      # clearance footprint per pylon (228 slab + margin handled by Clearance)
BEAM_BOX_LX = 340.0    # overhead clearance: arch depth plus tube, along the road
BEAM_BOX_LY = 2900.0   # overhead clearance: full span plus tube, across the road

L = []
counts = {}


def log(msg):
    L.append(str(msg))
    print(str(msg))


def bump(key, n=1):
    counts[key] = counts.get(key, 0) + n


def xform(x, y, z, yaw=0.0, pitch=0.0, roll=0.0, sx=1.0, sy=None, sz=None):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


def local_pt(cx, cy, yaw, lx, ly):
    r = math.radians(yaw)
    return cx + math.cos(r) * lx - math.sin(r) * ly, cy + math.sin(r) * lx + math.cos(r) * ly


def rect_bounds(cx, cy, w, d, yaw):
    """Axis-aligned (x0, x1, y0, y1) of a w (lx) by d (ly) rectangle centred at cx, cy turned yaw."""
    r = math.radians(yaw)
    hx = abs(math.cos(r)) * w / 2.0 + abs(math.sin(r)) * d / 2.0
    hy = abs(math.sin(r)) * w / 2.0 + abs(math.cos(r)) * d / 2.0
    return cx - hx, cx + hx, cy - hy, cy + hy


def fit_size(text, max_w, max_h):
    """A TextRender world size that keeps this line inside max_w x max_h (rough 0.62 em per character)."""
    return max(4.0, min(max_h, max_w / (0.62 * max(1, len(text)))))


_sds = [None]
MAT = {}


def ism_actor(label, sm, mat, transforms, shadow=True):
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = ea.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    a.set_actor_label(P + label)   # labelled first: a failure below still leaves a pgax_ actor to clean up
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
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for m_ in comp.get_materials():  # flag ISM use on the base material, or Map Check warns it is missing
        if m_ is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(
                m_.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    return a


class Batch:
    """Instances queued by (part, material key): one ISM actor per queue across the whole job."""

    def __init__(self):
        self.q = {}
        self.texts = []
        self.lights = []

    def _add(self, part, mk, mesh, t, shadow=True):
        if mk not in MAT:
            raise KeyError("material key %r is not loaded" % (mk,))
        e = self.q.setdefault((part, mk), [mesh, [], shadow])
        if e[0] != mesh or e[2] != shadow:
            raise ValueError("part %s/%s mixes meshes or shadow flags" % (part, mk))
        e[1].append(t)
        bump("instances")
        bump("instances_" + part)

    def box(self, part, mk, x, y, z, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, shadow=True):
        if min(sx, sy, sz) < 0.5:
            return
        self._add(part, mk, CUBE,
                  xform(x, y, z, yaw=yaw, pitch=pitch, roll=roll, sx=sx / 100.0, sy=sy / 100.0, sz=sz / 100.0),
                  shadow)

    def seg(self, part, mk, p0, p1, r, shadow=True):
        """A z-up tube mesh stretched from p0 (bottom) to p1 (top), in world points."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6 or r < 0.01:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._add(part, mk, CYL,
                  xform((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, (p0[2] + p1[2]) / 2.0,
                        yaw=yaw, pitch=pitch, sx=r / 50.0, sy=r / 50.0, sz=ln / 100.0),
                  shadow)

    def text(self, label, text, x, y, z, yaw, size, rgb):
        self.texts.append((label, text, x, y, z, yaw, size, rgb))

    def light(self, label, x, y, z, intensity, radius, rgb):
        self.lights.append((label, x, y, z, intensity, radius, rgb))

    def merge(self, other):
        """Take another batch's queues (a gateway built aside, merged only once its builder succeeded)."""
        for key, (mesh, ts, shadow) in other.q.items():
            e = self.q.setdefault(key, [mesh, [], shadow])
            if e[0] != mesh or e[2] != shadow:
                raise ValueError("merge mixes mesh or shadow flags on %s/%s" % key)
            e[1].extend(ts)
        self.texts.extend(other.texts)
        self.lights.extend(other.lights)

    def flush(self):
        n = 0
        for (part, mk) in sorted(self.q):
            mesh, ts, shadow = self.q[(part, mk)]
            ism_actor("%s_%s" % (part, mk), mesh, MAT[mk], ts, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        for t in self.texts:
            text_now(*t)
        for li in self.lights:
            light_now(*li)
        log("instanced %d pieces in %d actors; %d signs; %d lights" % (n, k, len(self.texts), len(self.lights)))
        self.texts, self.lights = [], []
        return n


def text_now(label, text, x, y, z, yaw, size, rgb):
    """A lit TextRender sign (its own actor). yaw is the way the sign faces (its front is local +x)."""
    a = ea.spawn_actor_from_class(unreal.TextRenderActor, unreal.Vector(x, y, z),
                                  unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Signs")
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
    except Exception as ex:  # noqa: BLE001
        log("  text alignment not set for %s: %s" % (label, ex))
    bump("signs")


def light_now(label, x, y, z, intensity, radius, rgb):
    """A small warm point light, no shadows (Map Check: no shadows a light does not need)."""
    a = ea.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=rgb[0], g=rgb[1], b=rgb[2], a=255))
    c.set_editor_property("cast_shadows", False)
    bump("lights")


class Frame:
    """A local frame: lx along the road into the district, ly across it (left), lz up from oz."""

    def __init__(self, b, cx, cy, oz, yaw):
        self.b = b
        self.cx = cx
        self.cy = cy
        self.oz = oz
        self.yaw = yaw

    def world(self, lx, ly):
        return local_pt(self.cx, self.cy, self.yaw, lx, ly)

    def sub(self, lx, ly, yaw=0.0, z=0.0):
        x, y = self.world(lx, ly)
        return Frame(self.b, x, y, self.oz + z, self.yaw + yaw)

    def box(self, part, mk, lx, ly, z0, z1, sx, sy, shadow=True):
        x, y = self.world(lx, ly)
        self.b.box(part, mk, x, y, self.oz + (z0 + z1) / 2.0, sx, sy, z1 - z0, yaw=self.yaw, shadow=shadow)

    def seg(self, part, mk, p0, p1, r, ext=0.0, shadow=True):
        """Tube between local points (lx, ly, lz); ext grows both ends (local direction) so joints stay closed."""
        dlx, dly, dlz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dlx * dlx + dly * dly + dlz * dlz)
        if ln < 1e-6:
            return
        ux, uy, uz = dlx / ln, dly / ln, dlz / ln
        a = (p0[0] - ux * ext, p0[1] - uy * ext, p0[2] - uz * ext)
        b = (p1[0] + ux * ext, p1[1] + uy * ext, p1[2] + uz * ext)
        wa = self.world(a[0], a[1]) + (self.oz + a[2],)
        wb = self.world(b[0], b[1]) + (self.oz + b[2],)
        self.b.seg(part, mk, wa, wb, r, shadow)

    def text(self, label, text, lx, ly, lz, size, rgb, yaw_off=0.0):
        x, y = self.world(lx, ly)
        self.b.text(label, text, x, y, self.oz + lz, self.yaw + yaw_off, size, rgb)

    def light(self, label, lx, ly, lz, intensity, radius, rgb):
        x, y = self.world(lx, ly)
        self.b.light(label, x, y, self.oz + lz, intensity, radius, rgb)


# ------------------------------------------------------------------ the gateway itself
def arch_z(ly):
    """Arch tube centreline height at across-offset ly (ellipse, spring line at the pylons)."""
    q = max(0.0, 1.0 - (ly / SPAN_A) ** 2)
    return SPRING + RISE * math.sqrt(q)


def build_pylon(f, ly, base_rel, accent_mk):
    """One pylon in a sub-frame at its centre: buried plinth, stacked shaft with dark reveals, accent strips."""
    pf = f.sub(0.0, ly)
    pf.box("pylon_plinth", "stonedark", 0.0, 0.0, base_rel, 38.0, 210.0, 210.0)
    pf.box("pylon_plinth_top", "stone", 0.0, 0.0, 38.0, 52.0, 228.0, 228.0)
    for (sz0, sz1) in ((52.0, 268.0), (274.0, 484.0), (490.0, 688.0)):
        pf.box("pylon_shaft", "white", 0.0, 0.0, sz0, sz1, 124.0, 124.0)
    for (sz0, sz1) in ((268.0, 274.0), (484.0, 490.0)):
        pf.box("pylon_reveal", "dark", 0.0, 0.0, sz0, sz1, 130.0, 130.0)
    for px in (-58.0, 58.0):
        for py in (-58.0, 58.0):
            pf.box("pylon_corner", "dark", px, py, 52.0, 688.0, 14.0, 14.0)
    for sgn in (-1.0, 1.0):
        pf.box("pylon_glow", accent_mk, sgn * 64.0, 0.0, 120.0, 620.0, 12.0, 28.0, shadow=False)
    pf.box("pylon_cap", "dark", 0.0, 0.0, 688.0, 716.0, 152.0, 152.0)
    pf.box("pylon_captop", "steel", 0.0, 0.0, 716.0, 730.0, 124.0, 124.0)
    bump("pylons")


def rib_lx(ly, sgn):
    """Across-road offset of one arch rib at ly: parallel pair over the road, converging to the pylon centre
    at the spring line so each rib lands buried in its pylon cap instead of floating beside it."""
    a = abs(ly)
    if a <= 900.0:
        return sgn * RIB_DX
    if a >= SPAN_A:
        return 0.0
    return sgn * RIB_DX * (SPAN_A - a) / (SPAN_A - 900.0)


def build_gateway(f, tag, sign, accent_mk, rgb, base_rels):
    """Queue one whole gateway on frame f. All arch points are worked out before the first piece is queued."""
    n = 36
    pts = []
    for i in range(n + 1):
        theta = math.pi * i / n
        pts.append((SPAN_A * math.cos(theta), SPRING + RISE * math.sin(theta)))
    hangers = [(ly, arch_z(ly)) for ly in HANG_LY]
    spacers = [(ly, arch_z(ly)) for ly in SPACER_LY]

    build_pylon(f, PYLON_OFF, base_rels[0], accent_mk)
    build_pylon(f, -PYLON_OFF, base_rels[1], accent_mk)

    for sgn in (-1.0, 1.0):
        for i in range(len(pts) - 1):
            (ly0, z0), (ly1, z1) = pts[i], pts[i + 1]
            f.seg("arch_rib", "steel", (rib_lx(ly0, sgn), ly0, z0), (rib_lx(ly1, sgn), ly1, z1),
                  TUBE_R, ext=TUBE_R * 1.2)
    for (ly, z) in spacers:
        f.seg("arch_spacer", "dark", (rib_lx(ly, -1.0), ly, z), (rib_lx(ly, 1.0), ly, z), 15.0, ext=18.0)
    for (ly, z) in hangers:
        for sgn in (-1.0, 1.0):
            f.seg("arch_hanger", "dark", (rib_lx(ly, sgn), ly, z - 24.0),
                  (sgn * 10.0, ly, PANEL_TOP - 6.0), 12.0, ext=10.0)

    f.box("sign_panel", "panel", 0.0, 0.0, PANEL_BOT, PANEL_TOP, 26.0, PANEL_W)
    f.box("sign_rail", "dark", 0.0, 0.0, PANEL_TOP, PANEL_TOP + 14.0, 34.0, PANEL_W + 40.0)
    f.box("sign_rail", "dark", 0.0, 0.0, PANEL_BOT - 14.0, PANEL_BOT, 34.0, PANEL_W + 40.0)
    for lx in (-17.0, 17.0):
        f.box("sign_glow", accent_mk, lx, 0.0, PANEL_TOP - 22.0, PANEL_TOP - 10.0, 10.0, PANEL_W - 120.0,
              shadow=False)
        f.box("sign_glow", accent_mk, lx, 0.0, PANEL_BOT + 10.0, PANEL_BOT + 22.0, 10.0, PANEL_W - 120.0,
              shadow=False)

    size = fit_size(sign, PANEL_W - 160.0, 150.0)
    # Approach face (the -lx face, toward traffic entering the district): letters face back along -lx.
    # Exit face (+lx): letters face along +lx. Both stand in front of the glow edge bars, never inside the panel.
    f.text(tag + "_sign_in", sign, -24.0, 0.0, PANEL_C, size, rgb, yaw_off=180.0)
    f.text(tag + "_sign_out", sign, 24.0, 0.0, PANEL_C, size, rgb, yaw_off=0.0)
    f.light(tag + "_light", 0.0, 0.0, PANEL_BOT - 50.0, 160.0, 2600.0, rgb)
    bump("gateways")


# ------------------------------------------------------------------ spot search
def avenue_centres():
    xs = set()
    for rect in list(CP.AVENUES) + list(OP.NEW_AVENUES) + list(OP.RING2_AVENUES) + list(OP.RING3_AVENUES):
        xs.add((rect[0] + rect[1]) / 2.0)
    return xs


def cross_centres():
    ys = set()
    for rect in list(CP.CROSS_STREETS) + list(OP.NEW_CROSS_STREETS) + list(OP.RING2_CROSS_STREETS) \
            + list(OP.RING3_CROSS_STREETS):
        ys.add((rect[2] + rect[3]) / 2.0)
    return ys


def find_spot(clear, bt, kind, centre, boundary, yaw, s_max):
    """First spot past the boundary where both pylons stand on level traced ground and Clearance passes the two
    pylon boxes and the overhead arch box. Background (blocked_by) tests only; the caller re-checks with
    is_clear before claiming. Returns the spot dict, or {"reasons": tally} when no spot passed."""
    r = math.radians(yaw)
    dx, dy = round(math.cos(r)), round(math.sin(r))
    reasons = {}
    s = SEARCH_FROM
    while s <= s_max + 1.0:
        if kind == "ave":
            cx, cy = centre, boundary + dy * s
        else:
            cx, cy = boundary + dx * s, centre
        probe = Frame(bt, cx, cy, 0.0, yaw)
        samples = []
        per_pylon = []
        ok = True
        for ly in (PYLON_OFF, -PYLON_OFF):
            px, py = probe.world(0.0, ly)
            gz = clear.ground(px, py)
            pts = [gz] if gz is not None else []
            for (lx, ly2) in ((-SAMPLE_OFF, ly - SAMPLE_OFF), (-SAMPLE_OFF, ly + SAMPLE_OFF),
                              (SAMPLE_OFF, ly - SAMPLE_OFF), (SAMPLE_OFF, ly + SAMPLE_OFF)):
                wx, wy = probe.world(lx, ly2)
                z = clear.ground(wx, wy)
                if z is None:
                    ok = False
                    break
                pts.append(z)
            if not ok or gz is None:
                reasons["no ground at a pylon"] = reasons.get("no ground at a pylon", 0) + 1
                break
            per_pylon.append((px, py, min(pts)))
            samples.extend(pts)
        if not ok:
            s += SEARCH_STEP
            continue
        if max(samples) - min(samples) > FLAT_TOL:
            reasons["ground too sloped under the plinths"] = reasons.get("ground too sloped under the plinths", 0) + 1
            s += SEARCH_STEP
            continue
        oz = max(samples)
        boxes = []
        why = None
        for (px, py, pmin) in per_pylon:
            x0, x1, y0, y1 = rect_bounds(px, py, PYLON_BOX, PYLON_BOX, yaw)
            box = (x0, x1, y0, y1, pmin - 40.0, oz + 730.0)
            boxes.append(box)
            hit = clear.blocked_by(box[0], box[1], box[2], box[3], box[4], box[5])
            if hit is not None:
                why = hit
                break
        beam = None
        if why is None:
            bx0, bx1, by0, by1 = rect_bounds(cx, cy, BEAM_BOX_LX, BEAM_BOX_LY, yaw)
            beam = (bx0, bx1, by0, by1, oz + SPRING - 40.0, oz + SPRING + RISE + 80.0)
            hit = clear.blocked_by(beam[0], beam[1], beam[2], beam[3], beam[4], beam[5])
            if hit is not None:
                why = hit
        if why is not None:
            reasons[why] = reasons.get(why, 0) + 1
            s += SEARCH_STEP
            continue
        base_rels = [per_pylon[0][2] - 70.0 - oz, per_pylon[1][2] - 70.0 - oz]
        return {"cx": cx, "cy": cy, "oz": oz, "yaw": yaw, "boxes": boxes, "beam": beam,
                "base_rels": base_rels, "s": s}
    return {"reasons": reasons}


# ------------------------------------------------------------------ run
def run():
    aves = avenue_centres()
    crosses = cross_centres()
    log("avenue centrelines from outskirts_plan/city_plan: %s" % sorted(aves))
    log("cross-street centrelines: %s" % sorted(crosses))

    for key in sorted(MAT_PATHS):
        path = MAT_PATHS[key]
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            raise RuntimeError("missing material: %s (%s)" % (path, key))
    MAT.update({k: unreal.load_asset(v) for k, v in MAT_PATHS.items()})
    for mesh in (CUBE, CYL):
        if unreal.load_asset(mesh) is None:
            raise RuntimeError("missing engine mesh: %s" % mesh)
    log("materials and meshes checked (%d materials)" % len(MAT))

    prior = [a for a in ea.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        ea.destroy_actor(a)
    log("destroyed %d old %s actors (only %s actors are ever destroyed; nothing hidden)" % (len(prior), P, P))

    clear = CC.Clearance(own_prefix=P, log=log)
    bt = Batch()
    built = []
    skipped = []
    for (tag, dp_key, sign, kind, centre, boundary, yaw, s_max, accent) in GATEWAYS:
        if dp_key not in DP.DISTRICTS:
            log("skip %s: no district_plan entry %r" % (tag, dp_key))
            skipped.append(tag)
            continue
        known = aves if kind == "ave" else crosses
        if centre not in known:
            log("skip %s: %s centre %.0f is not in the outskirts_plan/city_plan street lists" % (tag, kind, centre))
            skipped.append(tag)
            continue
        accent_mk, rgb = ACCENTS[accent]
        spot = find_spot(clear, bt, kind, centre, boundary, yaw, s_max)
        if "boxes" not in spot:
            top = sorted(spot["reasons"].items(), key=lambda kv: -kv[1])[:3]
            log("skip %s (%s): no paired pylon spot past the boundary; blocked by %s"
                % (tag, DP.DISTRICTS[dp_key]["name"], top))
            skipped.append(tag)
            continue
        label = "pgax_" + tag
        all_clear = True
        for i, box in enumerate(spot["boxes"]):
            if not clear.is_clear(box[0], box[1], box[2], box[3], box[4], box[5],
                                  what="%s pylon %d" % (label, i)):
                all_clear = False
        beam = spot["beam"]
        if all_clear and not clear.is_clear(beam[0], beam[1], beam[2], beam[3], beam[4], beam[5],
                                            what="%s arch" % label):
            all_clear = False
        if not all_clear:
            log("skip %s: final is_clear failed (spot changed since the search)" % tag)
            skipped.append(tag)
            continue
        for box in spot["boxes"]:
            clear.claim(box[0], box[1], box[2], box[3], box[4], box[5])
        clear.claim(beam[0], beam[1], beam[2], beam[3], beam[4], beam[5])
        # Build into a side batch and merge only on success, so a failed builder never leaves half a gateway.
        local = Batch()
        try:
            f = Frame(local, spot["cx"], spot["cy"], spot["oz"], yaw)
            build_gateway(f, tag, sign, accent_mk, rgb, spot["base_rels"])
            bt.merge(local)
        except Exception:  # noqa: BLE001
            log("skip %s: builder failed, nothing queued for it:\n%s" % (tag, traceback.format_exc()[-1200:]))
            skipped.append(tag)
            continue
        built.append(tag)
        log("built %s '%s' at %.0f, %.0f (%.0f cm into %s, ground %.1f, yaw %.0f)"
            % (tag, sign, spot["cx"], spot["cy"], spot["s"], DP.DISTRICTS[dp_key]["name"], spot["oz"], yaw))

    n = bt.flush()
    log("gateways built %d of %d: %s" % (len(built), len(GATEWAYS), built))
    if skipped:
        log("gateways skipped %d: %s" % (len(skipped), skipped))
    log("instances: %d; counts: %s" % (n, dict(sorted(counts.items()))))
    log("nothing hidden, nothing moved, nothing removed except %s actors from the previous run" % P)
    if not built:
        log("WARNING: no gateway found clear ground; nothing was built (not forced)")


try:
    run()
except Exception:
    log("FATAL:\n" + traceback.format_exc())
    raise
finally:
    with open(os.path.splitext(os.path.abspath(__file__))[0] + ".txt", "w") as fh:
        fh.write("\n".join(L) + "\n")
