"""Floor 8 hallway office fronts, ONE STORY (job 73, kit89_glass8). Rebuild: bpyenv/bin/python build_glassfront8.py

Pictures: references/floor8-9/v2/floor8-stairs-view.png (layout) and floor8-offices.png (doors, mood).
Ryan: the stairs picture shows two stories of offices; build one story only. Height here is 3.00 m floor to top of
head (about 2.86 m of clear glass), never two stories.

Black aluminium storefront-style framing: 50 mm mullions (two snap-cover halves with a fine centre line), 90 mm
head and 80 mm base rail with glazing gaskets and shadow-line grooves, 12 mm glass, flat panes faceted along the
curve as in the picture. Full-height oak piers (vertical-grain veneer, set back behind black receiver channels so
a shadow reveal reads on each side, recessed black plinth) between the glass runs. Single and double glass doors
with a glazed transom, framed leaves and black D pulls on both faces.

Conventions: Z-up metres (glTF converts to Y-up). Frame back face at Y = 0, glass centre line at Y = -0.035, front
face at Y = -0.070 (faces -Y, the hallway). Bottom at Z = 0. Curved sections: their ends lie on the glass centre
line arc with radial end cuts, so sections of one radius chain into a smooth curve and a straight section placed on
the tangent meets a curved one exactly. Every section's ports are in catalog.json.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glasskit_lib as K
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
H = 3.00
DEPTH = 0.070
Y0 = -DEPTH / 2
GLASS = 0.012
HEAD_H, BASE_H = 0.090, 0.080
SLOT = GLASS + 0.008
WEB = 0.010
MUL_HW, MUL_D = 0.025, 0.060
GLASS_INSET = 0.006
PANE = 0.75                 # facet chord on curved runs
PICTURE = "references/floor8-9/v2/floor8-stairs-view.png; references/floor8-9/v2/floor8-offices.png"
Z = Vector((0, 0, 1))


def head_base(name, path, end_sides=None, z_top=H):
    objs = []
    hp = K.channel_profile(DEPTH, HEAD_H, SLOT, WEB)
    objs.append(K.sweep(name + "_head", [(a, z_top - b) for a, b in hp], path, "black_metal", end_sides=end_sides))
    bp = K.channel_profile(DEPTH, BASE_H, SLOT, WEB)
    objs.append(K.sweep(name + "_base", [(a, b) for a, b in bp], path, "black_metal", end_sides=end_sides))
    g0, g1 = GLASS / 2, SLOT / 2
    for sgn in (-1, 1):
        for which, zlip, dirn in (("h", z_top - HEAD_H, -1), ("b", BASE_H, 1)):
            z_in = zlip - dirn * 0.012
            z_out = zlip + dirn * 0.0018
            pts = [(sgn * g0, z_in), (sgn * g1, z_in), (sgn * g1, zlip), (sgn * (g0 + 0.0014), z_out), (sgn * g0, z_out)]
            prof = K.fillet_poly(pts, [0, 0, 0.0007, 0.0009, 0], 2)
            objs.append(K.sweep(f"{name}_gk{which}{sgn}", prof, path, "black_metal", end_sides=end_sides))
    return objs


def glass_z(z_top=H):
    return WEB + 0.005, z_top - WEB - 0.005


def half_mullion(name, origin, s_dir, n_dir, z0=BASE_H, z1=H - HEAD_H):
    plan = K.half_mullion_plan(MUL_HW, MUL_D, GLASS + 0.005, web=0.004, seam_chamfer=0.0010, r=0.0025)
    objs = [K.extrude_plan(name, plan, origin, s_dir, n_dir, z0 - 0.0005, z1 + 0.0005, "black_metal")]
    # glazing gasket beads where the glass enters the mullion, both faces
    S = Vector((s_dir[0], s_dir[1], 0)); N = Vector((n_dir[0], n_dir[1], 0))
    for sg in (-1, 1):
        gk = [(MUL_HW - 0.003, sg * GLASS / 2), (MUL_HW + 0.0015, sg * GLASS / 2),
              (MUL_HW + 0.0015, sg * (GLASS / 2 + 0.0016)), (MUL_HW - 0.003, sg * (GLASS / 2 + 0.0025))]
        gk = K.fillet_poly(gk, [0, 0, 0.0007, 0], 2)
        objs.append(K.extrude_plan(name + f"_gk{sg}", gk, origin, s_dir, n_dir, z0, z1, "black_metal"))
    return objs


def full_mullion(name, p, ta, tb, nd, z0=BASE_H, z1=H - HEAD_H):
    """One-piece intermediate mullion: both snap-cover halves (fine centre line) as a single closed section,
    each half square to its own pane, so the joint stays tight on a faceted curve."""
    half = K.half_mullion_plan(MUL_HW, MUL_D, GLASS + 0.005, web=0.004, seam_chamfer=0.0010, r=0.0025)
    P = Vector((p.x, p.y, 0))
    right = [P + tb * s + nd * n for (s, n) in half]
    left = [P + ta * s + nd * n for (s, n) in half]
    loop = right + left[::-1]
    pts = []
    for q in loop:
        if not pts or (q - pts[-1]).length > 1e-7:
            pts.append(q)
    if (pts[0] - pts[-1]).length < 1e-7:
        pts.pop()
    objs = [K.extrude_plan(name, [(q.x, q.y) for q in pts], (0, 0), (1, 0, 0), (0, 1, 0), z0 - 0.0005, z1 + 0.0005,
                           "black_metal")]
    for t in (ta, tb):
        for sg in (-1, 1):
            gk = [(MUL_HW - 0.003, sg * GLASS / 2), (MUL_HW + 0.0015, sg * GLASS / 2),
                  (MUL_HW + 0.0015, sg * (GLASS / 2 + 0.0016)), (MUL_HW - 0.003, sg * (GLASS / 2 + 0.0025))]
            gk = K.fillet_poly(gk, [0, 0, 0.0007, 0], 2)
            objs.append(K.extrude_plan(name + f"_gk{sg}", gk, (p.x, p.y), t, nd, z0, z1, "black_metal"))
    return objs


def run(points, end_sides, name="r"):
    """Glass run along a plan polyline: channels, flat panes per facet, split mullions at each vertex."""
    path = [Vector((p[0], p[1], 0)) for p in points]
    objs = head_base(name, path, end_sides)
    z0, z1 = glass_z()
    n = len(path)
    tans = [(path[i + 1] - path[i]).normalized() for i in range(n - 1)]
    for i in range(n - 1):
        a = path[i] + tans[i] * GLASS_INSET; b = path[i + 1] - tans[i] * GLASS_INSET
        objs.append(K.glass_pane(f"{name}_g{i}", (a.x, a.y), (b.x, b.y), z0, z1, GLASS))
    for i in range(n):
        p = path[i]
        if i == 0:
            nd = Vector(end_sides[0]) if end_sides else Z.cross(tans[0])
            objs += half_mullion(f"{name}_m{i}", (p.x, p.y), tans[0], nd)
        elif i == n - 1:
            nd = Vector(end_sides[1]) if end_sides else Z.cross(tans[-1])
            objs += half_mullion(f"{name}_m{i}", (p.x, p.y), -tans[-1], nd)
        else:
            nd = Z.cross((tans[i - 1] + tans[i]).normalized())
            objs += full_mullion(f"{name}_m{i}", p, -tans[i - 1], tans[i], nd)
    return objs


def straight(width, panes):
    xs = [-width / 2 + width * k / panes for k in range(panes + 1)]
    objs = run([(x, Y0) for x in xs], None)
    ports = {"a": {"pos": [-width / 2, Y0, 0], "dir": [1, 0, 0]}, "b": {"pos": [width / 2, Y0, 0], "dir": [1, 0, 0]}}
    return objs, ports


def curve(radius, panes, chord=PANE):
    th = 2 * math.asin(chord / (2 * radius))
    phi = th * panes
    c = Vector((0, Y0 + radius, 0))
    al = [-phi / 2 + phi * k / panes for k in range(panes + 1)]
    pts = [(c.x + radius * math.sin(a), c.y - radius * math.cos(a)) for a in al]
    sides = [(-math.sin(al[0]), math.cos(al[0]), 0), (-math.sin(al[-1]), math.cos(al[-1]), 0)]
    objs = run(pts, sides)
    r4 = lambda v: [round(x, 5) for x in v]
    ports = {"a": {"pos": r4([pts[0][0], pts[0][1], 0]), "dir": r4([math.cos(al[0]), math.sin(al[0]), 0])},
             "b": {"pos": r4([pts[-1][0], pts[-1][1], 0]), "dir": r4([math.cos(al[-1]), math.sin(al[-1]), 0])}}
    extra = {"curve_radius_m": radius, "turn_deg": round(math.degrees(phi), 3), "pane_chord_m": chord,
             "panes": panes, "width_m": round(radius * phi, 4),
             "note": "Glass centre line arc, centre at local (0, %.3f): bends towards +Y (convex to the -Y hallway). "
                     "Rotate 180 deg about Z for the other side of the hallway (the section is symmetric through the "
                     "glass). width_m is the arc length; chord between ports is %.4f m."
                     % (Y0 + radius, 2 * radius * math.sin(phi / 2))}
    return objs, ports, extra


# ------------------------------------------------------------------------------------------------ doors
FW = 0.060
LEAF_W, LEAF_T = 0.060, 0.050
DOOR_GLASS = 0.010
DOOR_H = 2.40          # top of leaf opening (transom bar above)
TRANSOM = 0.060


def frame_profile(fw, depth):
    D = depth / 2; gd = 0.0016
    pts = [(0, -D), (0.014, -D), (0.014, -D + gd), (0.0175, -D + gd), (0.0175, -D), (fw, -D),
           (fw, D), (0.0175, D), (0.0175, D - gd), (0.014, D - gd), (0.014, D), (0, D)]
    r = [0.0015, 0.0003, 0.0003, 0.0003, 0.0003, 0.003, 0.003, 0.0003, 0.0003, 0.0003, 0.0003, 0.0015]
    return K.fillet_poly(pts, r, 2)


def leaf_profile(w, t, slot_w, slot_d=0.016, bead=0.012, step=0.0018):
    T = t / 2; G = slot_w / 2
    pts = [(0, -T), (w - bead, -T), (w - bead, -T + step), (w, -T + step), (w, -G), (w - slot_d, -G),
           (w - slot_d, G), (w, G), (w, T - step), (w - bead, T - step), (w - bead, T), (0, T)]
    r = [0.0035, 0.0004, 0.0004, 0.0009, 0.0006, 0.0004, 0.0004, 0.0006, 0.0009, 0.0004, 0.0004, 0.0035]
    return K.fillet_poly(pts, r, 2)


def leaf(name, lx0, lx1, lz0, lz1, handle_x, pivot_x):
    objs = []
    loop = [Vector((lx0, Y0, lz0)), Vector((lx0, Y0, lz1)), Vector((lx1, Y0, lz1)), Vector((lx1, Y0, lz0))]
    objs.append(K.sweep(name, leaf_profile(LEAF_W, LEAF_T, DOOR_GLASS + 0.004), loop, "black_metal",
                        plane_n=(0, 1, 0), closed=True))
    gi = LEAF_W - 0.014
    objs.append(K.glass_pane(name + "_g", (lx0 + gi, Y0), (lx1 - gi, Y0), lz0 + gi, lz1 - gi, DOOR_GLASS))
    objs.append(K.box(name + "_ds", (lx0 + 0.02, Y0 - 0.008, lz0 - 0.007), (lx1 - 0.02, Y0 + 0.008, lz0), "black_metal", 0.001))
    objs.append(K.box(name + "_pt", (pivot_x - 0.03, Y0 - 0.012, lz1), (pivot_x + 0.03, Y0 + 0.012, lz1 + 0.006), "black_metal", 0.0008))
    objs.append(K.box(name + "_pf", (pivot_x - 0.06, Y0 - 0.034, 0), (pivot_x + 0.06, Y0 + 0.034, 0.003), "black_metal", 0.0012))
    objs.append(K.cylinder(name + "_pp", (pivot_x, Y0, 0.005), 0.011, 0.006, "z", "black_metal"))
    for side in (-1, 1):
        objs += K.d_pull(f"{name}_pull{side}", handle_x, Y0 + side * LEAF_T / 2, 1.05, 0.42, 0.062, bar=0.020,
                         bend=0.007, side=side)
    return objs


def door(width, double):
    x0, x1 = -width / 2, width / 2
    objs = []
    U = [Vector((x0, Y0, 0)), Vector((x0, Y0, H)), Vector((x1, Y0, H)), Vector((x1, Y0, 0))]
    objs.append(K.sweep("frame", frame_profile(FW, DEPTH), U, "black_metal", plane_n=(0, 1, 0)))
    # transom bar (same section as the frame, horizontal) and transom glass with gaskets
    tb = [Vector((x0 + FW, Y0, DOOR_H + TRANSOM / 2)), Vector((x1 - FW, Y0, DOOR_H + TRANSOM / 2))]
    D, T2, gd = DEPTH / 2, TRANSOM / 2, 0.0016
    tp = [(-D, -T2), (D, -T2), (D, -0.002), (D - gd, -0.002), (D - gd, 0.002), (D, 0.002), (D, T2),
          (-D, T2), (-D, 0.002), (-D + gd, 0.002), (-D + gd, -0.002), (-D, -0.002)]
    tr = [0.003, 0.003, 0.0003, 0.0003, 0.0003, 0.0003, 0.003, 0.003, 0.0003, 0.0003, 0.0003, 0.0003]
    tprof = K.fillet_poly(tp, tr, 2)
    objs.append(K.sweep("transom", [(a, DOOR_H + T2 + b) for a, b in tprof],
                        [Vector((x0 + FW - 0.0005, Y0, 0)), Vector((x1 - FW + 0.0005, Y0, 0))], "black_metal"))
    tz0, tz1 = DOOR_H + TRANSOM - 0.012, H - FW + 0.012
    objs.append(K.glass_pane("transom_g", (x0 + FW - 0.012, Y0), (x1 - FW + 0.012, Y0), tz0, tz1, GLASS))
    for sg in (-1, 1):
        for zz, d in ((DOOR_H + TRANSOM, 1), (H - FW, -1)):
            objs.append(K.box(f"tgk{sg}{d}", (x0 + FW, Y0 + sg * GLASS / 2 - (0.0018 if sg < 0 else 0),
                                              min(zz, zz + d * 0.002)),
                              (x1 - FW, Y0 + sg * GLASS / 2 + (0.0018 if sg > 0 else 0), max(zz, zz + d * 0.002)),
                              "black_metal", 0.0005))
    seal = K.rrect(0.004, 0.016, 0.0015, 2, FW + 0.002, 0)
    objs.append(K.sweep("seal", seal, U, "black_metal", plane_n=(0, 1, 0)))
    gap = 0.004
    oz0, oz1 = 0.009, DOOR_H - gap
    ox0, ox1 = x0 + FW + gap + 0.002, x1 - FW - gap - 0.002
    if double:
        mid = 0.0
        objs += leaf("leafL", ox0, mid - 0.002, oz0, oz1, mid - 0.002 - LEAF_W - 0.03, ox0 + 0.065)
        objs += leaf("leafR", mid + 0.002, ox1, oz0, oz1, mid + 0.002 + LEAF_W + 0.03, ox1 - 0.065)
        # astragal on the meeting stiles
        objs.append(K.box("astragal", (-0.004, Y0 - LEAF_T / 2 - 0.003, oz0 + 0.02), (0.004, Y0 - LEAF_T / 2 + 0.001, oz1 - 0.02), "black_metal", 0.0008))
    else:
        objs += leaf("leaf", ox0, ox1, oz0, oz1, ox0 + LEAF_W + 0.03, ox1 - 0.065)
    ports = {"a": {"pos": [x0, Y0, 0], "dir": [1, 0, 0]}, "b": {"pos": [x1, Y0, 0], "dir": [1, 0, 0]}}
    extra = {"door_clear_opening_m": round(ox1 - ox0, 3), "door_leaf_height_m": round(oz1 - oz0, 3),
             "transom": f"glazed transom above {DOOR_H} m", "leaves": 2 if double else 1,
             "handle": "D pull 420 mm, both faces" + (", at the meeting stiles" if double else ", -X (lock) side"),
             "hinge_side": "outer jambs (centre pivots)" if double else "+X (centre pivot 65 mm from leaf edge)"}
    return objs, ports, extra


# ------------------------------------------------------------------------------------------------ oak pier / jamb
def receiver(name, x_glass_side, s_sign, z0=0.0, z1=H, width=0.014):
    """Black U receiver channel (plan) that takes the neighbouring glass; s_sign points from the seam into it."""
    D = DEPTH / 2; G = (GLASS + 0.008) / 2
    pts = [(0, -D), (width, -D), (width, D), (0, D), (0, G), (width * 0.75, G), (width * 0.75, -G), (0, -G)]
    r = [0.0025, 0.0005, 0.0005, 0.0025, 0.0008, 0.0006, 0.0006, 0.0008]
    plan = K.fillet_poly(pts, r, 2)
    return K.extrude_plan(name, plan, (x_glass_side, Y0), (s_sign, 0, 0), (0, 1, 0), z0, z1, "black_metal")


def oak_pier(width, depth=0.150):
    x0, x1 = -width / 2, width / 2
    rw = 0.014
    objs = [receiver("recA", x0, 1), receiver("recB", x1, -1)]
    reveal = 0.008
    ox0, ox1 = x0 + rw + reveal, x1 - rw - reveal
    yb0, yb1 = Y0 - depth / 2, Y0 + depth / 2
    plinth = 0.060
    # oak cladding: two faces + the body, as one bevelled block (veneered MDF core reads as solid oak)
    objs.append(K.box("oak", (ox0, yb0, plinth), (ox1, yb1, H - 0.012), "oak", 0.003, 3))
    # recessed black shadow-gap plinth and top shadow gap
    objs.append(K.box("plinth", (ox0 + 0.010, yb0 + 0.010, 0), (ox1 - 0.010, yb1 - 0.010, plinth), "black_metal", 0.0015))
    objs.append(K.box("topgap", (ox0 + 0.010, yb0 + 0.010, H - 0.012), (ox1 - 0.010, yb1 - 0.010, H), "black_metal", 0.0015))
    # black reveal backer behind each side gap (so the gap reads as a dark shadow line, not a see-through slot)
    for sx, xa, xb in (("A", x0 + rw - 0.001, ox0 + 0.004), ("B", ox1 - 0.004, x1 - rw + 0.001)):
        objs.append(K.box("rv" + sx, (xa, Y0 - DEPTH / 2 + 0.010, 0), (xb, Y0 + DEPTH / 2 - 0.010, H), "black_metal", 0.0008))
    ports = {"a": {"pos": [x0, Y0, 0], "dir": [1, 0, 0]}, "b": {"pos": [x1, Y0, 0], "dir": [1, 0, 0]}}
    extra = {"pier_depth_m": depth, "proud_of_frame_each_face_m": round((depth - DEPTH) / 2, 3),
             "note": "Full-height oak pier between glass runs; black receiver channels each side take the "
                     "neighbouring glass; 8 mm shadow reveals and a recessed 60 mm black plinth."}
    return objs, ports, extra


def end_jamb(width=0.030):
    D = DEPTH / 2; G = (GLASS + 0.008) / 2; hw = width / 2
    pts = [(-hw, -D), (hw, -D), (hw, D), (-hw, D), (-hw, G), (-hw + 0.016, G), (-hw + 0.016, -G), (-hw, -G)]
    r = [0.0025, 0.0005, 0.0005, 0.0025, 0.0008, 0.0006, 0.0006, 0.0008]
    plan = K.fillet_poly(pts, r, 2)
    objs = [K.extrude_plan("jamb", plan, (0, Y0), (1, 0, 0), (0, 1, 0), 0, H, "black_metal")]
    objs.append(K.box("reveal", (hw - 0.004, Y0 - D + 0.008, 0.0), (hw, Y0 + D - 0.008, H), "black_metal", 0.0005))
    ports = {"a": {"pos": [-hw, Y0, 0], "dir": [1, 0, 0]}, "wall_face_x": hw}
    return objs, ports


def main():
    pieces = []

    def emit(variant, objs, ports, kind, extra=None):
        pid = f"f89.arch.glassfront8.{variant}"
        fn = pid + ".glb"
        dims, tris, slots, ob = K.finish(objs, pid, os.path.join(HERE, fn))
        rec = {"id": pid, "file": fn, "size_m": list(dims), "material_slots": slots, "picture": PICTURE,
               "section": kind, "height_m": H, "stories": 1, "frame_depth_m": DEPTH, "glass_centre_y_m": Y0,
               "glass_thickness_m": GLASS, "ports": ports, "tris": tris,
               "width_m": None, "corner_radius_m": None, "curve_radius_m": None}
        if extra:
            rec.update(extra)
        pieces.append(rec)
        print("built", pid, dims, tris)
        K.reset()

    K.reset()
    for w, n in ((0.75, 1), (1.00, 1), (1.50, 2)):
        objs, ports = straight(w, n)
        emit(f"straight_{int(round(w * 100)):03d}", objs, ports, "straight", {"width_m": w, "panes": n})
    for r in (8.0, 14.0):
        objs, ports, extra = curve(r, 3)
        emit(f"curve_r{int(r * 1000)}", objs, ports, "curved", extra)
    objs, ports, extra = door(1.00, False)
    extra["width_m"] = 1.00
    emit("door_single_100", objs, ports, "door_single", extra)
    objs, ports, extra = door(1.80, True)
    extra["width_m"] = 1.80
    emit("door_double_180", objs, ports, "door_double", extra)
    for w in (0.60, 0.40):
        objs, ports, extra = oak_pier(w)
        extra["width_m"] = w
        emit(f"oak_pier_{int(round(w * 100)):03d}", objs, ports, "oak_pier", extra)
    objs, ports = end_jamb()
    emit("end_jamb", objs, ports, "wall_jamb", {"width_m": 0.030,
                                                "note": "U wall channel: glass enters from -X, +X face fixes to the wall"})
    with open(os.path.join(HERE, "catalog.json"), "w") as f:
        json.dump(pieces, f, indent=2)


if __name__ == "__main__":
    main()
