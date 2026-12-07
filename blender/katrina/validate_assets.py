#!/usr/bin/env python3
"""Validate the generated catalog and glTF/OBJ assets. No third-party deps."""

import json
import os
import struct
import sys

import piece_specs
from generate_assets import piece_bounds

HERE = os.path.dirname(os.path.abspath(__file__))

COMPONENT = {5121: 1, 5123: 2, 5125: 4, 5126: 4}
TYPES = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def fail(message):
    print(f"FAIL: {message}")
    return 1


def read_glb(path):
    with open(path, "rb") as fh:
        data = fh.read()
    if len(data) < 12:
        raise ValueError("shorter than the 12-byte header")
    magic, version, length = struct.unpack("<III", data[:12])
    if magic != 0x46546C67:
        raise ValueError("bad magic, not a GLB")
    if version != 2:
        raise ValueError(f"glTF version {version}, expected 2")
    if length != len(data):
        raise ValueError(f"header length {length} != file size {len(data)}")

    offset = 12
    json_chunk = None
    bin_chunk = None
    while offset < len(data):
        chunk_len, chunk_type = struct.unpack("<II", data[offset:offset + 8])
        offset += 8
        chunk = data[offset:offset + chunk_len]
        offset += chunk_len
        if chunk_type == 0x4E4F534A:
            json_chunk = chunk
        elif chunk_type == 0x004E4942:
            bin_chunk = chunk
        if chunk_len % 4:
            raise ValueError("chunk length not 4-byte aligned")
    if json_chunk is None:
        raise ValueError("no JSON chunk")
    gltf = json.loads(json_chunk.decode("utf-8"))
    return gltf, bin_chunk


def check_glb(path):
    gltf, binary = read_glb(path)
    if gltf.get("asset", {}).get("version") != "2.0":
        return "asset.version is not 2.0"
    if not gltf.get("meshes"):
        return "no meshes"
    buffer = gltf.get("buffers", [{}])[0]
    declared = buffer.get("byteLength", 0)
    if binary is None:
        return "no BIN chunk"
    if any("uri" in item for item in gltf.get("buffers", [])):
        return "buffer uses an external URI"
    if any("uri" in item for item in gltf.get("images", [])):
        return "image uses an external URI (textures must be embedded)"
    for image in gltf.get("images", []):
        if "bufferView" not in image:
            return "image is not embedded in the GLB"
    if not (declared <= len(binary) < declared + 4):
        return f"buffer byteLength {declared} vs BIN chunk {len(binary)}"
    views = gltf.get("bufferViews", [])
    for accessor in gltf.get("accessors", []):
        index = accessor.get("bufferView")
        if index is None:
            continue
        if index >= len(views):
            return "accessor points past bufferViews"
        view = views[index]
        need = accessor["count"] * COMPONENT[accessor["componentType"]] * TYPES[accessor["type"]]
        if view["byteOffset"] + need > len(binary):
            return "accessor reads past the buffer"
    for mesh in gltf["meshes"]:
        for prim in mesh.get("primitives", []):
            attrs = prim.get("attributes", {})
            if "POSITION" not in attrs or "NORMAL" not in attrs:
                return "primitive missing POSITION or NORMAL"
            pos = gltf["accessors"][attrs["POSITION"]]
            if "min" not in pos or "max" not in pos:
                return "POSITION accessor missing min/max"
            if pos["count"] % 3:
                return "POSITION count is not a multiple of 3"
            if prim.get("mode", 4) != 4:
                return "primitive is not triangles"
    return None


def check_obj(path, mtl_path):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    if f"mtllib {os.path.basename(mtl_path)}" not in text:
        return "OBJ does not reference its MTL"
    if "usemtl" not in text or "f " not in text:
        return "OBJ has no material groups or faces"
    with open(mtl_path, encoding="utf-8") as fh:
        mtl = fh.read()
    for line in text.splitlines():
        if line.startswith("usemtl "):
            name = line.split(" ", 1)[1].strip()
            if f"newmtl {name}" not in mtl:
                return f"OBJ uses material {name!r} not in MTL"
    return None


