"""Job 78 kit89_cove: wavy cove ceiling sections at floor 9's slab edge
(floor8-stairs-view.png, floor9-open-seating.png).
Run: bpyenv/bin/python build_cove.py <out_dir>

One plaster section profile, swept along a straight line or an arc:
  - soffit underside (Z=0) = the lower, hallway-side ceiling, joining the hallway ceiling at the back face (Y=0)
  - a soft rolled nose (110 mm radius) into a gently bellied fascia facing the open side (-Y)
  - a rounded lip, then a recessed slot holding a warm LED line (slot `led`), lighting the fascia and the
    upper ceiling
  - a short flange of the upper ceiling (underside at Z=0.515) so the slot is self-contained; its front
    edge joins the upper ceiling.
Sections share the identical profile and their end planes are exactly perpendicular to the run, so any
two sections chain with no step: put the next section's start anchor on the previous end anchor."""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import f89kit as K

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))

Z_LIP = 0.44          # top of the fascia lip
Z_CEIL = 0.515        # underside of the upper-ceiling flange
Z_TOP = 0.545         # top of the piece
N_FACE = 0.48         # fascia face offset from the back plane (at top and bottom)
BELLY = 0.035         # how far the fascia bellies out mid-height
N_SLOT = 0.40         # slot back wall
N_TIP = 0.70          # front edge of the flange
R_NOSE = 0.11
LED_N, LED_Z, LED_H = 0.012, 0.478, 0.020   # LED bar: proud of slot wall, centre height, height


def profile():
    pts = [(0.0, 0.0), (N_FACE, 0.0), (N_FACE + BELLY, Z_LIP * 0.5), (N_FACE, Z_LIP), (N_SLOT, Z_LIP),
           (N_SLOT, Z_CEIL), (N_TIP, Z_CEIL), (N_TIP, Z_TOP), (0.0, Z_TOP)]
    rad = [0.003, R_NOSE, 0.6, 0.016, 0.006, 0.006, 0.002, 0.002, 0.003]
    return K.fillet(pts, rad, seg_len=0.006, min_seg=3, max_seg=20)


def led_profile():
    z0, z1 = LED_Z - LED_H / 2, LED_Z + LED_H / 2
    return K.fillet([(N_SLOT - 0.002, z0), (N_SLOT + LED_N, z0), (N_SLOT + LED_N, z1), (N_SLOT - 0.002, z1)],
                    [0.0, 0.004, 0.004, 0.0], seg_len=0.002, min_seg=3, max_seg=4)


def path(kind, R, ang_deg, L):
    """Back-line path, travelling +X, centred on X=0 (mid point at the origin).
    Returns points, exact unit normals toward the front, start/end anchors (x, y, yaw_deg)."""
    if kind == "straight":
        n = max(2, int(L / 0.1)) + 1
        xs = np.linspace(-L / 2, L / 2, n)
        pts = [(x, 0.0) for x in xs]; nrm = [(0.0, -1.0)] * n
        return pts, nrm, (-L / 2, 0.0, 0.0), (L / 2, 0.0, 0.0), L
    th = math.radians(ang_deg); n = max(8, int(math.ceil(ang_deg / 1.25))) + 1
    phis = np.linspace(-th / 2, th / 2, n)
    if kind == "convex":   # centre at (0, +R); front (-Y) is the outer, bulging side
        pts = [(R * math.sin(p), R - R * math.cos(p)) for p in phis]
        nrm = [(math.sin(p), -math.cos(p)) for p in phis]
        s = (pts[0][0], pts[0][1], -ang_deg / 2); e = (pts[-1][0], pts[-1][1], ang_deg / 2)
    else:                  # concave: centre at (0, -R); front is the inner side
        pts = [(R * math.sin(p), -R + R * math.cos(p)) for p in phis]
        nrm = [(-math.sin(p), -math.cos(p)) for p in phis]
        s = (pts[0][0], pts[0][1], ang_deg / 2); e = (pts[-1][0], pts[-1][1], -ang_deg / 2)
    return pts, nrm, s, e, R * th


def build(kind, R=0.0, ang=0.0, L=0.0):
    tag = {"straight": f"straight_{int(round(L * 100)):03d}", "convex": f"convex_r{int(R * 1000)}",
           "concave": f"concave_r{int(R * 1000)}"}[kind]
    name = f"f89.arch.cove.{tag}"
    K.reset()
    mats = [K.mat_plaster(), K.mat_led()]
    md = K.MeshData()
    pts, nrm, s, e, length = path(kind, R, ang, L)
    # u starts at 0 on every section's start so seams in tiled runs match the back-line length
    K.sweep(md, pts, False, profile(), 0, caps=True, miters=nrm)
    K.sweep(md, pts, False, led_profile(), 1, caps=True, miters=nrm)
    ob = K.build_object(name, md, mats, sharp_deg=35)
    size = K.export_glb(ob, os.path.join(OUT, name + ".glb"))
    tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    vs = np.array([v.co[:] for v in ob.data.vertices])
    ext = (vs.max(0) - vs.min(0)).round(3).tolist()
    print(name, "tris", tris, "bytes", size, "size", ext)
    sign = {"straight": 0, "convex": 1, "concave": -1}[kind]
    ent = {"id": name, "file": name + ".glb", "size_m": ext, "material_slots": ["plaster_white", "led"],
           "picture": ["floor8-stairs-view.png", "floor9-open-seating.png"], "bend": kind,
           "length_m": round(length, 4), "length_note": "measured along the back line (Y=0 plane, Z=0)",
           "radius_m": round(R, 4) if R else None,
           "radius_led_m": round(R + sign * (N_SLOT + LED_N), 4) if R else None,
           "radius_fascia_m": round(R + sign * N_FACE, 4) if R else None,
           "angle_deg": ang if R else 0,
           "start_anchor": {"xyz_m": [round(s[0], 5), round(s[1], 5), 0.0], "yaw_deg": round(s[2], 4)},
           "end_anchor": {"xyz_m": [round(e[0], 5), round(e[1], 5), 0.0], "yaw_deg": round(e[2], 4)},
           "tris": tris}
    return ent


if __name__ == "__main__":
    cat = [build("straight", L=1.2), build("straight", L=0.6)]
    for R, ang in ((1.2, 45.0), (2.0, 30.0), (4.0, 15.0)):
        cat.append(build("convex", R, ang)); cat.append(build("concave", R, ang))
    common = {"profile": {"soffit_underside_z_m": 0.0, "fascia_lip_z_m": Z_LIP, "upper_ceiling_underside_z_m": Z_CEIL,
                          "top_z_m": Z_TOP, "fascia_face_from_back_m": N_FACE, "flange_front_from_back_m": N_TIP,
                          "led_slot": {"opening_m": round(Z_CEIL - Z_LIP, 3), "depth_m": round(N_FACE - N_SLOT, 3)}},
              "placement": "Ceiling edge piece. Model axes (Blender, Z up): the back face is the plane Y=0 at the "
                           "section's middle; Z=0 is the underside of the lower (hallway) ceiling, which meets the "
                           "back face; the open side faces -Y and the upper ceiling's underside is Z=0.515 at the "
                           "flange's front edge. Chain sections by putting each start_anchor (on the back line, "
                           "Z=0, yaw = run direction measured from +X) on the previous end_anchor. convex = the "
                           "fascia bulges toward the open side; concave = it curves away. Alternate them for the "
                           "wave."}
    for c in cat:
        c.update(common)
    json.dump(cat, open(os.path.join(OUT, "catalog.json"), "w"), indent=2)
