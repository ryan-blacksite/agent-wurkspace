"""fix_hills_access_east_of_neon: stone-stair access up the hills east of the Neon District.

SWARM.md row 1138, word for word:
"| 1138 | `fix_hills_access_east_of_neon` | Neon District hills (high). Where: the slope east of the Neon pad,
x 40000..52000, y -8000..24000 (lookouts, fire pits, hammock bars, villas). Wrong: the venues are scattered on
bare hillside with nothing joining them to the Neon District or to each other. Do: build stone stairs and
switchback paths with handrails and lamps from the pad's east edge near (40000, 2000) up to every venue, and a
small funicular-style stair plaza with a kiosk bar at the bottom. Done: every venue in the box can be reached on
a path from the Neon pad. Add-only, own prefix (RULES.md): never delete, move, hide or edit another job's
actors or materials; check each spot with `city_clear` and stand pieces on `clear.ground()`. | `fhaex_` |
`City/Fix/Hills/AccessEast` |  | open |"

What it builds (label prefix fhaex_, folder City/Fix/Hills/AccessEast; engine cube/cylinder/sphere meshes and
own materials created in that folder, no other assets):
1. A funicular-style stair plaza at the bottom, on the pad's east edge near (40000, 2000): a stone plaza slab
   tied into the pad, a kiosk bar (stone counter, back shelf with bottles, canopy on posts, stools, lit sign
   panel, planters, benches), a portal sign at the pad tie-in, warm point lights, and a short funicular track
   beside the first stair leg with a parked glass cabin at the plaza.
2. A main switchback stone stair climbing the hill from the plaza: east legs joined by diagonal climbing legs
   and landings (the switchbacks), stone treads following the traced ground, steel handrails on both sides
   (posts plus top and mid rails), stone kerb stones on the main run, and lamp posts with warm emissive heads
   (real shadowless point lights only every few lamps). A south branch off the first leg serves the southern
   venues. Where the stair must cross a low existing wall (the Neon pad's finished back edge), the treads step
   up and over it in stone blocks instead of cutting it.
3. A spur stair from the nearest point of the switchback spine to every venue found at run time inside the box
   (lookouts, villas, mansions, fire-pit / hammock-bar terraces and the like, discovered by scanning the level:
   man-made static-mesh actors in x 40000..52000, y -8000..24000, clustered into venues). Each spur follows the
   traced ground, has handrails, lamps and a landing at the venue end, so every venue in the box is reached on
   a path from the Neon pad. If the scan finds no venue, the full switchback spine is still built across the
   box and the emptiness is logged.

Rules this script keeps:
- Additions only. At the start it destroys only actors whose label starts with fhaex_, and nothing else. It
  never moves, hides, re-materials or deletes anything it did not make. Its "Removes" is nothing.
- Every piece stands on `clear.ground(x, y)` (never a guessed height) and every footprint passes
  `city_clear.Clearance.is_clear` before it is queued, then is claimed. Spots over water (no land) or blocked
  by a tall building are skipped and logged.
- Own prefix fhaex_ on every actor, own folder City/Fix/Hills/AccessEast, own materials M_Fhaex_* there.
  All work stays in the job's box (the plaza's tie-in apron may reach a few metres west of x 40000 onto the
  pad edge it joins from). No save, delete or shell calls. No people, no real brands; the kiosk sign is a lit
  panel with no brand lettering.

Run in the live editor (PC session only):
    py "Scripts/fix_hills_access_east_of_neon.py"
Log: fix_hills_access_east_of_neon.txt next to this script. Safe to re-run.
"""
import math
import os
import re
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import city_clear as CC  # noqa: E402

P = "fhaex_"
FOLDER = "City/Fix/Hills/AccessEast"
ASSETS = "/Game/City/Fix/Hills/AccessEast"
LOG_PATH = os.path.splitext(os.path.abspath(__file__)) + ".txt"

CUBE = "/Engine/BasicShapes/Cube"
CYL = "/Engine/BasicShapes/Cylinder"
SPHERE = "/Engine/BasicShapes/Sphere"

# The job's box (SWARM.md): the slope east of the Neon pad.
BOX = (40000.0, 52000.0, -8000.0, 24000.0)
ENTRY = (40200.0, 2000.0)          # pad east edge tie-in (job: near (40000, 2000))
LAND_MIN = -3746.0                 # above this counts as land (water surface is z -3750)
STEP = 300.0                       # tread spacing along a path (cm)
MAIN_W = 340.0                     # main switchback stair width
SPUR_W = 260.0                     # venue spur width
MAX_LIGHTS = 14
MAX_SPURS = 24

