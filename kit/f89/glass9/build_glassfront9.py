"""Floor 9 wall-office glass fronts (job 72, kit89_glass9). Rebuild: bpyenv/bin/python build_glassfront9.py

Picture: references/floor8-9/v2/floor9-wall-offices.png. Frameless-look floor-to-ceiling glass: 12 mm glass butt
jointed on 16 mm slim black mullions, 55 mm black head channel and 40 mm base channel (both with glazing gaskets
and a shadow-line groove), curved (bent) glass at the rounded corners, a full-height framed glass pivot door with a
slim black D pull on both faces.

Conventions: Z-up metres (glTF export converts to Y-up). Frame back face at Y = 0, glass centre line at
Y = -0.030, front face at Y = -0.060 (faces -Y, the corridor). Bottom at Z = 0. Straight and door sections are
centred on X; every section's ends ("ports") are listed in catalog.json so they can be chained.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glasskit_lib as K
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
H = 3.10            # floor to top of head channel (floor 9: ~3.8 m floor to floor, ~3.05 m clear glass)
DEPTH = 0.060       # frame depth
Y0 = -DEPTH / 2     # glass centre line
GLASS = 0.012
HEAD_H, BASE_H = 0.055, 0.040
SLOT = GLASS + 0.008          # channel slot: glass + 4 mm wedge gasket each side
WEB = 0.008
MUL_HW, MUL_D = 0.008, 0.034  # half mullion face (16 mm joint) and depth
GLASS_INSET = 0.004           # glass edge to seam
PICTURE = "references/floor8-9/v2/floor9-wall-offices.png"


def head_base(name, path, closed=False):
    """Head + base channels with gaskets swept along a plan path at z = 0."""
    objs = []
    hp = K.channel_profile(DEPTH, HEAD_H, SLOT, WEB)
    objs.append(K.sweep(name + "_head", [(a, H - b) for a, b in hp], path, "black_metal"))
    bp = K.channel_profile(DEPTH, BASE_H, SLOT, WEB)
    objs.append(K.sweep(name + "_base", [(a, b) for a, b in bp], path, "black_metal"))
    # wedge gaskets: a black rubber bead each side of the glass, proud of the channel lip by 1.5 mm
    g0, g1 = GLASS / 2, SLOT / 2
    for sgn in (-1, 1):
        for which, zlip, dirn in (("h", H - HEAD_H, -1), ("b", BASE_H, 1)):
            z_in = zlip - dirn * 0.010
            z_out = zlip + dirn * 0.0015
            pts = [(sgn * g0, z_in), (sgn * g1, z_in), (sgn * g1, zlip), (sgn * (g0 + 0.0012), z_out), (sgn * g0, z_out)]
            prof = K.fillet_poly(pts, [0, 0, 0.0006, 0.0008, 0], 2)
            objs.append(K.sweep(f"{name}_gk{which}{sgn}", prof, path, "black_metal"))
    return objs


def glass_z():
    return BASE_H - (BASE_H - WEB) + 0.004, H - WEB - 0.004   # sits on setting blocks 4 mm above the web


def half_mullion(name, origin, s_dir, n_dir):
    plan = K.half_mullion_plan(MUL_HW, MUL_D, GLASS + 0.004)
    return K.extrude_plan(name, plan, origin, s_dir, n_dir, BASE_H - 0.0005, H - HEAD_H + 0.0005, "black_metal")


def straight(width):
    x0, x1 = -width / 2, width / 2
    path = [Vector((x0, Y0, 0)), Vector((x1, Y0, 0))]
    objs = head_base("s", path)
    z0, z1 = glass_z()
    objs.append(K.glass_pane("glass", (x0 + GLASS_INSET, Y0), (x1 - GLASS_INSET, Y0), z0, z1, GLASS))
    objs.append(half_mullion("mA", (x0, Y0), (1, 0, 0), (0, 1, 0)))
    objs.append(half_mullion("mB", (x1, Y0), (-1, 0, 0), (0, 1, 0)))
    ports = {"a": {"pos": [x0, Y0, 0], "dir": [1, 0, 0]}, "b": {"pos": [x1, Y0, 0], "dir": [1, 0, 0]}}
    return objs, ports


def corner(radius, nseg):
    c = Vector((-radius / 2, Y0 + radius, 0))
    path = K.arc_points(c, radius, 0, math.pi / 2, nseg)
    objs = head_base("c", path)
    z0, z1 = glass_z()
    da = GLASS_INSET / radius
    gp = K.arc_points(c, radius, da, math.pi / 2 - da, nseg)
    prof = K.rrect(GLASS, z1 - z0, 0.0008, 1, 0, (z0 + z1) / 2)
    objs.append(K.sweep("glass", prof, gp, "glass"))
    pa = path[0]; pb = path[-1]
    objs.append(half_mullion("mA", (pa.x, pa.y), (1, 0, 0), (0, 1, 0)))
    objs.append(half_mullion("mB", (pb.x, pb.y), (0, -1, 0), (-1, 0, 0)))
    ports = {"a": {"pos": [round(pa.x, 4), round(pa.y, 4), 0], "dir": [1, 0, 0]},
             "b": {"pos": [round(pb.x, 4), round(pb.y, 4), 0], "dir": [0, 1, 0]}}
    return objs, ports


FW = 0.050      # door frame face
LEAF_W, LEAF_T = 0.040, 0.044
DOOR_GLASS = 0.010


def door_frame_profile():
    D = DEPTH / 2
    gd = 0.0015
    pts = [(0, -D), (0.012, -D), (0.012, -D + gd), (0.0145, -D + gd), (0.0145, -D), (FW, -D),
           (FW, D), (0.0145, D), (0.0145, D - gd), (0.012, D - gd), (0.012, D), (0, D)]
    r = [0.0015, 0.0003, 0.0003, 0.0003, 0.0003, 0.0025, 0.0025, 0.0003, 0.0003, 0.0003, 0.0003, 0.0015]
    return K.fillet_poly(pts, r, 2)


def leaf_profile(w, t, slot_w, slot_d=0.014, bead=0.010, step=0.0015):
    T = t / 2; G = slot_w / 2
    pts = [(0, -T), (w - bead, -T), (w - bead, -T + step), (w, -T + step), (w, -G), (w - slot_d, -G),
           (w - slot_d, G), (w, G), (w, T - step), (w - bead, T - step), (w - bead, T), (0, T)]
    r = [0.003, 0.0004, 0.0004, 0.0008, 0.0006, 0.0004, 0.0004, 0.0006, 0.0008, 0.0004, 0.0004, 0.003]
    return K.fillet_poly(pts, r, 2)


def door(width):
    x0, x1 = -width / 2, width / 2
    objs = []
    # fixed frame: jambs + head as one mitred U sweep (profile a = inwards, b = across the glass line)
    up = [Vector((x0, Y0, 0)), Vector((x0, Y0, H)), Vector((x1, Y0, H)), Vector((x1, Y0, 0))]
    objs.append(K.sweep("frame", door_frame_profile(), up, "black_metal", plane_n=(0, 1, 0)))
    # brush / bubble seal on the frame rebate
    seal = K.rrect(0.004, 0.014, 0.0015, 2, FW + 0.002, 0)
    up_in = [Vector((x0, Y0, 0)), Vector((x0, Y0, H)), Vector((x1, Y0, H)), Vector((x1, Y0, 0))]
    objs.append(K.sweep("seal", seal, up_in, "black_metal", plane_n=(0, 1, 0)))
    # leaf
    gap, gap_floor = 0.004, 0.009
    lx0, lx1 = x0 + FW + gap + 0.002, x1 - FW - gap - 0.002
    lz0, lz1 = gap_floor, H - FW - gap - 0.002
    loop = [Vector((lx0, Y0, lz0)), Vector((lx0, Y0, lz1)), Vector((lx1, Y0, lz1)), Vector((lx1, Y0, lz0))]
    objs.append(K.sweep("leaf", leaf_profile(LEAF_W, LEAF_T, DOOR_GLASS + 0.004), loop, "black_metal",
                        plane_n=(0, 1, 0), closed=True))
    gi = LEAF_W - 0.012
    objs.append(K.glass_pane("leaf_glass", (lx0 + gi, Y0), (lx1 - gi, Y0), lz0 + gi, lz1 - gi, DOOR_GLASS))
    # drop seal under the leaf, pivots top and bottom (hinge side = +X)
    objs.append(K.box("dropseal", (lx0 + 0.02, Y0 - 0.007, lz0 - 0.006), (lx1 - 0.02, Y0 + 0.007, lz0), "black_metal", 0.001))
    px = lx1 - 0.065
    objs.append(K.box("pivot_top", (px - 0.03, Y0 - 0.011, lz1), (px + 0.03, Y0 + 0.011, lz1 + gap + 0.002), "black_metal", 0.0008))
    objs.append(K.box("pivot_floor", (px - 0.06, Y0 - 0.032, 0), (px + 0.09, Y0 + 0.032, 0.003), "black_metal", 0.0012))
    objs.append(K.cylinder("pivot_pin", (px, Y0, 0.005), 0.010, 0.006, "z", "black_metal"))
    # D pull, both faces, on the lock side (-X), just inside the stile on the glass
    hx = lx0 + LEAF_W + 0.030
    for side in (-1, 1):
        objs += K.d_pull(f"pull{side}", hx, Y0 + side * DOOR_GLASS / 2, 1.10, 0.70, 0.068, bar=0.020, bend=0.008,
                         side=side)
    ports = {"a": {"pos": [x0, Y0, 0], "dir": [1, 0, 0]}, "b": {"pos": [x1, Y0, 0], "dir": [1, 0, 0]}}
    extra = {"door_clear_opening_m": round(lx1 - lx0, 3), "door_leaf_height_m": round(lz1 - lz0, 3),
             "hinge_side": "+X (centre pivot 65 mm from the leaf edge)", "handle": "D pull 700 mm, both faces, -X side"}
    return objs, ports, extra


def end_jamb(width=0.030):
    """Wall channel where a run meets a wall: glass side faces -X, wall side at +X."""
    D = DEPTH / 2; G = (GLASS + 0.008) / 2; hw = width / 2
    gd = 0.0015
    pts = [(-hw, -D), (hw, -D), (hw, D), (-hw, D), (-hw, G), (-hw + 0.016, G), (-hw + 0.016, -G), (-hw, -G)]
    r = [0.0025, 0.0005, 0.0005, 0.0025, 0.0008, 0.0006, 0.0006, 0.0008]
    plan = K.fillet_poly(pts, r, 2)
    objs = [K.extrude_plan("jamb", plan, (0, Y0), (1, 0, 0), (0, 1, 0), 0, H, "black_metal")]
    # shadow-line reveal against the wall
    objs.append(K.box("reveal", (hw - 0.004, Y0 - D + 0.006, 0.0), (hw, Y0 + D - 0.006, H), "black_metal", 0.0005))
    ports = {"a": {"pos": [-hw, Y0, 0], "dir": [1, 0, 0]}, "wall_face_x": hw}
    return objs, ports


def main():
    out_dir = HERE
    pieces = []

    def emit(variant, objs, ports, kind, extra=None):
        pid = f"f89.arch.glassfront9.{variant}"
        fn = pid + ".glb"
        dims, tris, slots, ob = K.finish(objs, pid, os.path.join(out_dir, fn))
        rec = {"id": pid, "file": fn, "size_m": list(dims), "material_slots": slots, "picture": PICTURE,
               "section": kind, "height_m": H, "frame_depth_m": DEPTH, "glass_centre_y_m": Y0,
               "glass_thickness_m": GLASS, "ports": ports, "tris": tris}
        if extra:
            rec.update(extra)
        pieces.append(rec)
        print("built", pid, dims, tris)
        K.reset()

    K.reset()
    for w in (1.20, 0.90, 0.60):
        objs, ports = straight(w)
        emit(f"straight_{int(round(w * 100)):03d}", objs, ports, "straight",
             {"width_m": w, "corner_radius_m": None, "curve_radius_m": None})
    for r, n in ((0.75, 28), (1.20, 36)):
        objs, ports = corner(r, n)
        emit(f"corner_r{int(round(r * 1000))}", objs, ports, "corner_90",
             {"width_m": round(r * math.pi / 2, 4), "corner_radius_m": r, "curve_radius_m": r, "turn_deg": 90,
              "note": "width_m is the arc length of the glass centre line; turns left (+X run to +Y run). "
                      "Profile is symmetric, so rotate 90 deg about Z for the opposite corner of the same office."})
    objs, ports, extra = door(1.10)
    extra.update({"width_m": 1.10, "corner_radius_m": None, "curve_radius_m": None})
    emit("door_110", objs, ports, "door_single", extra)
    objs, ports = end_jamb()
    emit("end_jamb", objs, ports, "wall_jamb", {"width_m": 0.030, "corner_radius_m": None, "curve_radius_m": None,
                                                "note": "U wall channel: glass enters from -X, +X face screws to the wall"})
    with open(os.path.join(out_dir, "catalog.json"), "w") as f:
        json.dump(pieces, f, indent=2)


if __name__ == "__main__":
    main()