def check_pivot(piece, lo, hi):
    """Check the piece against Bridget's pivot convention for its slot."""
    slot = piece["slot"]
    if slot == "wall":
        if abs(hi[1]) > 0.006:
            return f"wall back face not at Y=0 (max Y {hi[1]:+.3f})"
        if abs(lo[2]) > 0.006:
            return f"wall bottom not at Z=0 (min Z {lo[2]:+.3f})"
        if abs(lo[0] + hi[0]) > 0.02:
            return f"wall piece off-centre in X ({lo[0]:+.3f}..{hi[0]:+.3f})"
        if lo[1] > -0.005:
            return "wall piece has no depth in front (-Y)"
    elif slot == "floor":
        if abs(lo[2]) > 0.01:
            return f"floor piece not on Z=0 (min Z {lo[2]:+.3f})"
        if abs(lo[0] + hi[0]) > 0.16 or abs(lo[1] + hi[1]) > 0.16:
            return f"floor footprint far off centre ({lo[0]:+.3f}..{hi[0]:+.3f})"
    elif slot in ("desk", "shelf"):
        if abs(lo[2]) > 0.01:
            return f"surface piece not on its own base (min Z {lo[2]:+.3f})"
    return None


def main():
    problems = 0
    with open(os.path.join(HERE, "catalog.json"), encoding="utf-8") as fh:
        catalog = json.load(fh)

    specs = {piece["id"]: piece for piece in piece_specs.PIECES}
    expected_pivot = {
        "wall": "wall-back-centre-bottom",
        "floor": "footprint-centre-floor",
        "desk": "surface-base-centre",
        "shelf": "surface-base-centre",
        "window": "window-centre-sill",
    }

    seen = set()
    valid_slots = set(catalog.get("slots", []))
    for piece in catalog["pieces"]:
        pid = piece["id"]
        if pid in seen:
            problems += fail(f"duplicate id {pid}")
        seen.add(pid)
        if piece["slot"] not in valid_slots:
            problems += fail(f"{pid}: slot {piece['slot']!r} not in {sorted(valid_slots)}")
        expected = expected_pivot.get(piece["slot"])
        if expected and piece.get("pivot") != expected:
            problems += fail(f"{pid}: pivot {piece.get('pivot')!r} != {expected!r}")
        spec = specs.get(pid)
        if spec is None:
            problems += fail(f"{pid}: not in piece_specs.py")
        else:
            if piece.get("agent", "") != spec.get("agent", ""):
                problems += fail(f"{pid}: catalog agent {piece.get('agent')!r} "
                                 f"!= spec {spec.get('agent')!r}")
            error = check_pivot(spec, *piece_bounds(spec))
            if error:
                problems += fail(f"{pid}: {error}")
        dims = piece["dimensions"]
        if min(dims["w"], dims["d"], dims["h"]) <= 0:
            problems += fail(f"{pid}: non-positive dimensions {dims}")

        files = piece["files"]
        glb = os.path.join(HERE, files["glb"])
        obj = os.path.join(HERE, files["obj"])
        mtl = os.path.join(HERE, files["mtl"])
        svg = os.path.join(HERE, files["render"])
        for path in (glb, obj, mtl, svg):
            if not os.path.exists(path):
                problems += fail(f"{pid}: missing {os.path.relpath(path, HERE)}")

        if os.path.exists(glb):
            error = check_glb(glb)
            if error:
                problems += fail(f"{pid}: {error}")
        if os.path.exists(obj) and os.path.exists(mtl):
            error = check_obj(obj, mtl)
            if error:
                problems += fail(f"{pid}: {error}")

    if problems:
        print(f"\n{problems} problem(s).")
        return 1
    print(f"OK: {len(catalog['pieces'])} pieces, catalog and assets agree.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
