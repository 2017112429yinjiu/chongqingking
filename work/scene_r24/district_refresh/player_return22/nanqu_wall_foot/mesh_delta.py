"""Read the two measured source meshes and write standalone glTF geometry with the same surface slots."""
import json
import struct
from pathlib import Path

import numpy as np


def forms(glb, name):
    node = glb.nodes[name]
    assert not {"translation", "rotation", "scale", "matrix"} & node.keys()
    rows = []
    for part in glb.model["meshes"][node["mesh"]]["primitives"]:
        assert part.get("mode", 4) == 4
        attributes = {kind: glb.array(index).copy() for kind, index in part["attributes"].items()}
        assert set(attributes) == {"POSITION", "NORMAL", "TEXCOORD_0"}
        indices = glb.array(part["indices"]).reshape(-1, 3).copy()
        rows.append((glb.model["materials"][part["material"]]["name"], attributes, indices))
    return rows


def enu(positions):
    return positions[..., [0, 2, 1]] * np.array([1.0, -1.0, 1.0])


def write_mesh(path, name, rows, generator="Chongqing Nanqu roadbed"):
    blob = bytearray()
    document = {"asset": {"version": "2.0", "generator": generator},
                "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"name": name, "mesh": 0}],
                "meshes": [{"name": name, "primitives": []}], "materials": [],
                "bufferViews": [], "accessors": [], "buffers": []}

    def accessor(data, target, bounds=False):
        data = np.ascontiguousarray(data)
        blob.extend(b"\0" * (-len(blob) % 4))
        view = {"buffer": 0, "byteOffset": len(blob), "byteLength": data.nbytes, "target": target}
        blob.extend(data.tobytes())
        index = len(document["accessors"])
        kind = {"f": 5126, "H": 5123, "I": 5125}[data.dtype.char]
        rec = {"bufferView": len(document["bufferViews"]), "componentType": kind,
               "count": len(data), "type": {1: "SCALAR", 2: "VEC2", 3: "VEC3"}[data.shape[1]]}
        if bounds:
            rec.update(min=data.min(axis=0).tolist(), max=data.max(axis=0).tolist())
        document["bufferViews"].append(view)
        document["accessors"].append(rec)
        return index

    for material, attrs, faces in rows:
        slot = len(document["materials"])
        document["materials"].append({"name": material})
        refs = {k: accessor(v, 34962, k == "POSITION") for k, v in attrs.items()}
        index = accessor(faces.reshape(-1, 1), 34963)
        document["meshes"][0]["primitives"].append({"attributes": refs, "indices": index, "material": slot})
    blob.extend(b"\0" * (-len(blob) % 4))
    document["buffers"].append({"byteLength": len(blob)})
    hdr = json.dumps(document, separators=(",", ":"), ensure_ascii=False).encode()
    hdr += b" " * (-len(hdr) % 4)
    with Path(path).open("wb") as stream:
        stream.write(struct.pack("<4sII", b"glTF", 2, 28 + len(hdr) + len(blob)))
        stream.write(struct.pack("<I4s", len(hdr), b"JSON") + hdr)
        stream.write(struct.pack("<I4s", len(blob), b"BIN\0"))
        stream.write(blob)


def partition(poly, signed):
    """Split barycentric polygons, retaining winding and the exact source edge intersections."""
    pos, neg = [], []
    prev = poly[-1]
    a = float(prev @ signed)
    for point in poly:
        b = float(point @ signed)
        if (a > 0 and b < 0) or (a < 0 and b > 0):
            mid = prev + (point - prev) * (a / (a - b))
            pos.append(mid)
            neg.append(mid)
        if b >= 0:
            pos.append(point)
        if b <= 0:
            neg.append(point)
        prev, a = point, b
    return pos, neg


def fans(poly, original):
    for i in range(1, len(poly) - 1):
        weights = np.asarray([poly[0], poly[i], poly[i + 1]])
        xyz = weights @ original
        if np.linalg.norm(np.cross(xyz[1] - xyz[0], xyz[2] - xyz[0])) > 1e-9:
            yield weights
