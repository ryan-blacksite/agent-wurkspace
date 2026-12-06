#!/usr/bin/env python3
"""Generate Katrina's furniture/decor assets from ``piece_specs.py``.

Pure standard library, no Blender required. Produces, for every piece:

* ``assets/<id>.glb``  - glTF 2.0 binary, Y-up, PBR metallic-roughness,
  one mesh with one primitive per material. This is the handoff format.
* ``assets/<id>.obj`` + ``assets/<id>.mtl`` - plain-text fallback, Z-up.
* ``renders/<id>.svg`` - isometric blockout preview for the catalog.

It also writes ``catalog.json`` for Derek's decor catalog, so ids, slots and
file paths can never drift from the geometry.

Run from this folder:  python generate_assets.py
"""

import json
import math
import os
import struct
import sys

import piece_specs

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
RENDERS = os.path.join(HERE, "renders")

COS30 = math.cos(math.radians(30.0))
SIN30 = math.sin(math.radians(30.0))

PIVOT_BY_SLOT = {
    "wall": "wall-back-centre-bottom",
    "floor": "footprint-centre-floor",
    "desk": "surface-base-centre",
    "shelf": "surface-base-centre",
    "window": "window-centre-sill",
}


# --------------------------------------------------------------------- math
def rotation(rx, ry, rz):
    rx, ry, rz = (math.radians(a) for a in (rx, ry, rz))
    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    cz, sz = math.cos(rz), math.sin(rz)
    # Blender 'XYZ': R = Rz @ Ry @ Rx
    return (
        (cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx),
        (sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx),
        (-sy, cy * sx, cy * cx),
    )


def apply(m, v):
    return (
        m[0][0] * v[0] + m[0][1] * v[1] + m[0][2] * v[2],
        m[1][0] * v[0] + m[1][1] * v[1] + m[1][2] * v[2],
        m[2][0] * v[0] + m[2][1] * v[1] + m[2][2] * v[2],
    )


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def norm(v):
    length = math.sqrt(dot(v, v)) or 1.0
    return (v[0] / length, v[1] / length, v[2] / length)


# --------------------------------------------------------------- primitives
def _tri(out, a, b, c, want):
    """Emit one triangle, winding so its normal points along ``want``."""
    if dot(cross(sub(b, a), sub(c, a)), want) < 0:
        a, b, c = a, c, b
    out.append((a, b, c))


def _quad(out, a, b, c, d, want):
    """Emit two triangles for quad a-b-c-d, winding so the face normal
    points along ``want``."""
    if dot(cross(sub(b, a), sub(c, a)), want) < 0:
        a, b, c, d = a, d, c, b
    out.append((a, b, c))
    out.append((a, c, d))


def box_tris(size, rot, pos):
    rx, ry, rz = rot
    m = rotation(rx, ry, rz)
    hx, hy, hz = size[0] / 2.0, size[1] / 2.0, size[2] / 2.0
    local = [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
             (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)]
    p = [tuple(a + b for a, b in zip(apply(m, v), pos)) for v in local]
    faces = [
        ((0, 3, 2, 1), (0, 0, -1)),
        ((4, 5, 6, 7), (0, 0, 1)),
        ((0, 1, 5, 4), (0, -1, 0)),
        ((2, 3, 7, 6), (0, 1, 0)),
        ((1, 2, 6, 5), (1, 0, 0)),
        ((3, 0, 4, 7), (-1, 0, 0)),
    ]
    tris = []
    for idx, want in faces:
        want = apply(m, want)
        _quad(tris, p[idx[0]], p[idx[1]], p[idx[2]], p[idx[3]], want)
    # Attach the world-space outward normal per triangle.
    return [(tri, norm(cross(sub(tri[1], tri[0]), sub(tri[2], tri[0])))) for tri in tris]


def cylinder_tris(radius, height, rot, pos, segments):
    m = rotation(*rot)
    hz = height / 2.0
    ring = []
    for i in range(segments):
        a = 2.0 * math.pi * i / segments
        ring.append((radius * math.cos(a), radius * math.sin(a)))
    bottom = [tuple(a + b for a, b in zip(apply(m, (x, y, -hz)), pos)) for x, y in ring]
    top = [tuple(a + b for a, b in zip(apply(m, (x, y, hz)), pos)) for x, y in ring]
    centre_b = tuple(a + b for a, b in zip(apply(m, (0, 0, -hz)), pos))
    centre_t = tuple(a + b for a, b in zip(apply(m, (0, 0, hz)), pos))

    tris = []
    for i in range(segments):
        j = (i + 1) % segments
        radial = norm(apply(m, (math.cos(2 * math.pi * (i + 0.5) / segments),
                               math.sin(2 * math.pi * (i + 0.5) / segments), 0)))
        _quad(tris, bottom[i], bottom[j], top[j], top[i], radial)
    up = apply(m, (0, 0, 1))
    down = apply(m, (0, 0, -1))
    for i in range(segments):
        j = (i + 1) % segments
        _tri(tris, centre_b, bottom[j], bottom[i], down)
        _tri(tris, centre_t, top[i], top[j], up)
    return [(tri, norm(cross(sub(tri[1], tri[0]), sub(tri[2], tri[0])))) for tri in tris]


