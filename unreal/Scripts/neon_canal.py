"""Job 71, neon_canal (PC Claude session only): the Neon District's lit canal through the east pad.

SWARM.md job 71: "A canal about 15-20 m wide running through the pad from one bay edge to another in a gentle curve,
past the globe block, on one of job 42's interior streets (that street becomes canal-side promenades on both banks,
cars off it). Water at the bay's height, lit teal from below; stone banks with railings, steps down to small boat
landings, footbridges and one road bridge where streets cross. Hide the slab under the channel (hide, never delete)
and log it in unreal/Scripts/neon_canal.txt."

Where: job 42 (bayx_east_streets) left the canal band empty: bayx_east_blocks.json "canal" -> water band
x 24000..40000, y -1000..1000, promenades paved to the band edges on both banks, and the bridge spots (Lumen Avenue's
road bridge x 30800..32800, footbridges at both mouths and two mid-block). The channel runs straight down the band:
the band is exactly 20 m and job 42's promenades and streets are laid square to it, so a curve would leave the banks
short of the paving. Prefix ncanx_, outliner folder Bay/East/Canal. One new asset: /Game/Bay/East/Canal/M_Ncanx_Water.

What it does:
1. Hides bay_slab_e (one cube, x 24000..40000, y -10000..12000) and the rock apron under and round it (bay_apron_e,
   top -3746, 4 cm over the water) and lays two cubes in place of each, same mesh, material and height, covering exactly
   what they covered minus the band. The bay's own water plane (bay_water_A, z -3750)
   already runs under the pad, so the channel shows the bay's water at the bay's height.
2. The canal mouths: out_seawall's coping, rail, ashlar face and riprap ran across both ends of the band. Each wallx_*
   actor with pieces in a mouth is hidden (never deleted) and re-laid as an ncanx_wall_* copy without the pieces in the
   mouth, so the seawall stops at the canal's banks.
3. Banks: an ashlar stone face down both sides into the water, a white stone coping flush with the promenade, a teal
   LED line under the coping lip, and a black steel and glass railing along both promenades (gaps at the bridges and
   the landing steps).
4. Lumen Avenue's road bridge (asphalt, kerbed sidewalks, white fascia beams, glass parapets, teal under-glow),
   four arched footbridges (white deck, glass parapets, teal edge line), two timber boat landings with steps down
   from the promenade, and three motor yachts copied from bay_boats_detail moored in the canal.
5. Teal light from below: low point lights just over the water along the channel (no shadows).

Re-run: destroys its own ncanx_* actors, un-hides nothing it did not hide, and rebuilds the same result.
"""
import json
import math
import os
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
LOG_PATH = os.path.join(HERE, "neon_canal.txt")
P = "ncanx_"
FOLDER = "Bay/East/Canal"
LOG = []


def log(m):
    LOG.append(str(m))
    print("[ncanx] " + str(m))


EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
CUBE = unreal.load_asset("/Engine/BasicShapes/Cube.Cube")
CYL = unreal.load_asset("/Engine/BasicShapes/Cylinder.Cylinder")


def mat(path):
    m = unreal.load_asset(path)
    if m is None:
        raise RuntimeError("missing material " + path)
    return m


M = {
    "slab": mat("/Game/Bay/MI_Bay_SeaWall.MI_Bay_SeaWall"),
    "ashlar": mat("/Game/Bay/SeawallDetail/M_Wallx_Ashlar.M_Wallx_Ashlar"),
    "white": mat("/Game/Bay/MI_Bay_StoneWhite.MI_Bay_StoneWhite"),
    "teal": mat("/Game/Bay/East/Streets/M_Bxes_LedTeal.M_Bxes_LedTeal"),
    "black": mat("/Game/Materials/Exterior/M_Ext_Black.M_Ext_Black"),
    "glass": mat("/Game/Materials/M_Glass.M_Glass"),
    "asphalt": mat("/Game/City/Grid/MI_Grid_Asphalt_Junction.MI_Grid_Asphalt_Junction"),
    "walk": mat("/Game/City/Grid/MI_Grid_WalkX.MI_Grid_WalkX"),
    "granite": mat("/Game/City/Grid/MI_Grid_Granite.MI_Grid_Granite"),
    "paint": mat("/Game/City/Grid/MI_Grid_PaintWhite.MI_Grid_PaintWhite"),
    "timber": mat("/Game/Bay/MI_Bay_Boardwalk.MI_Bay_Boardwalk"),
}

