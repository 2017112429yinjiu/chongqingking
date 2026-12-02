"""Inspect the saved, packed Blender source without invoking its build script."""
from pathlib import Path
import hashlib
import json
import sys

import bpy


mesh_name = "COL_GuocoLow_PublicReturnFlags"
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
assert [o.name for o in meshes] == [mesh_name]
mesh = meshes[0].data
uv = mesh.uv_layers.active
assert uv and len(uv.data) == len(mesh.loops)
slots = {}
for index, material in enumerate(mesh.materials):
    textures = [node.image for node in material.node_tree.nodes if node.type == "TEX_IMAGE"]
    packed = {image.name: {"bytes": image.packed_file.size, "pixels": list(image.size)}
              for image in textures if image and image.packed_file}
    faces = [face for face in mesh.polygons if face.material_index == index]
    assert len(packed) == 3 and all(row["bytes"] and min(row["pixels"]) > 0 for row in packed.values())
    assert faces and all(face.area > .000001 for face in faces)
    uvs = [uv.data[i].uv for face in faces for i in face.loop_indices]
    extent = [max(p[k] for p in uvs) - min(p[k] for p in uvs) for k in (0, 1)]
    assert min(extent) > .001
    slots[material.name] = {"faces": len(faces), "uv_span": extent, "packed_textures": packed}
assert len(slots) == 4
source = Path(bpy.data.filepath)
report = {"blender": bpy.app.version_string, "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
          "mesh": mesh_name, "faces": len(mesh.polygons), "uv_corners": len(uv.data), "materials": slots}
Path(sys.argv[-1]).write_text(json.dumps(report, indent=2) + "\n")