def sphere_tris(radius, pos, segments, rings):
    verts = []
    for r in range(rings + 1):
        phi = math.pi * r / rings
        for s in range(segments):
            theta = 2.0 * math.pi * s / segments
            verts.append((
                pos[0] + radius * math.sin(phi) * math.cos(theta),
                pos[1] + radius * math.sin(phi) * math.sin(theta),
                pos[2] + radius * math.cos(phi),
            ))

    def at(r, s):
        return verts[r * segments + (s % segments)]

    tris = []
    for r in range(rings):
        for s in range(segments):
            a, b = at(r, s), at(r, s + 1)
            c, d = at(r + 1, s + 1), at(r + 1, s)
            centre = ((a[0] + b[0] + c[0] + d[0]) / 4 - pos[0],
                      (a[1] + b[1] + c[1] + d[1]) / 4 - pos[1],
                      (a[2] + b[2] + c[2] + d[2]) / 4 - pos[2])
            _quad(tris, a, b, c, d, norm(centre))
    return [(tri, norm(cross(sub(tri[1], tri[0]), sub(tri[2], tri[0])))) for tri in tris]


# ------------------------------------------------------------------ assemble
def part_tris(part):
    shape = part["shape"]
    if shape == "box":
        return box_tris(part["size"], part["rot"], part["pos"])
    if shape == "cylinder":
        return cylinder_tris(part["radius"], part["height"], part["rot"],
                             part["pos"], part.get("segments", 24))
    if shape == "sphere":
        return sphere_tris(part["radius"], part["pos"],
                           part.get("segments", 20), part.get("rings", 12))
    raise ValueError(f"unknown shape {shape!r}")


def piece_tris(piece):
    """Return {material: [((x,y,z),(x,y,z),(x,y,z)), ...]} in Z-up metres."""
    groups = {}
    for part in piece["parts"]:
        groups.setdefault(part["material"], []).extend(part_tris(part))
    return groups


def piece_bounds(piece):
    lo = [math.inf, math.inf, math.inf]
    hi = [-math.inf, -math.inf, -math.inf]
    for part in piece["parts"]:
        for tri, _ in part_tris(part):
            for v in tri:
                for i in range(3):
                    lo[i] = min(lo[i], v[i])
                    hi[i] = max(hi[i], v[i])
    return tuple(lo), tuple(hi)


# --------------------------------------------------------------- glTF write
def to_yup(v):
    return (v[0], v[2], -v[1])


