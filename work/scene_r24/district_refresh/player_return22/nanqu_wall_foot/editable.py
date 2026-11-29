"""Blender 4.3.2 construction, reopening, and selected-mesh export for the Nanqu wall foot."""
import argparse
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
PARTS = {"soil": "COL_Outer500_Surface_07_03", "bank": "R22_Bank_Outer"}


def reference(collection, name, triangles):
    mesh = bpy.data.meshes.new(name)
    points = [point for triangle in triangles for point in triangle]
    mesh.from_pydata(points, [], [tuple(range(i, i + 3)) for i in range(0, len(points), 3)])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.display_type = 'WIRE'
    obj.hide_render = True


def construct(folder):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.
    for stem, name in PARTS.items():
        bpy.ops.import_scene.gltf(filepath=str(folder / ("nanqu-wall-" + stem + ".glb")),
                                  merge_vertices=False, import_pack_images=False)
        obj = bpy.data.objects[name]
        obj["source_role"] = "Same-layer terrain carrying collisions" if stem == "soil" else "Original visual riverbank, no collision"
    controls = bpy.data.collections.new("Measured originals and registered cameras")
    scene.collection.children.link(controls)
    doc = json.loads((folder / "construction.json").read_bytes())
    reference(controls, "Parent collider - five original earth faces", doc["colliding_soil"]["original_local_faces"])
    reference(controls, "Parent visual bank - five trimmed faces", [v["before_enu"] for v in doc["render_only_bank"]["modified"]])
    for name, triangles in doc["reference_faces_enu"].items():
        reference(controls, "Survey reference " + name, triangles)
    for view in json.loads((HERE / "eyes.json").read_bytes())["views"]:
        data = bpy.data.cameras.new(view["id"])
        data.sensor_fit = 'VERTICAL'
        from math import radians, tan
        data.lens = .5 * data.sensor_height / tan(radians(.5 * view["fov_deg"]))
        cam = bpy.data.objects.new(view["id"], data)
        controls.objects.link(cam)
        cam.location = view["eye_enu"]
        cam.rotation_euler = (Vector(view["target_enu"]) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cam["eye_enu"] = view["eye_enu"]
        cam["target_enu"] = view["target_enu"]
    controls.hide_viewport = True
    controls.hide_render = True
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            area.spaces.active.region_3d.view_location = (100., -88.5, 9.28)
            area.spaces.active.region_3d.view_distance = 3.5
            area.spaces.active.clip_end = 4000.
    bpy.ops.wm.save_as_mainfile(filepath=str(folder / "nanqu-wall-foot.blend"), compress=True)


def inspect(folder):
    parts = {}
    for stem, name in PARTS.items():
        obj = bpy.data.objects[name]
        mesh = obj.data
        uv = mesh.uv_layers.active
        assert uv and len(uv.data) == len(mesh.loops) and all(x.co.length < 5000 for x in mesh.vertices)
        parts[name] = {"vertices": len(mesh.vertices), "faces": len(mesh.polygons),
                       "uv_loops":len(uv.data),"material_slots":len(obj.material_slots)}
    assert len([o for o in bpy.data.objects if o.type == 'CAMERA']) == 3
    assert len(bpy.data.collections["Measured originals and registered cameras"].objects) == 7
    report = {"version":bpy.app.version_string, "unit":bpy.context.scene.unit_settings.system,
              "parts":parts, "reference_objects":7,"registered_cameras":3}
    (folder/"blender-reopen.json").write_text(json.dumps(report, indent=1)+"\n")
    print("NANQU_WALL_REOPEN", report)


def export(folder):
    for stem, name in PARTS.items():
        bpy.ops.object.select_all(action="DESELECT")
        obj = bpy.data.objects[name]
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.export_scene.gltf(filepath=str(folder / ("nanqu-wall-" + stem + ".glb")),
                                  export_format="GLB", use_selection=True, export_yup=True,
                                  export_texcoords=True, export_normals=True, export_materials="EXPORT")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["build","inspect","export"])
    parser.add_argument("folder", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    assert bpy.app.version[:3] == (4,3,2)
    args.folder.mkdir(parents=True, exist_ok=True)
    {"build":construct,"inspect":inspect,"export":export}[args.mode](args.folder.resolve())
