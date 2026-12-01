"""Compare the complete district retaining mesh on each side of the school-front edit in Blender."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

NAME = "COL_Outer500_Retaining_and_boundaries"


def face_key(obj, face):
    uv = obj.data.uv_layers.active
    corners = []
    for index in face.loop_indices:
        point = obj.matrix_world @ obj.data.vertices[obj.data.loops[index].vertex_index].co
        corners.append(tuple(round(c, 5) for c in [*point, *uv.data[index].uv]))
    rotations = [tuple(corners[i:] + corners[:i]) for i in range(len(corners))]
    return (face.material_index, min(rotations))


def inventory(obj):
    return Counter(face_key(obj, face) for face in obj.data.polygons)


restored = bpy.data.objects[NAME]
with bpy.data.libraries.load(str(HERE.parent / "matijie_r066/matijie-r066.blend")) as (source, output):
    output.objects = [NAME]
parent = output.objects[0]
before, after = inventory(parent), inventory(restored)
loss = before - after
assert not after - before and sum(loss.values()) == 14
measurements = []
for _, corners in loss:
    points = [Vector(row[:3]) for row in corners]
    xy = {(round(p.x, 4), round(p.y, 4)) for p in points}
    heights = sorted(
        set(
            round(
                max(t.z for t in points if (p.xy - t.xy).length < 0.001)
                - min(t.z for t in points if (p.xy - t.xy).length < 0.001),
                5,
            )
            for p in points
        )
    )
    assert len(xy) == 2 and len(corners) == 4
    assert all(abs(v - 1.35) < 0.001 for v in heights)
    a, b = sorted(xy)
    measurements.append(
        {
            "endpoints_xy_per_quad": len(xy),
            "vertical_edge_heights_m": heights,
            "length_m": (Vector(a) - Vector(b)).length,
        }
    )
report = {
    "parent_source": "matijie_r066/matijie-r066.blend",
    "owner": NAME,
    "original_polygons": sum(before.values()),
    "final_polygons": sum(after.values()),
    "removed_quads": len(measurements),
    "unmodified_faces_with_same_position_winding_uv_and_slot": sum(after.values()),
    "remove_length_m": sum(d["length_m"] for d in measurements),
    "width_m": 0,
    "original_quads": measurements,
    "unchanged_face_digest": sha256(repr(sorted(after.items())).encode()).hexdigest(),
}
Path(sys.argv[-1]).write_text(json.dumps(report, indent=1) + "\n")
print("SCHOOL_STREET_SOURCE_COMPARISON", report["removed_quads"], report["remove_length_m"])