def build_glb(piece, groups):
    container = bytearray()
    buffer_views = []
    accessors = []
    primitives = []
    materials = []
    material_index = {}

    for material_name, tris in groups.items():
        if material_name not in material_index:
            material_index[material_name] = len(materials)
            spec = piece_specs.MATERIALS[material_name]
            entry = {
                "name": material_name,
                "pbrMetallicRoughness": {
                    "baseColorFactor": [spec["color"][0], spec["color"][1],
                                        spec["color"][2], 1.0],
                    "metallicFactor": spec["metallic"],
                    "roughnessFactor": spec["roughness"],
                },
            }
            if "emissive" in spec:
                entry["emissiveFactor"] = list(spec["emissive"])
            materials.append(entry)

        positions = []
        normals = []
        indices = []
        for tri, n in tris:
            base = len(positions)
            ny = to_yup(n)
            for v in tri:
                positions.append(to_yup(v))
                normals.append(ny)
            indices.extend((base, base + 1, base + 2))

        def add_view(data, target=None):
            while len(container) % 4:
                container.append(0)
            offset = len(container)
            container.extend(data)
            view = {"buffer": 0, "byteOffset": offset, "byteLength": len(data)}
            if target is not None:
                view["target"] = target
            buffer_views.append(view)
            return len(buffer_views) - 1

        pos_bytes = b"".join(struct.pack("<fff", *v) for v in positions)
        nrm_bytes = b"".join(struct.pack("<fff", *v) for v in normals)
        pos_view = add_view(pos_bytes, 34962)
        nrm_view = add_view(nrm_bytes, 34962)

        flat = [c for v in positions for c in v]
        xs, ys, zs = flat[0::3], flat[1::3], flat[2::3]
        accessors.append({
            "bufferView": pos_view, "componentType": 5126, "count": len(positions),
            "type": "VEC3", "min": [min(xs), min(ys), min(zs)],
            "max": [max(xs), max(ys), max(zs)],
        })
        pos_acc = len(accessors) - 1

        accessors.append({
            "bufferView": nrm_view, "componentType": 5126,
            "count": len(normals), "type": "VEC3",
        })
        nrm_acc = len(accessors) - 1

        if len(positions) < 65536:
            idx_bytes = b"".join(struct.pack("<H", i) for i in indices)
            comp = 5123
        else:
            idx_bytes = b"".join(struct.pack("<I", i) for i in indices)
            comp = 5125
        idx_view = add_view(idx_bytes, 34963)
        accessors.append({
            "bufferView": idx_view, "componentType": comp,
            "count": len(indices), "type": "SCALAR",
        })
        idx_acc = len(accessors) - 1

        primitives.append({
            "attributes": {"POSITION": pos_acc, "NORMAL": nrm_acc},
            "indices": idx_acc,
            "material": material_index[material_name],
            "mode": 4,
        })

    gltf = {
        "asset": {"version": "2.0", "generator": "katrina-furniture/1.0"},
        "scene": 0,
        "scenes": [{"name": piece["id"], "nodes": [0]}],
        "nodes": [{"name": piece["id"], "mesh": 0}],
        "meshes": [{"name": piece["id"], "primitives": primitives}],
        "materials": materials,
        "buffers": [{"byteLength": len(container)}],
        "bufferViews": buffer_views,
        "accessors": accessors,
    }

    json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    while len(json_bytes) % 4:
        json_bytes += b" "
    while len(container) % 4:
        container.append(0)

    total = 12 + 8 + len(json_bytes) + 8 + len(container)
    out = bytearray()
    out += struct.pack("<III", 0x46546C67, 2, total)
    out += struct.pack("<II", len(json_bytes), 0x4E4F534A) + json_bytes
    out += struct.pack("<II", len(container), 0x004E4942) + bytes(container)
    return bytes(out)