# Main switchback spine: east legs joined by diagonal climbing legs, from the plaza to the north-east high
# corner of the box; plus a south branch down to the southern venues.
SPINE = [(40400.0, 2000.0), (43400.0, 2000.0), (43900.0, 5400.0), (46700.0, 5400.0),
         (47200.0, 8900.0), (49900.0, 8900.0), (50400.0, 12400.0), (51100.0, 15900.0),
         (51100.0, 19900.0), (50500.0, 22500.0)]
SOUTH = [(43400.0, 2000.0), (43900.0, -1400.0), (46700.0, -1400.0), (47200.0, -4900.0),
         (49600.0, -6400.0)]

VENUE_WORDS = re.compile(r"villa|lookout|mansion|hotel|lounge|club|pavilion|terrace|kiosk|hammock|fire|"
                         r"house|pool|chmx_|phlx_|phvpx_|hilx_|hhlx_|amhlx_|phhtx_|pvntx_", re.IGNORECASE)
SMALL_WORDS = re.compile(r"lamp|bollard|lightpost|streetlight|signpost", re.IGNORECASE)

L = []
counts = {}
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary
MP = unreal.MaterialProperty
tools = unreal.AssetToolsHelpers.get_asset_tools()


def log(msg):
    L.append(str(msg))


def bump(key, n=1):
    counts[key] = counts.get(key, 0) + n


def xform(x, y, z, yaw=0.0, sx=1.0, sy=None, sz=None, pitch=0.0, roll=0.0):
    sy = sx if sy is None else sy
    sz = sx if sz is None else sz
    return unreal.Transform(unreal.Vector(x, y, z),
                            unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                            unreal.Vector(sx, sy, sz))


_sds = [None]


def ism_actor(label, sm, mat_list, transforms, shadow=True):
    """One actor carrying every instance of one mesh (an InstancedStaticMeshComponent)."""
    if isinstance(sm, str):
        sm = unreal.load_asset(sm)
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    if _sds[0] is None:
        _sds[0] = unreal.get_editor_subsystem(unreal.SubobjectDataSubsystem)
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
    comp.set_editor_property("cast_shadow", shadow)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    for _m in comp.get_materials():
        if _m is not None:
            mel.set_base_material_usage(_m.get_base_material(),
                                        unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    comp.set_mobility(unreal.ComponentMobility.STATIC)
    comp.add_instances(list(transforms), False, True)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER)
    return a


