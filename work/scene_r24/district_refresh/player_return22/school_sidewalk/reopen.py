"""Reopen the public street layer and check its meshes, image bindings and mosaic support."""

from hashlib import sha256
import json
from pathlib import Path
import sys

import bpy


here = Path(__file__).resolve().parent
assets = here.parents[3] / "project/chongqing_godot_v05/assets/district_500"
plan = json.loads((assets / "school-sidewalk.json").read_bytes())
meshes = {}
mosaic_heights = []
mosaic_normals = []
for obj in bpy.context.scene.objects:
    if obj.type != "MESH":
        continue
    uv = obj.data.uv_layers.active
    assert uv and len(uv.data), obj.name
    meshes[obj.name] = {"polygons": len(obj.data.polygons), "uv_corners": len(uv.data)}
    normals = obj.matrix_world.to_3x3().inverted().transposed()
    for face in obj.data.polygons:
        mat = obj.material_slots[face.material_index].material
        if not mat.name.endswith(" review ivory and sage setts"):
            continue
        mosaic_normals.append((normals @ face.normal).normalized().z)
        mosaic_heights.extend((obj.matrix_world @ obj.data.vertices[i].co).z for i in face.vertices)
assert set(meshes) == set(plan["replacement_meshes"] + plan["new_meshes"])
# The old upper street ramp is steep. Patterned paving belongs on the low landing.
assert mosaic_normals and min(mosaic_normals) > 0.96
assert max(mosaic_heights) - min(mosaic_heights) < 0.085

materials = {}
for name in plan["pbr_maps"]:
    material = bpy.data.materials[name]
    paths = {}
    for node in material.node_tree.nodes:
        if node.type == "TEX_IMAGE" and node.image:
            path = Path(bpy.path.abspath(node.image.filepath)).resolve()
            assert node.image.filepath.startswith("//") and path.stat().st_size > 1024, (
                name,
                node.image.filepath,
            )
            paths[node.image.filepath] = sha256(path.read_bytes()).hexdigest()
    assert len(paths) == 3, name
    materials[name] = paths

result = {
    "blender": bpy.app.version_string,
    "source_sha256": sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
    "meshes": meshes,
    "pbr_maps": materials,
    "mosaic": {
        "faces": len(mosaic_normals),
        "minimum_normal_z": min(mosaic_normals),
        "height_span_m": max(mosaic_heights) - min(mosaic_heights),
        "min_game_height_m": min(mosaic_heights),
        "max_game_height_m": max(mosaic_heights),
    },
}
Path(sys.argv[-1]).write_text(json.dumps(result, indent=1) + "\n")
print("SCHOOL_SIDEWALK_REOPEN", len(meshes), len(materials), result["mosaic"])