def canal_water_material():
    """/Game/Bay/East/Canal/M_Ncanx_Water: the bay water's look without its wall foam (the bay's foam band is 7.5 m wide,
    so a 20 m channel would read white bank to bank): opaque glossy dark teal, two scales of the Water plugin's tiling
    normal panning, a faint teal glow from below."""
    path = "/Game/Bay/East/Canal/M_Ncanx_Water"
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.delete_asset(path)
    mel = unreal.MaterialEditingLibrary
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset("M_Ncanx_Water", "/Game/Bay/East/Canal", unreal.Material,
                                                               unreal.MaterialFactoryNew())
    MP = unreal.MaterialProperty
    tex = unreal.load_asset("/Water/Textures/Normals/T_Water_TilingNormal_Waves_02")

    def n(cls, x, y, **props):
        e = mel.create_material_expression(m, cls, x, y)
        for k, v in props.items():
            e.set_editor_property(k, v)
        return e

    wp = n(unreal.MaterialExpressionWorldPosition, -1400, 0)
    xy = n(unreal.MaterialExpressionComponentMask, -1250, 0, r=True, g=True, b=False, a=False)
    mel.connect_material_expressions(wp, "", xy, "")
    time = n(unreal.MaterialExpressionTime, -1250, 200)
    samples = []
    for i, (scale, sx, sy) in enumerate(((420.0, 0.010, 0.006), (1150.0, -0.005, 0.008))):
        mul = n(unreal.MaterialExpressionMultiply, -1100, 100 * i, const_b=1.0 / scale)
        mel.connect_material_expressions(xy, "", mul, "A")
        pan = n(unreal.MaterialExpressionPanner, -950, 100 * i, speed_x=sx, speed_y=sy)
        mel.connect_material_expressions(mul, "", pan, "Coordinate")
        mel.connect_material_expressions(time, "", pan, "Time")
        t = n(unreal.MaterialExpressionTextureSample, -800, 100 * i, texture=tex, sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        mel.connect_material_expressions(pan, "", t, "UVs")
        samples.append(t)
    add = n(unreal.MaterialExpressionAdd, -600, 50)
    mel.connect_material_expressions(samples[0], "RGB", add, "A")
    mel.connect_material_expressions(samples[1], "RGB", add, "B")
    flat = n(unreal.MaterialExpressionMultiply, -450, 50, const_b=0.5)
    mel.connect_material_expressions(add, "", flat, "A")
    soft = n(unreal.MaterialExpressionLinearInterpolate, -300, 50, const_a=0.0, const_alpha=0.55)
    up = n(unreal.MaterialExpressionConstant3Vector, -450, 200, constant=unreal.LinearColor(0, 0, 1, 1))
    mel.connect_material_expressions(up, "", soft, "A")
    mel.connect_material_expressions(flat, "", soft, "B")
    mel.connect_material_property(soft, "", MP.MP_NORMAL)
    mel.connect_material_property(n(unreal.MaterialExpressionConstant3Vector, -300, -200, constant=unreal.LinearColor(0.003, 0.022, 0.026, 1)), "", MP.MP_BASE_COLOR)
    mel.connect_material_property(n(unreal.MaterialExpressionConstant, -300, -120, r=0.035), "", MP.MP_ROUGHNESS)
    mel.connect_material_property(n(unreal.MaterialExpressionConstant, -300, -80, r=0.8), "", MP.MP_SPECULAR)
    mel.connect_material_property(n(unreal.MaterialExpressionConstant3Vector, -300, 300, constant=unreal.LinearColor(0.0, 0.035, 0.032, 1)), "", MP.MP_EMISSIVE_COLOR)
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m)
    return m


# ---------------------------------------------------------------- the plan (job 42's json)
BLOCKS = json.load(open(os.path.join(HERE, "bayx_east_blocks.json")))
CAN = BLOCKS["canal"]
X0, X1, Y0, Y1 = CAN["water_band"]          # 24000, 40000, -1000, 1000
LV = BLOCKS["levels"]
WALK_TOP = LV["sidewalk_top"]                 # -3719.5
ASPH_TOP = LV["asphalt_top"]                  # -3734.5
SLAB_TOP, SLAB_BOT = -3740.0, -4100.0
WATER_Z = -3750.0
ROAD = [b for b in CAN["bridges"] if b["kind"] == "road"][0]
FOOT = [b for b in CAN["bridges"] if b["kind"] == "foot"]
MOUTH_W = (X0 - 1500.0, X0 + 700.0)           # x ranges where the seawall crosses the band
MOUTH_E = (X1 - 700.0, X1 + 1500.0)
LANDINGS = [(26200.0, -1), (37600.0, 1)]      # (x centre, bank: -1 south, +1 north)
BANK_T = 30.0                                  # stone face thickness inside the band
COPING_W = 45.0