class Batch:
    """Queues instances by (mesh, material); each queue becomes one ISM actor (cl_ep_dirt_hill.py pattern)."""

    def __init__(self, name):
        self.name, self.q = name, {}

    def _key_add(self, key, sm, mat_list, t, shadow=True):
        self.q.setdefault(key, (sm, mat_list, [], shadow))[2].append(t)

    def box(self, mat, x, y, z, sx, sy, sz, yaw=0.0, shadow=True):
        """Cube centred at (x, y, z), full size sx by sy by sz (cm)."""
        self._key_add(("cube", mat.get_name()), CUBE, [mat],
                      xform(x, y, z, yaw, sx / 100.0, sy / 100.0, sz / 100.0), shadow)

    def cyl(self, mat, x, y, z, diam, h, yaw=0.0, shadow=True):
        """Cylinder (100 cm tall, 100 cm across at scale 1) centred at (x, y, z)."""
        self._key_add(("cyl", mat.get_name()), CYL, [mat],
                      xform(x, y, z, yaw, diam / 100.0, diam / 100.0, h / 100.0), shadow)

    def ell(self, mat, x, y, z, rx, ry, rz, yaw=0.0, shadow=True):
        self._key_add(("sph", mat.get_name()), SPHERE, [mat],
                      xform(x, y, z, yaw, rx / 50.0, ry / 50.0, rz / 50.0), shadow)

    def seg(self, key, mat, p0, p1, r):
        """A z-up cylinder stretched from p0 (bottom) to p1 (top)."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        ln = math.sqrt(dx * dx + dy * dy + dz * dz)
        if ln < 1e-6:
            return
        pitch = -math.degrees(math.acos(max(-1.0, min(1.0, dz / ln))))
        yaw = math.degrees(math.atan2(dy, dx))
        self._key_add(("seg", key, mat.get_name()), CYL, [mat],
                      xform((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2,
                            yaw, r / 50.0, r / 50.0, ln / 100.0, pitch=pitch))

    def flush(self):
        n = 0
        for key, (sm, mat, ts, shadow) in self.q.items():
            ml = mat if isinstance(mat, list) else [mat]
            ism_actor("%s_%s_%s" % (self.name, key[0], key[1]), sm, ml, ts, shadow)
            n += len(ts)
        k = len(self.q)
        self.q = {}
        log("%s: %d instances in %d actors" % (self.name, n, k))
        return n


# ------------------------------------------------------------------ own materials (this job's folder only)
M = {}


def make_mat(name, rgb, rough=0.6, metal=0.0, emit=None):
    path = "%s/%s" % (ASSETS, name)
    m = unreal.load_asset(path) if unreal.EditorAssetLibrary.does_asset_exist(path) else None
    if m is None:
        m = tools.create_asset(name, ASSETS, unreal.Material, unreal.MaterialFactoryNew())
    if m is None:
        raise RuntimeError("could not create material %s" % path)
    mel.delete_all_material_expressions(m)
    try:
        m.set_editor_property("used_with_instanced_static_meshes", True)
    except Exception as e:  # noqa: BLE001
        log("  note: %s used_with_instanced_static_meshes not set (%s)" % (name, e))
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
    specs = {
        "stone_pale": ("M_Fhaex_StonePale", (0.64, 0.62, 0.57), 0.75, 0.0, None),
        "stone_mid": ("M_Fhaex_StoneMid", (0.48, 0.47, 0.44), 0.80, 0.0, None),
        "stone_dark": ("M_Fhaex_StoneDark", (0.20, 0.20, 0.20), 0.55, 0.0, None),
        "steel": ("M_Fhaex_Steel", (0.55, 0.56, 0.57), 0.35, 1.0, None),
        "dark_metal": ("M_Fhaex_DarkMetal", (0.05, 0.05, 0.06), 0.45, 0.8, None),
        "warm_glow": ("M_Fhaex_WarmGlow", (1.00, 0.66, 0.32), 0.40, 0.0, 3.0),
        "sign_glow": ("M_Fhaex_SignGlow", (0.45, 0.95, 0.90), 0.40, 0.0, 2.2),
        "glass_dark": ("M_Fhaex_GlassDark", (0.10, 0.16, 0.19), 0.18, 0.2, None),
        "canvas": ("M_Fhaex_CanvasCream", (0.78, 0.71, 0.57), 0.85, 0.0, None),
        "leaf": ("M_Fhaex_Leaf", (0.16, 0.34, 0.14), 0.85, 0.0, None),
        "bottle": ("M_Fhaex_BottleGreen", (0.08, 0.26, 0.14), 0.20, 0.0, 0.3),
    }
    for key, (name, rgb, rough, metal, emit) in specs.items():
        M[key] = make_mat(name, rgb, rough, metal, emit)
    log("materials: %d own materials in %s" % (len(M), ASSETS))


# ------------------------------------------------------------------ helpers
def land(clear, x, y):
    """Traced ground at (x, y) if it is land, else None."""
    g = clear.ground(x, y)
    if g is None or g <= LAND_MIN:
        return None
    return g


def rot_aabb(cx, cy, yaw_deg, half_along, half_across):
    r = math.radians(yaw_deg)
    ux, uy = math.cos(r), math.sin(r)
    hx = abs(ux * half_along) + abs(uy * half_across)
    hy = abs(uy * half_along) + abs(ux * half_across)
    return (cx - hx, cx + hx, cy - hy, cy + hy)


def blocker_top(clear, q, margin):
    """Top z of the tallest other-job box overlapping q (own claims excluded), or None."""
    top = None
    for i in clear._hits(q, margin):
        b, who = clear.boxes[i]
        if b is None or "(this run)" in who:
            continue
        if top is None or b[5] > top:
            top = b[5]
    return top


def place_step(bt, clear, x, y, g, yaw, along, across, mat, what, margin=-90.0, step_over=True,
               own_ok=False, claim=True):
    """One stone tread/landing: top 20 cm over its traced ground g. If a low existing piece (a retaining
    wall top at most 450 cm over the ground) blocks it, the block steps up and over that piece instead of
    cutting it. Returns the placed top z, or None when skipped (logged).

    Treads are claimed one by one (the next tread's check uses margin -90 against the 54 cm designed
    overlap). Landings (own_ok) instead ignore this run's own claims -- a bend landing legitimately merges
    the tread ends of both legs -- and are not claimed, so the following leg's treads are not blocked."""
    top = g + 20.0
    q = rot_aabb(x, y, yaw, along / 2.0, across / 2.0) + (g - 25.0, top)
    if own_ok:
        blocked = any("(this run)" not in clear.boxes[i][1] and clear.boxes[i][0] is not None
                      for i in clear._hits(q, 0.0))
        ok = not blocked
        if not ok:
            log("skip %s: blocked by another job's piece" % what)
            bump("skip_blocked")
    else:
        ok = clear.is_clear(q[0], q[1], q[2], q[3], q[4], q[5], margin=margin, what=what)
    if not ok:
        btop = blocker_top(clear, q, margin if not own_ok else 0.0) if step_over else None
        if btop is None or btop + 20.0 <= top or btop + 20.0 > g + 450.0:
            return None
        top = btop + 20.0
        log("stepping over existing piece at %s (top %.0f over ground %.0f)" % (what, top - 20.0, g))
    thick = top - (g - 60.0)
    bt.box(mat, x, y, top - thick / 2.0, along + 6.0, across, thick, yaw)
    bump("treads")
    if claim:
        clear.claim(q[0], q[1], q[2], q[3], g - 60.0, top)
    return top