def write_obj(piece, groups, obj_path, mtl_name):
    lines = [f"# {piece['id']} - {piece['name']}",
             "# metres, Z-up, origin on the floor at the piece centre",
             f"mtllib {mtl_name}", f"o {piece['id']}"]
    index = 1
    faces = []
    for material_name, tris in groups.items():
        for tri, _ in tris:
            lines.append("v {:.6f} {:.6f} {:.6f}".format(*tri[0]))
            lines.append("v {:.6f} {:.6f} {:.6f}".format(*tri[1]))
            lines.append("v {:.6f} {:.6f} {:.6f}".format(*tri[2]))
            faces.append((material_name, index, index + 1, index + 2))
            index += 3
    current = None
    for material_name, a, b, c in faces:
        if material_name != current:
            lines.append(f"usemtl {material_name}")
            current = material_name
        lines.append(f"f {a} {b} {c}")
    with open(obj_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")


def write_mtl(piece, groups, mtl_path):
    lines = [f"# {piece['id']} materials"]
    for material_name in groups:
        spec = piece_specs.MATERIALS[material_name]
        r, g, b = spec["color"]
        ke = spec.get("emissive")
        lines += [f"newmtl {material_name}",
                  f"Kd {r:.4f} {g:.4f} {b:.4f}",
                  "Ka 0.0000 0.0000 0.0000",
                  f"Ks {spec['metallic'] * 0.5:.3f} {spec['metallic'] * 0.5:.3f} {spec['metallic'] * 0.5:.3f}",
                  f"Ns {max(2.0, (1.0 - spec['roughness']) * 200.0):.1f}",
                  "d 1.0", "illum 2"]
        if ke:
            lines.append(f"Ke {ke[0]:.4f} {ke[1]:.4f} {ke[2]:.4f}")
    with open(mtl_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")


# ------------------------------------------------------------- svg preview
def srgb(c):
    c = max(0.0, min(1.0, c))
    return c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def hex_color(rgb, lighten=0.0):
    vals = []
    for c in rgb:
        c = srgb(c) * (1.0 - lighten) + lighten
        vals.append(round(max(0.0, min(1.0, c)) * 255))
    return "#{:02x}{:02x}{:02x}".format(*vals)


def hull(points):
    pts = sorted(set((round(x, 4), round(y, 4)) for x, y in points))
    if len(pts) <= 2:
        return pts

    def turn(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in pts:
        while len(lower) >= 2 and turn(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and turn(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def project(v):
    x, y, z = v
    sx = (x - y) * COS30
    sy = (x + y) * SIN30 - z
    return (sx, -sy)


def part_box(part):
    """Corners and depth for a part, treating cylinders/spheres as boxes."""
    shape = part["shape"]
    if shape == "box":
        hx, hy, hz = (s / 2.0 for s in part["size"])
    elif shape == "cylinder":
        hx = hy = part["radius"]
        hz = part["height"] / 2.0
    else:
        hx = hy = hz = part["radius"]
    m = rotation(*part["rot"])
    pos = part["pos"]
    corners = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                local = (sx * hx, sy * hy, sz * hz)
                corners.append(tuple(a + b for a, b in zip(apply(m, local), pos)))
    return corners


def write_svg(piece, path):
    parts = []
    for part in piece["parts"]:
        corners = part_box(part)
        depth = sum(sum(c[i] for i in range(3)) for c in corners) / 8.0
        material = piece_specs.MATERIALS[part["material"]]
        parts.append((depth, corners, material))
    parts.sort(key=lambda item: item[0])

    all_pts = [project(c) for _, corners, _ in parts for c in corners]
    xs = [p[0] for p in all_pts]
    ys = [p[1] for p in all_pts]
    minx, maxx = min(xs), max(xs)
    miny, maxy = min(ys), max(ys)
    scale = 760.0 / max(maxx - minx, maxy - miny, 1e-6)
    pad = 60
    width = round((maxx - minx) * scale) + pad * 2
    height = round((maxy - miny) * scale) + pad * 2

    def fit(p):
        return (pad + (p[0] - minx) * scale, pad + (p[1] - miny) * scale)

    shapes = []
    for _, corners, material in parts:
        pts = [fit(project(c)) for c in corners]
        poly = hull(pts)
        if len(poly) >= 3:
            points = " ".join(f"{x:.1f},{y:.1f}" for x, y in poly)
            shapes.append(
                f'<polygon points="{points}" fill="{hex_color(material["color"])}" '
                f'stroke="#11161a" stroke-width="1.2" stroke-linejoin="round"/>')

    svg = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#f4f1ea"/>',
        f'<text x="{pad}" y="30" font-family="Segoe UI, Helvetica, sans-serif" '
        f'font-size="18" fill="#1d2328">{piece["name"]}</text>',
        f'<text x="{pad}" y="{height - 18}" font-family="Segoe UI, Helvetica, sans-serif" '
        f'font-size="12" fill="#5a636a">{piece["id"]} - isometric blockout preview - metres</text>',
        *shapes,
        "</svg>",
    ]
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(svg) + "\n")


# -------------------------------------------------------------------- main
def main():
    os.makedirs(ASSETS, exist_ok=True)
    os.makedirs(RENDERS, exist_ok=True)

    catalog = {
        "version": 1,
        "owner": "katrina",
        "description": "Everyday office furniture and per-agent decor pieces.",
        "units": "meters",
        "upAxis": "Z",
        "handoffFormat": "glb",
        "gltfUpAxis": "Y",
        "frontAxis": "-Y",
        "slots": piece_specs.SLOTS,
        "pivotConventions": PIVOT_BY_SLOT,
        "generator": "generator: python generate_assets.py",
        "pieces": [],
    }

    for piece in piece_specs.PIECES:
        pid = piece["id"]
        groups = piece_tris(piece)
        lo, hi = piece_bounds(piece)

        glb_path = os.path.join(ASSETS, f"{pid}.glb")
        with open(glb_path, "wb") as fh:
            fh.write(build_glb(piece, groups))

        obj_name = f"{pid}.obj"
        mtl_name = f"{pid}.mtl"
        write_obj(piece, groups, os.path.join(ASSETS, obj_name), mtl_name)
        write_mtl(piece, groups, os.path.join(ASSETS, mtl_name))

        svg_name = f"{pid}.svg"
        write_svg(piece, os.path.join(RENDERS, svg_name))

        catalog["pieces"].append({
            "id": pid,
            "name": piece["name"],
            "category": piece["category"],
            "agent": piece.get("agent", ""),
            "slot": piece["slot"],
            "pivot": PIVOT_BY_SLOT.get(piece["slot"], "surface-base-centre"),
            "tags": list(piece.get("tags", [])),
            "materials": sorted(groups),
            "dimensions": {
                "w": round(hi[0] - lo[0], 3),
                "d": round(hi[1] - lo[1], 3),
                "h": round(hi[2] - lo[2], 3),
            },
            "files": {
                "glb": f"assets/{pid}.glb",
                "obj": f"assets/{obj_name}",
                "mtl": f"assets/{mtl_name}",
                "render": f"renders/{svg_name}",
                "blend": "assets/blend/katrina_set.blend",
                "renderBlender": f"renders/blender/{pid}.png",
            },
        })

    with open(os.path.join(HERE, "catalog.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(catalog, fh, indent=2)
        fh.write("\n")

    print(f"generated {len(catalog['pieces'])} pieces into {ASSETS} and {RENDERS}")


if __name__ == "__main__":
    sys.exit(main())