# ---------------------------------------------------------------- builders (instanced, one actor per part)
class Parts:
    def __init__(self):
        self.q = {}

    def box(self, key, m, cx, cy, cz, sx, sy, sz, yaw=0.0, pitch=0.0, roll=0.0, mesh=None):
        """A box centred at (cx, cy, cz), size (sx, sy, sz) cm, in the instanced actor <key>."""
        self.q.setdefault((key, mesh or "cube", m), []).append(
            unreal.Transform(location=unreal.Vector(cx, cy, cz), rotation=unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw),
                             scale=unreal.Vector(sx / 100.0, sy / 100.0, sz / 100.0)))

    def flush(self):
        n = 0
        for (key, mesh, m), ts in self.q.items():
            a = ism_actor(P + key, CYL if mesh == "cyl" else CUBE, [M[m]])
            c = a.get_component_by_class(unreal.InstancedStaticMeshComponent)
            for t in ts:
                c.add_instance(t)
            n += len(ts)
        log("instanced %d pieces in %d actors" % (n, len(self.q)))


def ism_actor(label, mesh, mats, shadow=True):
    """One actor with one static InstancedStaticMeshComponent (the bayx_east_streets pattern)."""
    so = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    a = EAS.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0))
    root = so.k2_gather_subobject_data_for_instance(a)[0]
    res = so.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent,
                                                            blueprint_context=None))
    handle = res[0] if isinstance(res, tuple) else res
    c = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(so.k2_find_subobject_data_from_handle(handle))
    c.set_static_mesh(mesh)
    for i, m in enumerate(mats):
        c.set_material(i, m)
        if m is not None:
            unreal.MaterialEditingLibrary.set_base_material_usage(m.get_base_material(), unreal.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    c.set_editor_property("cast_shadow", bool(shadow))
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    c.set_mobility(unreal.ComponentMobility.STATIC)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


def cube_actor(label, m, x0, x1, y0, y1, z0, z1):
    a = EAS.spawn_actor_from_object(CUBE, unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    a.set_actor_scale3d(unreal.Vector((x1 - x0) / 100.0, (y1 - y0) / 100.0, (z1 - z0) / 100.0))
    a.static_mesh_component.set_material(0, m)
    a.set_actor_label(label)
    a.set_folder_path(FOLDER)
    return a


def hide(a):
    a.modify()
    a.set_actor_hidden_in_game(True)
    a.set_is_temporarily_hidden_in_editor(True)
    for c in a.get_components_by_class(unreal.PrimitiveComponent):
        c.modify()
        c.set_visibility(False)
        c.set_hidden_in_game(True)
    a.set_actor_enable_collision(False)


def in_mouth(t):
    return Y0 - 60 < t.y < Y1 + 60 and (MOUTH_W[0] < t.x < MOUTH_W[1] or MOUTH_E[0] < t.x < MOUTH_E[1])


# ---------------------------------------------------------------- 1 + 2: the slab and the seawall
def cut_slab_and_mouths(actors):
    for lab in ("bay_slab_e", "bay_apron_e"):
        src = actors.get(lab)
        if src is None:
            raise RuntimeError(lab + " not found")
        o, e = src.get_actor_bounds(False)
        x0, x1, y0, y1, z0, z1 = o.x - e.x, o.x + e.x, o.y - e.y, o.y + e.y, o.z - e.z, o.z + e.z
        m = src.static_mesh_component.get_material(0)
        hide(src)
        short = lab[len("bay_"):]
        cube_actor(P + short + "_s", m, x0, x1, y0, Y0, z0, z1)
        cube_actor(P + short + "_n", m, x0, x1, Y1, y1, z0, z1)
        log("HID %s (not destroyed), x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f; re-laid as %s_s (y ..%.0f) and %s_n (y %.0f..)"
            % (lab, x0, x1, y0, y1, z0, z1, P + short, Y0, P + short, Y1))
    for lab, a in sorted(actors.items()):
        if not lab.startswith("wallx_"):
            continue
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            ts = [c.get_instance_transform(i, True) for i in range(c.get_instance_count())]
            cut = [t for t in ts if in_mouth(t.translation)]
            if not cut:
                continue
            keep = [t for t in ts if not in_mouth(t.translation)]
            na = ism_actor(P + "wall_" + lab[len("wallx_"):], c.static_mesh, list(c.get_materials()),
                           shadow=c.get_editor_property("cast_shadow"))
            nc = na.get_component_by_class(unreal.InstancedStaticMeshComponent)
            for t in keep:
                nc.add_instance(t)
            hide(a)
            log("HID %s (not destroyed): %d pieces, re-laid as %s without the %d in the canal mouths"
                % (lab, len(ts), na.get_actor_label(), len(cut)))
            break


# ---------------------------------------------------------------- 3: banks, coping, railings
def spans_minus(x0, x1, gaps):
    out, cur = [], x0
    for g0, g1 in sorted(gaps):
        if g1 <= cur or g0 >= x1:
            continue
        if g0 > cur:
            out.append((cur, g0))
        cur = max(cur, g1)
    if cur < x1:
        out.append((cur, x1))
    return out


def banks(pp):
    bridge_gaps = [(ROAD["x0"], ROAD["x1"])] + [(b["x0"] - 20, b["x1"] + 20) for b in FOOT]
    for s in (-1, 1):
        edge = Y1 if s > 0 else Y0
        face_y = edge - s * BANK_T / 2
        pp.box("bank_face", "ashlar", (X0 + X1) / 2, face_y, (WATER_Z - 160 + WALK_TOP - 6) / 2, X1 - X0, BANK_T, WALK_TOP - 6 - (WATER_Z - 160))
        cy = edge - s * (COPING_W / 2 - 15)
        pp.box("coping", "white", (X0 + X1) / 2, cy, WALK_TOP - 3 + 0.5, X1 - X0, COPING_W, 7)
        pp.box("led_line", "teal", (X0 + X1) / 2, edge - s * (BANK_T + 1.5), WALK_TOP - 12, X1 - X0, 2, 2.5)
        # railing on the coping, gaps at the bridges and the landing steps
        gaps = bridge_gaps + [(x - 160, x + 160) for x, b in LANDINGS if b == s]
        ry = edge - s * 8
        for r0, r1 in spans_minus(X0 + 60, X1 - 60, gaps):
            n = max(1, int(round((r1 - r0) / 180.0)))
            for i in range(n + 1):
                x = r0 + (r1 - r0) * i / n
                pp.box("rail_post", "black", x, ry, WALK_TOP + 52, 5, 5, 104)
            pp.box("rail_top", "black", (r0 + r1) / 2, ry, WALK_TOP + 106, r1 - r0, 7, 5)
            pp.box("rail_glass", "glass", (r0 + r1) / 2, ry, WALK_TOP + 56, r1 - r0 - 4, 1.5, 88)
    log("banks: ashlar faces, coping, teal line and railings on both sides (gaps at %d bridges and %d landings)"
        % (len(bridge_gaps), len(LANDINGS)))


# ---------------------------------------------------------------- 4: bridges, landings, boats
def road_bridge(pp):
    x0, x1 = ROAD["x0"], ROAD["x1"]
    xc = (x0 + x1) / 2
    yl = Y1 - Y0 + 2
    pp.box("rb_deck", "white", xc, 0, (WATER_Z + 3 + ASPH_TOP - 12) / 2, x1 - x0, yl, ASPH_TOP - 12 - (WATER_Z + 3))
    pp.box("rb_asphalt", "asphalt", xc, 0, ASPH_TOP - 6, 1000, yl, 12)
    for s in (-1, 1):
        wx = xc + s * 750                                  # sidewalk centre, 5 m wide
        pp.box("rb_walk", "walk", wx, 0, WALK_TOP - 7, 500, yl, 14)
        pp.box("rb_kerb", "granite", xc + s * 505, 0, (ASPH_TOP + WALK_TOP) / 2 - 2, 10, yl, WALK_TOP - ASPH_TOP + 4)
        fx = x0 if s < 0 else x1
        pp.box("rb_fascia", "white", fx - s * 15, 0, (WATER_Z + 3 + WALK_TOP + 2) / 2, 30, yl, WALK_TOP + 2 - (WATER_Z + 3))
        pp.box("rb_glow", "teal", fx - s * 31, 0, WATER_Z + 8, 2, yl - 40, 3)
        pp.box("rb_parapet_glass", "glass", fx - s * 20, 0, WALK_TOP + 58, 2, Y1 - Y0, 100)
        pp.box("rb_parapet_top", "black", fx - s * 20, 0, WALK_TOP + 110, 8, Y1 - Y0, 5)
    for y in (-1000 + 25, 1000 - 25):
        pp.box("rb_paint", "paint", xc, y, ASPH_TOP + 0.3, 1000, 4, 0.6)
    log("road bridge: Lumen Avenue x %.0f..%.0f, deck flush with the street (asphalt %.1f, walks %.1f)" % (x0, x1, ASPH_TOP, WALK_TOP))


def footbridge(pp, b, rise=110.0, n=12):
    x0, x1 = b["x0"], b["x1"]
    xc, w = (x0 + x1) / 2, min(x1 - x0, 450.0)
    ya, yb = Y0 - 40, Y1 + 40
    L = yb - ya
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        ya_, yb_ = ya + L * t0, ya + L * t1
        z0 = WALK_TOP + rise * math.sin(math.pi * t0)
        z1 = WALK_TOP + rise * math.sin(math.pi * t1)
        seg = math.hypot(yb_ - ya_, z1 - z0)
        pitch = math.degrees(math.atan2(z1 - z0, yb_ - ya_))
        ym, zm = (ya_ + yb_) / 2, (z0 + z1) / 2
        # the Cube's x axis runs along y here: yaw 90, pitch tilts along the span
        pp.box("fb_deck", "white", xc, ym, zm - 10, seg + 2, w, 20, yaw=90, pitch=pitch)
        for s in (-1, 1):
            pp.box("fb_glass", "glass", xc + s * (w / 2 - 4), ym, zm + 55, seg + 1, 1.5, 90, yaw=90, pitch=pitch)
            pp.box("fb_rail", "black", xc + s * (w / 2 - 4), ym, zm + 102, seg + 1, 6, 5, yaw=90, pitch=pitch)
            pp.box("fb_glow", "teal", xc + s * (w / 2 - 1), ym, zm - 21, seg, 2, 2, yaw=90, pitch=pitch)
    log("footbridge x %.0f..%.0f: %s, %.0f cm wide, arched %.0f cm" % (x0, x1, b["carries"], w, rise))


def landing(pp, x, s):
    edge = Y1 if s > 0 else Y0
    y = edge - s * (BANK_T + 110)
    pp.box("landing_deck", "timber", x, y, WATER_Z + 12, 700, 200, 10)
    pp.box("landing_float", "black", x, y, WATER_Z + 2, 680, 180, 12)
    for k, dz in enumerate((-34, -17)):
        pp.box("landing_step", "white", x, edge - s * (BANK_T + 15 + 15 * k), WALK_TOP + dz + 6 - 6, 300, 30, 12)
    for dx in (-330, 330):
        pp.box("landing_post", "black", x + dx, y + s * 90, WATER_Z + 40, 12, 12, 80)
    log("boat landing at x %.0f on the %s bank: timber pontoon 7 x 2 m, two steps down from the promenade"
        % (x, "north" if s > 0 else "south"))


def boats(actors, berths):
    """Copy whole motor yachts from bay_boats_detail (boatd_*) into the canal, one per berth."""
    parts = []
    for lab, a in actors.items():
        if lab.startswith("boatd_"):
            for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
                parts.append((lab, c, [c.get_instance_transform(i, True) for i in range(c.get_instance_count())]))
    hulls = [t for lab, c, ts in parts if lab == "boatd_hull_deck" for t in ts]
    hull_ext = [c.static_mesh.get_bounds().box_extent for lab, c, ts in parts if lab == "boatd_hull_deck"][0]
    if not hulls:
        log("boats: no boatd_hull_deck found, none placed")
        return
    # pick the smallest hulls (by scale) so they fit a 20 m channel
    hulls.sort(key=lambda t: t.scale3d.x * t.scale3d.y)
    out = {}
    for (bx, by, byaw), src in zip(berths, hulls):
        # the yachts float level, so the copy is a yaw turn about the hull's centre plus a move (no matrix inverse:
        # the parts carry non-uniform scales)
        syaw = src.rotation.rotator().yaw
        da = math.radians(byaw - syaw)
        ca, sa = math.cos(da), math.sin(da)
        cs, ss = math.cos(math.radians(-syaw)), math.sin(math.radians(-syaw))
        hx = hull_ext.x * src.scale3d.x + 60.0   # half length and half beam of this hull, plus a little for rails
        hy = hull_ext.y * src.scale3d.y + 40.0
        for lab, c, ts in parts:
            for t in ts:
                d = t.translation - src.translation
                lx, ly = d.x * cs - d.y * ss, d.x * ss + d.y * cs     # in the hull's own frame
                if abs(lx) > hx or abs(ly) > hy:
                    continue
                r = t.rotation.rotator()
                nt = unreal.Transform(
                    location=unreal.Vector(bx + d.x * ca - d.y * sa, by + d.x * sa + d.y * ca, t.translation.z),
                    rotation=unreal.Rotator(roll=r.roll, pitch=r.pitch, yaw=r.yaw + (byaw - syaw)),
                    scale=t.scale3d)
                out.setdefault((lab, c), []).append(nt)
    for (lab, c), ts in out.items():
        a = ism_actor(P + "boat_" + lab[len("boatd_"):], c.static_mesh, list(c.get_materials()))
        nc = a.get_component_by_class(unreal.InstancedStaticMeshComponent)
        for t in ts:
            nc.add_instance(t)
    log("boats: %d motor yachts copied from bay_boats_detail (%d part actors)" % (min(len(berths), len(hulls)), len(out)))


# ---------------------------------------------------------------- 5: teal light from below
def lights():
    n = 0
    x = X0 + 900
    while x < X1 - 600:
        for s in (-1, 1):
            if (int((x - X0) / 1800) + (s > 0)) % 2:
                continue
            l = EAS.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, s * 600, WATER_Z + 25))
            c = l.point_light_component
            c.set_light_color(unreal.LinearColor(0.05, 0.85, 0.8, 1.0))
            c.set_intensity(900.0)
            c.set_attenuation_radius(1300.0)
            c.set_cast_shadows(False)
            l.set_actor_label(P + "glow_%02d" % n)
            l.set_folder_path(FOLDER)
            n += 1
        x += 1800
    log("teal glow: %d point lights just over the water, no shadows" % n)


