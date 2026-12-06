"""Photoreal pass over the rest of Katrina's pieces.

Builds each piece straight from piece_specs.py (same parts, sizes, pivots
and -Y fronts), then upgrades it: bevelled edges, smooth high-poly round
parts, procedural materials per palette name, leaf clusters in place of the
green spheres, and real light from anything that glows.

usage: python hq_all.py OUTDIR RES SAMPLES SPECS_DIR [piece ...]
"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
SPECS_DIR = sys.argv.pop(4)
sys.path.insert(0, HERE); sys.path.insert(0, SPECS_DIR)
import bpy, bmesh
from mathutils import Vector
import hq_pieces as H
import piece_specs as S

DONE = {"kt.furn.desk.standard", "kt.furn.chair.task", "kt.furn.shelf.builtin", "kt.furn.lamp.floor"}


# ---------------------------------------------------------------- materials
def _noise_color(name, color, var=0.18, scale=6.0, rough=0.6, bump=0.15, dist=0.0008,
                 sheen=0.0, coat=0.0, metallic=0.0, bscale=None):
    if name in H.MATS: return H.MATS[name]
    m, nt, n, l, b = H._new(name)
    v = H.coords(n, l, (1, 1, 1))
    nz = H.node(n, "ShaderNodeTexNoise", Scale=scale, Detail=8.0, Roughness=0.6)
    l.new(v, nz.inputs["Vector"])
    r = H.ramp(n, [(0.3, tuple(c * (1 - var) for c in color)), (0.7, tuple(min(1, c * (1 + var)) for c in color))])
    l.new(nz.outputs["Fac"], r.inputs["Fac"]); l.new(r.outputs["Color"], b.inputs["Base Color"])
    if bump:
        fine = H.node(n, "ShaderNodeTexNoise", Scale=bscale or 260.0, Detail=4.0)
        l.new(v, fine.inputs["Vector"])
        H.bump_into(n, l, b, fine.outputs["Fac"], bump, dist)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.15
    H.MATS[name] = m
    return m


def fabric(name, color, bump=0.45):
    if name in H.MATS: return H.MATS[name]
    m, nt, n, l, b = H._new(name)
    v = H.coords(n, l, (1, 1, 1))
    nz = H.node(n, "ShaderNodeTexNoise", Scale=4.0, Detail=6.0)
    l.new(v, nz.inputs["Vector"])
    r = H.ramp(n, [(0.3, tuple(c * 0.85 for c in color)), (0.7, tuple(min(1, c * 1.12) for c in color))])
    l.new(nz.outputs["Fac"], r.inputs["Fac"]); l.new(r.outputs["Color"], b.inputs["Base Color"])
    w1 = n.new("ShaderNodeTexWave"); w1.inputs["Scale"].default_value = 420.0; w1.bands_direction = "X"
    w2 = n.new("ShaderNodeTexWave"); w2.inputs["Scale"].default_value = 420.0; w2.bands_direction = "Y"
    l.new(v, w1.inputs["Vector"]); l.new(v, w2.inputs["Vector"])
    mx = H.node(n, "ShaderNodeMath"); mx.operation = "MAXIMUM"
    l.new(w1.outputs["Fac"], mx.inputs[0]); l.new(w2.outputs["Fac"], mx.inputs[1])
    H.bump_into(n, l, b, mx.outputs[0], bump, 0.0006)
    b.inputs["Roughness"].default_value = 0.95
    b.inputs["Sheen Weight"].default_value = 0.2
    b.inputs["Sheen Roughness"].default_value = 0.5
    H.MATS[name] = m
    return m


def globe_mat(name):
    if name in H.MATS: return H.MATS[name]
    m, nt, n, l, b = H._new(name)
    v = H.coords(n, l, (1, 1, 1))
    nz = H.node(n, "ShaderNodeTexNoise", Scale=9.0, Detail=10.0, Roughness=0.62)
    l.new(v, nz.inputs["Vector"])
    r = H.ramp(n, [(0.50, (0.05, 0.16, 0.33)), (0.53, (0.42, 0.40, 0.24)), (0.62, (0.20, 0.30, 0.12)), (0.72, (0.55, 0.47, 0.30))])
    l.new(nz.outputs["Fac"], r.inputs["Fac"]); l.new(r.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.35
    b.inputs["Coat Weight"].default_value = 0.6
    b.inputs["Coat Roughness"].default_value = 0.08
    H.MATS[name] = m
    return m


def leaf_mat(seed=0):
    name = "leaf"
    if name in H.MATS: return H.MATS[name]
    m, nt, n, l, b = H._new(name)
    oi = n.new("ShaderNodeObjectInfo")
    v = H.coords(n, l, (1, 1, 1))
    nz = H.node(n, "ShaderNodeTexNoise", Scale=30.0, Detail=4.0)
    l.new(v, nz.inputs["Vector"])
    r = H.ramp(n, [(0.25, (0.025, 0.075, 0.018)), (0.55, (0.06, 0.16, 0.035)), (0.8, (0.12, 0.24, 0.05))])
    l.new(nz.outputs["Fac"], r.inputs["Fac"]); l.new(r.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.42
    b.inputs["Coat Weight"].default_value = 0.25
    b.inputs["Coat Roughness"].default_value = 0.25
    b.inputs["Subsurface Weight"].default_value = 0.15
    b.inputs["Subsurface Radius"].default_value = (0.02, 0.05, 0.01)
    H.MATS[name] = m
    return m


SOLID_OVERRIDES = {
    "black_steel": lambda: H.simple("black_steel", (0.03, 0.03, 0.034), metallic=0.75, rough=0.38, coat=0.25),
    "aluminum": lambda: H.brushed("aluminum", (0.80, 0.81, 0.83), 0.22),
    "chrome": lambda: H.simple("chrome", (0.92, 0.92, 0.94), metallic=1.0, rough=0.06),
    "brass": lambda: H.brushed("brass", (0.80, 0.60, 0.30), 0.24),
    "gold": lambda: H.brushed("gold", (0.92, 0.70, 0.32), 0.16),
    "mirror_glass": lambda: H.simple("mirror_glass", (0.92, 0.94, 0.95), metallic=1.0, rough=0.02),
    "leather_black": lambda: H.leather("leather_black", (0.018, 0.017, 0.016), rough=0.5, coat=0.05),
    "screen_black": lambda: H.simple("screen_black", (0.006, 0.007, 0.009), rough=0.04, coat=1.0,
                                     emit=(0.05, 0.08, 0.16), estr=0.06),
    "lamp_glow": lambda: H.simple("lamp_glow", (0.95, 0.90, 0.80), rough=0.6, transmission=0.0,
                                  emit=(1.0, 0.82, 0.55), estr=6.0, subsurface=0.3),
    "ceramic_white": lambda: _noise_color("ceramic_white", (0.86, 0.85, 0.82), var=0.03, rough=0.22, coat=0.7, bump=0.05),
    "ceramic_charcoal": lambda: _noise_color("ceramic_charcoal", (0.05, 0.05, 0.055), var=0.08, rough=0.32, coat=0.5, bump=0.06),
    "terra": lambda: _noise_color("terra", (0.42, 0.20, 0.11), var=0.22, scale=14, rough=0.88, bump=0.4, bscale=120),
    "rubber_black": lambda: _noise_color("rubber_black", (0.02, 0.02, 0.02), var=0.1, rough=0.85, bump=0.2),
    "globe_blue": lambda: globe_mat("globe_blue"),
    "rug_teal": lambda: fabric("rug_teal", (0.06, 0.16, 0.16), bump=0.8),
}

def mat_for(name, axis="X"):
    if name in ("walnut",):
        return H.wood("walnut", axis)
    if name == "walnut_light":
        return H.wood("walnut_light", axis, dark=(0.10, 0.05, 0.025), light=(0.32, 0.17, 0.08), coat=0.3)
    if name in ("oak", "wood_oak"):
        return H.wood("oak", axis, dark=(0.22, 0.13, 0.06), light=(0.52, 0.36, 0.19), coat=0.18)
    if name in SOLID_OVERRIDES:
        return SOLID_OVERRIDES[name]()
    spec = S.MATERIALS.get(name, {"color": [0.5, 0.5, 0.5], "metallic": 0.0, "roughness": 0.6})
    col = tuple(spec["color"])
    if name.startswith("fabric_"):
        return fabric(name, tuple(c * 0.6 for c in col))
    if name.startswith("book_"):
        return _noise_color(name, tuple(c * 0.8 for c in col), var=0.15, rough=0.7, bump=0.3, sheen=0.2)
    if spec.get("emissive"):
        return H.simple(name, col, rough=spec["roughness"], emit=tuple(spec["emissive"]), estr=4.0)
    if spec["metallic"] > 0.5:
        return H.brushed(name, col, max(0.12, spec["roughness"]))
    if any(k in name for k in ("canvas", "watercolor", "paper", "whiteboard", "clock_face", "hockey_white", "moon", "stone")):
        return _noise_color(name, col, var=0.08, rough=spec["roughness"], bump=0.12, bscale=500)
    return _noise_color(name, col, var=0.07, rough=spec["roughness"], bump=0.06, coat=0.15)


# ---------------------------------------------------------------- geometry
def foliage(name, r, loc, seed):
    rnd = random.Random(seed)
    bm = bmesh.new()
    n = int(max(60, 1400 * (r / 0.25) ** 2))
    L = r * 0.42
    up = Vector((0, 0, 1))
    for _ in range(n):
        u = rnd.uniform(-0.45, 1.0); th = rnd.uniform(0, 2 * math.pi); s = math.sqrt(max(0, 1 - u * u))
        d = Vector((s * math.cos(th), s * math.sin(th), u))
        base = Vector(loc) + d * r * rnd.uniform(0.35, 0.92)
        ax = (d + up * rnd.uniform(0.2, 0.9)).normalized()
        side = ax.cross(Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))).normalized()
        nrm = ax.cross(side)
        ln = L * rnd.uniform(0.65, 1.2); w = ln * rnd.uniform(0.32, 0.45)
        curl = ln * rnd.uniform(0.04, 0.12)
        p0 = base
        p1 = base + ax * ln * 0.42 + side * w / 2 + nrm * curl
        p2 = base + ax * ln - nrm * curl * 0.6
        p3 = base + ax * ln * 0.42 - side * w / 2 + nrm * curl
        p4 = base + ax * ln * 0.5 - nrm * curl * 0.2
        vs = [bm.verts.new(p) for p in (p0, p1, p2, p3, p4)]
        for a, c in ((0, 1), (1, 2), (2, 3), (3, 0)):
            bm.faces.new((vs[a], vs[c], vs[4]))
    ob = H._obj(name, bm, leaf_mat())
    return ob


def lift(z):
    for ob in bpy.context.scene.objects:
        if ob.type in {"MESH", "CURVE", "LIGHT"} and not ob.parent:
            ob.location.z += z


def build(piece):
    glow = []
    for i, p in enumerate(piece["parts"]):
        nm = f"{p['material']}_{i}"
        rot = tuple(p.get("rot", (0, 0, 0)))
        if p["shape"] == "box":
            sx, sy, sz = p["size"]
            axis = "XYZ"[max(range(3), key=lambda k: p["size"][k])]
            t = min(p["size"])
            bev = min(0.004, t * 0.22)
            if p["material"] == "rug_teal":
                bev = 0.006
            H.box(nm, (sx, sy, sz), tuple(p["pos"]), mat_for(p["material"], axis), bevel=bev, rot=rot)
        elif p["shape"] == "cylinder":
            r, h = p["radius"], p["height"]
            bev = min(0.002, 0.2 * min(r, h))
            H.cyl(nm, r, h, tuple(p["pos"]), mat_for(p["material"], "Z" if h > 2 * r else "X"),
                  segs=max(48, p.get("segments", 24) * 2), rot=rot, bevel=bev)
        elif p["shape"] == "sphere":
            if p["material"] == "plant_green":
                foliage(nm, p["radius"], p["pos"], seed=i * 31 + len(piece["id"]))
            else:
                H.sphere(nm, p["radius"], tuple(p["pos"]), mat_for(p["material"]))
        if p["material"] in ("lamp_glow",) or S.MATERIALS.get(p["material"], {}).get("emissive") and p["material"] != "screen_black":
            size = p.get("size") or [p.get("radius", 0.05) * 2] * 3
            glow.append((Vector(p["pos"]), max(size), p["material"]))
    return glow


def add_glow_lights(glow, dz):
    for pos, sz, mname in glow:
        L = bpy.data.lights.new("glow", "POINT")
        L.energy = 25 if mname == "lamp_glow" else 1.5
        L.shadow_soft_size = sz * 0.3
        L.color = (1.0, 0.82, 0.58) if mname == "lamp_glow" else tuple(S.MATERIALS[mname]["emissive"])
        o = H.link(bpy.data.objects.new("glow", L)); o.location = pos + Vector((0, 0, dz - (sz * 0.75 if mname == 'lamp_glow' else 0)))


# ------------------------------------------------------- hand rebuilds
def guest_chair():
    W = H.wood("walnut", "Z"); Wx = H.wood("walnut", "X"); F = mat_for("fabric_navy")
    for sx in (-1, 1):
        for sy in (-1, 1):
            H.cyl(f"leg{sx}{sy}", 0.019, 0.40, (0.20 * sx, 0.18 * sy, 0.20), W, r2=0.014, segs=40)
            H.cyl(f"foot{sx}{sy}", 0.0145, 0.006, (0.20 * sx, 0.18 * sy, 0.003), mat_for("brass"), segs=32)
    H.box("rail_f", (0.42, 0.025, 0.05), (0, -0.18, 0.375), Wx, bevel=0.004)
    H.box("rail_b", (0.42, 0.025, 0.05), (0, 0.18, 0.375), Wx, bevel=0.004)
    H.box("rail_l", (0.025, 0.36, 0.05), (-0.20, 0, 0.375), H.wood("walnut", "Y"), bevel=0.004)
    H.box("rail_r", (0.025, 0.36, 0.05), (0.20, 0, 0.375), H.wood("walnut", "Y"), bevel=0.004)
    H.cushion("seat", (0.48, 0.46, 0.08), (0, 0, 0.44), F, bulge=0.018, sag=0.008, seed=3)
    for sx in (-1, 1):
        H.box(f"post{sx}", (0.03, 0.03, 0.52), (0.215 * sx, 0.205, 0.66), W, bevel=0.005, rot=(-6, 0, 0))
        H.box(f"arm{sx}", (0.05, 0.40, 0.025), (0.245 * sx, 0.01, 0.64), H.wood("walnut", "Y"), bevel=0.008)
        H.cyl(f"armpost{sx}", 0.012, 0.20, (0.245 * sx, -0.16, 0.54), W, segs=32)
    H.cushion("back", (0.42, 0.07, 0.40), (0, 0.21, 0.70), F, bulge=0.012, seed=5, rot=(-6, 0, 0))
    return []


def monitor():
    D = mat_for("black_steel"); A = mat_for("aluminum")
    H.box("base", (0.26, 0.19, 0.012), (0, 0.01, 0.006), A, bevel=0.005)
    H.box("neck", (0.06, 0.025, 0.24), (0, 0.035, 0.13), A, bevel=0.008, rot=(-4, 0, 0))
    H.box("housing", (0.62, 0.03, 0.36), (0, 0.012, 0.34), D, bevel=0.01, seg=5)
    H.box("bezel", (0.615, 0.004, 0.355), (0, -0.0035, 0.34), H.simple("bezel", (0.01, 0.01, 0.012), rough=0.35), bevel=0.001)
    scr = H.simple("panel", (0.004, 0.005, 0.007), rough=0.03, coat=1.0, emit=(0.18, 0.24, 0.34), estr=0.35)
    H.box("screen", (0.596, 0.002, 0.326), (0, -0.0062, 0.346), scr, bevel=0.0005)
    return []


def desk_lamp():
    D = mat_for("black_steel"); B = mat_for("brass")
    H.cyl("base", 0.11, 0.022, (0, 0, 0.011), D, bevel=0.006, segs=96)
    H.cyl("collar", 0.022, 0.03, (0, 0, 0.035), B, segs=48)
    H.cyl("pole", 0.009, 0.42, (0, 0, 0.23), B, segs=32)
    H.cyl("knuckle", 0.016, 0.03, (0, 0, 0.44), B, rot=(90, 0, 0), segs=40)
    H.cyl("arm", 0.008, 0.33, (0.165, 0, 0.44), B, rot=(0, 90, 0), segs=32)
    H.cyl("shade", 0.045, 0.11, (0.34, 0, 0.40), D, r2=0.022, caps=False, bevel=0.0, segs=96)
    sh = bpy.context.scene.objects["shade"]
    so = sh.modifiers.new("Solid", "SOLIDIFY"); so.thickness = 0.0025
    inner = H.simple("shade_in", (0.9, 0.85, 0.75), rough=0.35, emit=(1.0, 0.85, 0.6), estr=0.6)
    H.cyl("shade_lining", 0.0435, 0.108, (0.34, 0, 0.40), inner, r2=0.0205, caps=False, bevel=0.0, segs=96)
    bulb = H.simple("bulb", (1, 0.95, 0.85), rough=0.2, emit=(1.0, 0.86, 0.62), estr=25.0)
    H.sphere("bulb", 0.018, (0.34, 0, 0.375), bulb)
    L = bpy.data.lights.new("lamp", "SPOT"); L.energy = 18; L.spot_size = math.radians(80); L.shadow_soft_size = 0.02
    L.color = (1.0, 0.84, 0.6)
    o = H.link(bpy.data.objects.new("lamp", L)); o.location = (0.34, 0, 0.37)
    return []


def rug():
    m = fabric("rug_wool", (0.05, 0.12, 0.12), bump=1.2)
    edge = fabric("rug_border", (0.30, 0.27, 0.21), bump=1.0)
    H.box("rug", (2.30, 1.50, 0.016), (0, 0, 0.008), m, bevel=0.006)
    H.box("rug_b", (2.40, 1.60, 0.012), (0, 0, 0.006), edge, bevel=0.006)
    return []


CUSTOM = {
    "kt.furn.chair.guest": guest_chair,
    "kt.furn.monitor.office": monitor,
    "kt.furn.lamp.desk": desk_lamp,
    "kt.furn.rug.office": rug,
}


def main():
    pieces = list(S.PIECES) + list(S._build_per_agent()) if hasattr(S, "_build_per_agent") else list(S.PIECES)
    seen = set(); todo = []
    for pc in pieces:
        if pc["id"] in seen or pc["id"] in DONE: continue
        seen.add(pc["id"]); todo.append(pc)
    for pc in todo:
        pid = pc["id"]
        if H.ONLY and pid not in H.ONLY: continue
        H.MATS.clear(); sc = H.reset()
        glow = CUSTOM[pid]() if pid in CUSTOM else build(pc)
        slot = pc.get("slot", "floor")
        dz = 0.0
        if slot == "wall":
            dz = 1.25; lift(dz); gap = 0.002
        elif slot in ("desk", "shelf", "window"):
            dz = 0.75; lift(dz); gap = 0.35
        else:
            gap = 0.6 if pid != "kt.furn.rug.office" else 0.3
        H.stage(gap)
        if dz and slot != "wall":
            H.box("tabletop", (3.0, 1.6, 0.04), (0, -0.2, dz - 0.02), H.wood("walnut", "X"), bevel=0.003)
        add_glow_lights(glow, dz)
        sc.render.filepath = os.path.join(H.OUT, pid + ".png")
        bpy.ops.render.render(write_still=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H.OUT, pid + ".blend"))
        print("rendered", pid, flush=True)


if __name__ == "__main__":
    main()