def point_light(label, x, y, z, intensity=900.0, radius=2600.0):
    if counts.get("lights", 0) >= MAX_LIGHTS:
        return
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    c = a.point_light_component
    try:
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    except Exception:  # noqa: BLE001
        pass
    c.set_editor_property("intensity", float(intensity))
    c.set_editor_property("attenuation_radius", float(radius))
    c.set_editor_property("light_color", unreal.Color(r=255, g=176, b=96, a=255))
    c.set_editor_property("cast_shadows", False)
    a.set_actor_label(P + label)
    a.set_folder_path(FOLDER + "/Lights")
    bump("lights")


def build_path(clear, bt, pts, width, name, kerb=False):
    """Stone stair along a polyline: treads on traced ground, landings at the bends, handrail posts and rails
    on both sides, kerb stones (main run only), lamps every sixth tread. Returns the sample list
    [(x, y, top, yaw)] of placed treads (for spur anchoring)."""
    samples = []
    lamp_n = [0]

    def lamp_at(x, y, g, top, yaw, side):
        lamp_n[0] += 1
        r = math.radians(yaw)
        px = x - math.sin(r) * side * (width / 2.0 + 95.0)
        py = y + math.cos(r) * side * (width / 2.0 + 95.0)
        pg = land(clear, px, py)
        if pg is None:
            return
        if not clear.is_clear(px - 30, px + 30, py - 30, py + 30, pg - 20, pg + 360, margin=0.0,
                              what="%s lamp" % name):
            return
        bt.seg("lamp_post", M["dark_metal"], (px, py, pg - 20), (px, py, top + 330), 7.0)
        bt.box(M["warm_glow"], px, py, top + 345, 42, 42, 22, yaw, shadow=False)
        bump("lamps")
        if lamp_n[0] % 3 == 1:
            point_light("lamp_%s_%d" % (name, lamp_n[0]), px, py, top + 330)
        clear.claim(px - 30, px + 30, py - 30, py + 30, pg - 20, pg + 360)

    for si in range(len(pts) - 1):
        x0, y0 = pts[si]
        x1, y1 = pts[si + 1]
        dx, dy = x1 - x0, y1 - y0
        run = math.hypot(dx, dy)
        if run < 1.0:
            continue
        yaw = math.degrees(math.atan2(dy, dx))
        ux, uy = dx / run, dy / run
        seg_samples = []
        # landing at the bend (start of every segment after the first, plus the final point at the end)
        if si > 0:
            g = land(clear, x0, y0)
            if g is not None:
                t = place_step(bt, clear, x0, y0, g, yaw, 560.0, 560.0, M["stone_mid"],
                               "%s landing (%.0f, %.0f)" % (name, x0, y0), own_ok=True, claim=False)
                if t is not None:
                    seg_samples.append((x0, y0, t, yaw))
        n = max(1, int(round(run / STEP)))
        step_len = run / n
        for i in range(n):
            d = (i + 0.5) * step_len
            px, py = x0 + ux * d, y0 + uy * d
            g = land(clear, px, py)
            if g is None:
                bump("skip_water")
                continue
            mat = M["stone_mid"] if (i % 3 == 2) else M["stone_pale"]
            t = place_step(bt, clear, px, py, g, yaw, step_len + 54.0, width, mat,
                           "%s tread (%.0f, %.0f)" % (name, px, py))
            if t is not None:
                seg_samples.append((px, py, t, yaw, g))
        # handrails, kerbs, lamps on this segment's samples (treads were claimed one by one in
        # place_step, so these checks see the real tread boxes, not a whole-segment claim)
        r = math.radians(yaw)
        nx, ny = -math.sin(r), math.cos(r)     # left normal
        prev = {1: None, -1: None}
        for idx, s in enumerate(seg_samples):
            sx, sy, stop = s[0], s[1], s[2]
            sg = s[4] if len(s) > 4 else land(clear, sx, sy)
            if sg is None:
                sg = stop - 20.0
            for side in (1, -1):
                px = sx + nx * side * (width / 2.0 + 42.0)
                py = sy + ny * side * (width / 2.0 + 42.0)
                pg = land(clear, px, py)
                ptop = None
                if pg is not None and clear.is_clear(px - 16, px + 16, py - 16, py + 16,
                                                     pg - 30, stop + 112, margin=0.0,
                                                     what="%s rail post" % name):
                    bt.seg("rail_post", M["dark_metal"], (px, py, pg - 30), (px, py, stop + 105), 6.0)
                    bump("rail_posts")
                    ptop = (px, py, stop + 105)
                    clear.claim(px - 16, px + 16, py - 16, py + 16, pg - 30, stop + 112)
                else:
                    ptop = (px, py, stop + 105)   # rail still bridges a skipped post
                if prev[side] is not None:
                    a = prev[side]
                    bt.seg("rail_top", M["steel"], (a[0], a[1], a[2]), (ptop[0], ptop[1], ptop[2]), 5.0)
                    bt.seg("rail_mid", M["steel"],
                           (a[0], a[1], a[2] - 50.0), (ptop[0], ptop[1], ptop[2] - 50.0), 3.5)
                    bump("rails")
                prev[side] = ptop
                if kerb and side == -1:
                    kx = sx + nx * side * (width / 2.0 + 18.0)
                    ky = sy + ny * side * (width / 2.0 + 18.0)
                    kg = land(clear, kx, ky)
                    if kg is not None and clear.is_clear(kx - 40, kx + 40, ky - 40, ky + 40,
                                                         kg - 20, stop + 14, margin=-60.0,
                                                         what="%s kerb" % name):
                        bt.box(M["stone_dark"], kx, ky, (kg - 20 + stop + 14) / 2.0,
                               STEP - 30.0, 36.0, stop + 14 - (kg - 20), yaw)
                        bump("kerbs")
            if idx % 6 == 3:
                lamp_at(sx, sy, sg, stop, yaw, 1 if (idx // 6) % 2 == 0 else -1)
        samples.extend((s[0], s[1], s[2], s[3]) for s in seg_samples)
    return samples


# ------------------------------------------------------------------ venue discovery
def find_venues():
    """Cluster man-made static-mesh actors inside the job box into venues. Returns [(anchor_x, anchor_y,
    [labels])] sorted by distance from the pad entry. ISM instances are read where their component bounds
    overlap the box, so instanced venue pieces (the city's usual build style) are found too."""
    x0, x1, y0, y1 = BOX
    pts = []   # (x, y, label)
    for a in eas.get_all_level_actors():
        label = a.get_actor_label()
        if label.startswith(P) or "HLOD" in label or "sky" in label.lower():
            continue
        if CC.is_vegetation(label, "", "") or SMALL_WORDS.search(label):
            continue
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if not c.is_visible():
                continue
            sm = c.static_mesh
            if sm is None:
                continue
            if CC.is_vegetation(label, sm.get_name(), c.get_name()):
                continue
            o, e = unreal.SystemLibrary.get_component_bounds(c)[:2]
            if o.x + e.x < x0 or o.x - e.x > x1 or o.y + e.y < y0 or o.y - e.y > y1:
                continue
            if 2 * e.x > 20000.0 and 2 * e.y > 20000.0:
                continue    # terrain-sized: ground, not a venue
            if isinstance(c, unreal.InstancedStaticMeshComponent):
                for i in range(c.get_instance_count()):
                    t = c.get_instance_transform(i, True)
                    px, py = t.translation.x, t.translation.y
                    if x0 <= px <= x1 and y0 <= py <= y1:
                        pts.append((px, py, label))
            else:
                px = min(max(o.x, x0), x1)
                py = min(max(o.y, y0), y1)
                if x0 - 400 <= px <= x1 + 400 and y0 - 400 <= py <= y1 + 400:
                    pts.append((px, py, label))
    log("venue scan: %d candidate points in the box" % len(pts))
    # cluster on a 15 m grid, 8-neighbour merge
    cell = 1500.0
    grid = {}
    for (px, py, label) in pts:
        grid.setdefault((int(math.floor(px / cell)), int(math.floor(py / cell))), []).append((px, py, label))
    seen = set()
    venues = []
    for key in list(grid.keys()):
        if key in seen:
            continue
        stack, cells = [key], []
        seen.add(key)
        while stack:
            ck = stack.pop()
            cells.append(ck)
            for ddx in (-1, 0, 1):
                for ddy in (-1, 0, 1):
                    nk = (ck[0] + ddx, ck[1] + ddy)
                    if nk in grid and nk not in seen:
                        seen.add(nk)
                        stack.append(nk)
        members = [m for ck in cells for m in grid[ck]]
        labels = sorted({m[2] for m in members})
        if len(members) < 3:
            continue
        if not any(VENUE_WORDS.search(lb) for lb in labels):
            continue
        anchor = min(members, key=lambda m: (m[0] - ENTRY[0]) ** 2 + (m[1] - ENTRY[1]) ** 2)
        venues.append((anchor[0], anchor[1], labels, len(members)))
    venues.sort(key=lambda v: (v[0] - ENTRY[0]) ** 2 + (v[1] - ENTRY[1]) ** 2)
    for v in venues:
        log("venue at (%.0f, %.0f): %d pieces, e.g. %s" % (v[0], v[1], v[3], ", ".join(v[2][:3])))
    return venues[:MAX_SPURS]


# ------------------------------------------------------------------ plaza + kiosk
def build_plaza(clear, bt):
    """The funicular-style stair plaza at the bottom, with its kiosk bar. Returns the plaza top z or None."""
    cands = [(40900.0, 2000.0, 1700.0, 2100.0), (40700.0, 2000.0, 1500.0, 1900.0),
             (40500.0, 2000.0, 1300.0, 1700.0), (40350.0, 2000.0, 1100.0, 1500.0)]
    chosen = None
    for (cx, cy, w, d) in cands:
        gs = []
        ok = True
        for (gx, gy) in [(cx - w / 2, cy - d / 2), (cx + w / 2, cy - d / 2),
                         (cx - w / 2, cy + d / 2), (cx + w / 2, cy + d / 2), (cx, cy)]:
            g = land(clear, gx, gy)
            if g is None:
                ok = False
                break
            gs.append(g)
        if not ok:
            continue
        top = max(gs) + 25.0
        base = min(gs) - 320.0
        if clear.is_clear(cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, base, top + 30.0, margin=0.0,
                          what="stair plaza"):
            chosen = (cx, cy, w, d, top, base)
            break
        log("plaza candidate at (%.0f, %.0f) %.0fx%.0f blocked" % (cx, cy, w, d))
    if chosen is None:
        log("ERROR: no clear plaza spot at the pad edge; plaza and kiosk skipped this run")
        return None
    cx, cy, w, d, top, base = chosen
    bt.box(M["stone_pale"], cx, cy, (base + top) / 2.0, w, d, top - base)
    bt.box(M["stone_mid"], cx, cy - d / 2 + 60, top - 8, w - 120, 40, 16)   # south edge band
    clear.claim(cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, base, top + 30.0)
    bump("plaza")
    log("plaza at (%.0f, %.0f) %.0fx%.0f, top %.0f" % (cx, cy, w, d, top))

    # ---- kiosk bar on the east side of the plaza, counter facing the pad arrivals (west)
    kx, ky = cx + w / 2 - 420.0, cy
    if clear.is_clear(kx - 260, kx + 420, ky - 620, ky + 620, top, top + 360, margin=0.0, what="kiosk bar"):
        bt.box(M["stone_mid"], kx, ky, top + 55, 200, 940, 110)                    # counter body
        bt.box(M["stone_dark"], kx, ky, top + 118, 240, 1000, 16)                  # counter top
        bt.box(M["dark_metal"], kx + 330, ky, top + 130, 60, 940, 260)             # back panel
        for si, sz in enumerate((55, 125, 195)):                                    # shelves + bottles
            bt.box(M["steel"], kx + 300, ky, top + sz, 90, 900, 10)
            for bi in range(9):
                by = ky - 400 + bi * 100
                bt.cyl(M["bottle"], kx + 295, by, top + sz + 22, 20, 36, shadow=False)
        for (px, py) in [(kx - 300, ky - 560), (kx - 300, ky + 560), (kx + 330, ky - 560), (kx + 330, ky + 560)]:
            bt.seg("kiosk_post", M["dark_metal"], (px, py, top), (px, py, top + 315), 8.0)
        bt.box(M["canvas"], kx + 20, ky, top + 328, 760, 1260, 18)                 # canopy
        bt.box(M["sign_glow"], kx - 320, ky, top + 278, 24, 1040, 64, shadow=False)  # lit sign panel
        bt.box(M["warm_glow"], kx - 60, ky, top + 300, 30, 30, 20, shadow=False)   # hanging lamp
        for sti in range(4):                                                        # stools facing the bar
            sy = ky - 330 + sti * 220
            bt.cyl(M["dark_metal"], kx - 240, sy, top + 72, 62, 12)
            bt.seg("stool_leg", M["steel"], (kx - 240, sy, top + 6), (kx - 240, sy, top + 68), 5.0)
        for (px, py) in [(kx - 560, ky - 500), (kx - 560, ky + 500)]:               # planters
            bt.box(M["stone_mid"], px, py, top + 30, 340, 180, 60)
            bt.ell(M["leaf"], px, py, top + 95, 150, 75, 55)
        clear.claim(kx - 260, kx + 420, ky - 620, ky + 620, top, top + 360)
        bump("kiosk")
        log("kiosk bar built on the plaza (east side, counter %.0f..%.0f)" % (kx - 100, kx + 100))
    else:
        log("kiosk footprint blocked on the plaza; kiosk skipped")

    # ---- portal sign at the pad tie-in (west edge): two posts + lit panel facing the pad
    px = cx - w / 2 + 90
    if clear.is_clear(px - 40, px + 40, cy - 700, cy + 700, top, top + 340, margin=0.0, what="plaza portal"):
        for py in (cy - 620, cy + 620):
            bt.seg("portal_post", M["dark_metal"], (px, py, top), (px, py, top + 330), 9.0)
        bt.box(M["sign_glow"], px, cy, top + 300, 26, 1320, 72, shadow=False)
        bump("portal")
        clear.claim(px - 40, px + 40, cy - 700, cy + 700, top, top + 340)

    # benches on the plaza
    for (bx, by, byaw) in [(cx - w / 2 + 320, cy - d / 2 + 260, 0.0), (cx - w / 2 + 320, cy + d / 2 - 260, 0.0)]:
        if clear.is_clear(bx - 160, bx + 160, by - 50, by + 50, top, top + 60, margin=0.0, what="plaza bench"):
            bt.box(M["stone_dark"], bx, by, top + 42, 320, 80, 22, byaw)
            bt.box(M["stone_mid"], bx - 110, by, top + 15, 40, 70, 30, byaw)
            bt.box(M["stone_mid"], bx + 110, by, top + 15, 40, 70, 30, byaw)
            bump("benches")

    point_light("plaza_kiosk", kx, ky, top + 290, intensity=1400.0)
    point_light("plaza_open", cx - 200, cy, top + 300, intensity=1000.0)
    return top


def build_funicular(clear, bt, plaza_top):
    """The short funicular track beside the first stair leg, south of it, with a parked glass cabin."""
    ty = 2000.0 - (MAIN_W / 2.0 + 190.0)
    x0, x1 = 41200.0, 43300.0
    ok = True
    tops = []
    x = x0
    while x <= x1:
        g = land(clear, x, ty)
        if g is None:
            ok = False
            break
        tops.append((x, g + 20.0))
        x += 300.0
    if not ok:
        log("funicular track: no land along the first leg; track skipped")
        return
    if not clear.is_clear(x0 - 60, x1 + 60, ty - 170, ty + 170, min(t[1] for t in tops) - 40,
                          max(t[1] for t in tops) + 90, margin=0.0, what="funicular track"):
        return
    for (sx, stop) in tops:
        bt.box(M["stone_dark"], sx, ty, stop - 12, 44, 300, 26)
        bump("funicular_sleepers")
    for (off, key) in [(55.0, "funi_rail_a"), (-55.0, "funi_rail_b")]:
        for i in range(len(tops) - 1):
            bt.seg(key, M["steel"], (tops[i][0], ty + off, tops[i][1] + 8),
                   (tops[i + 1][0], ty + off, tops[i + 1][1] + 8), 6.0)
    clear.claim(x0 - 60, x1 + 60, ty - 170, ty + 170, min(t[1] for t in tops) - 40,
                max(t[1] for t in tops) + 90)
    bump("funicular_track")
    # parked cabin at the plaza end of the track
    cg = land(clear, 41350.0, ty)
    if cg is not None and clear.is_clear(41260, 41460, ty - 130, ty + 130, cg, cg + 300, margin=0.0,
                                         what="funicular cabin"):
        cz = cg + 22.0
        bt.box(M["dark_metal"], 41360, ty, cz + 18, 230, 190, 36)                  # chassis
        bt.box(M["glass_dark"], 41360, ty, cz + 130, 210, 180, 190)                # glass cabin
        bt.box(M["warm_glow"], 41360, ty, cz + 205, 214, 184, 16, shadow=False)    # lit roof strip
        bt.box(M["stone_dark"], 41360, ty, cz + 240, 250, 215, 22)                 # roof
        clear.claim(41260, 41460, ty - 130, ty + 130, cg, cg + 300)
        bump("funicular_cabin")
        log("funicular cabin parked at (41360, %.0f)" % ty)
    else:
        log("funicular cabin spot blocked; cabin skipped (track still built)")


# ------------------------------------------------------------------ run
def run():
    prior = [a for a in eas.get_all_level_actors() if a.get_actor_label().startswith(P)]
    for a in prior:
        eas.destroy_actor(a)
    log("destroyed %d old %s actors" % (len(prior), P))

    build_materials()
    # The slope east of the pad lies inside city_clear's bay-water plan rectangle (the cl_ep_dirt_hill /
    # channel_mansions precedent): allow_water, with the LAND_MIN check keeping pieces on dry land.
    clear = CC.Clearance(own_prefix=P, log=log, allow_water=True)

    bt = Batch("hill")

    plaza_top = build_plaza(clear, bt)

    spine_samples = build_path(clear, bt, SPINE, MAIN_W, "spine", kerb=True)
    south_samples = build_path(clear, bt, SOUTH, MAIN_W, "south", kerb=True)
    log("spine: %d treads placed; south branch: %d" % (len(spine_samples), len(south_samples)))
    if plaza_top is not None:
        build_funicular(clear, bt, plaza_top)

    # ---- spurs to every discovered venue
    anchors_pool = spine_samples + south_samples
    venues = find_venues()
    if not venues:
        log("WARNING: venue scan found no venue clusters in the box; the switchback spine still covers it")
    reached = 0
    for vi, (vx, vy, _labels, _n) in enumerate(venues):
        if not anchors_pool:
            log("no placed spine samples to anchor spur %d" % vi)
            break
        near = min(anchors_pool, key=lambda s: (s[0] - vx) ** 2 + (s[1] - vy) ** 2)
        # end the spur a little short of the venue anchor so it lands on the venue's edge, not inside it
        d = math.hypot(vx - near[0], vy - near[1])
        pull = min(650.0, d * 0.3)
        ex = vx - (vx - near[0]) / d * pull if d > 1 else vx
        ey = vy - (vy - near[1]) / d * pull if d > 1 else vy
        ex = min(max(ex, BOX[0] + 50), BOX[1] - 50)
        ey = min(max(ey, BOX[2] + 50), BOX[3] - 50)
        before = counts.get("treads", 0)
        got = build_path(clear, bt, [(near[0], near[1]), (ex, ey)], SPUR_W, "spur%d" % vi)
        made = counts.get("treads", 0) - before
        if got:
            reached += 1
            bump("spurs")
            log("spur %d to venue (%.0f, %.0f): %d treads (%.0f new)" % (vi, vx, vy, len(got), made))
        else:
            log("spur %d to venue (%.0f, %.0f) placed nothing (blocked/water); logged above" % (vi, vx, vy))
    log("venues reached by a spur path: %d of %d found" % (reached, len(venues)))

    bt.flush()
    log("counts: %s" % (", ".join("%s=%d" % (k, counts[k]) for k in sorted(counts)) or "none"))
    log("done: switchback spine + south branch + %d venue spurs from the Neon pad east edge" % reached)


try:
    run()
except Exception:
    L.append("ERROR:\n" + traceback.format_exc())
finally:
    try:
        with open(LOG_PATH, "w") as f:
            f.write("\n".join(L) + "\n")
    except Exception:
        pass