# ---------------------------------------------------------------- main
def main():
    actors = {}
    gone = 0
    for a in EAS.get_all_level_actors():
        lab = a.get_actor_label()
        if lab.startswith(P):
            EAS.destroy_actor(a)
            gone += 1
            continue
        actors[lab] = a
    log("destroyed %d old %s actors (only my own)" % (gone, P))
    # anything built inside the band (other than the slab, the water and the seawall) is in the way: stop
    blockers = []
    for lab, a in actors.items():
        if lab.startswith(("bay_slab_e", "bay_apron_e", "bay_water", "wallx_", "bay_b10", "SM_SkySphere", "bay_coast_terrain", "Landscape", "HLOD")):
            continue
        if a.is_temporarily_hidden_in_editor():
            continue
        isms = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
        if isms:
            for c in isms:
                for i in range(c.get_instance_count()):
                    t = c.get_instance_transform(i, True).translation
                    if X0 + 50 < t.x < X1 - 50 and Y0 + 50 < t.y < Y1 - 50 and WATER_Z - 50 < t.z < WALK_TOP + 300:
                        blockers.append("%s #%d" % (lab, i))
                        break
            continue
        o, e = a.get_actor_bounds(False)
        if e.x > 30000 or e.y > 30000:
            continue
        if o.x + e.x > X0 + 50 and o.x - e.x < X1 - 50 and o.y + e.y > Y0 + 50 and o.y - e.y < Y1 - 50 and o.z + e.z > WATER_Z - 50 and o.z - e.z < WALK_TOP + 300:
            blockers.append(lab)
    if blockers:
        log("in the band: %s" % blockers[:20])
        raise RuntimeError("something built stands in the canal band; nothing done")
    cut_slab_and_mouths(actors)
    w = cube_actor(P + "water", canal_water_material(), X0 - 600, X1 + 600, Y0 - 2, Y1 + 2, WATER_Z - 1, WATER_Z + 1)
    w.static_mesh_component.set_editor_property("cast_shadow", False)
    log("canal water: M_Ncanx_Water, a 2 cm sheet with its top 1 cm over the bay's water, x %.0f..%.0f (out past both mouths)" % (X0 - 600, X1 + 600))
    pp = Parts()
    banks(pp)
    road_bridge(pp)
    for b in FOOT:
        footbridge(pp, b)
    for x, s in LANDINGS:
        landing(pp, x, s)
    pp.flush()
    boats(actors, [(26200.0, -1000 + BANK_T + 330, 0.0), (37600.0, 1000 - BANK_T - 330, 180.0), (29400.0, 0.0, 0.0)])
    lights()
    log("done")


try:
    main()
except Exception:
    log("ERROR:\n" + traceback.format_exc())
finally:
    with open(LOG_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(LOG) + "\n")
