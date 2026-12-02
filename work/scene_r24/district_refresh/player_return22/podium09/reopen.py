"""Reopen the installed production source and check image dependencies, geometry, UVs and west control vertices."""

from pathlib import Path
from math import hypot, tan, radians
import bpy, json, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree

out = Path(sys.argv[-1])
src = Path(bpy.data.filepath)
assets = src.parents[4] / "project/chongqing_godot_v05/assets/district_500"
plan = json.loads((assets / (src.stem + ".json")).read_bytes())
mesh = {o.name: o for o in bpy.context.scene.objects if o.type == "MESH"}
assert set(mesh) == set(plan["new_meshes"] + plan["replacement_meshes"])
mats = {m.name: m for o in mesh.values() for m in o.data.materials}
images = []
for label in plan["pbr_maps"]:
    m = mats[label]
    bound = [s for s in m.node_tree.nodes if s.type == "TEX_IMAGE"]
    assert len(bound) == 3 and all(
        n.image and (n.image.packed_file or Path(bpy.path.abspath(n.image.filepath)).is_file())
        for n in bound
    ), label
    images.append([label, [n.image.name for n in bound]])
dimensions = {k: list(o.dimensions) for k, o in mesh.items()}
for k, o in mesh.items():
    assert o.data.uv_layers.active and min(dimensions[k]) > 0.008, k
result = {"source": src.name, "blender": bpy.app.version_string, "objects": dimensions, "pbr": images}
if "registration" in plan:
    reg = plan["registration"]
    tol = []
    # A high west cornice vertex and the curved window end must physically exist near each registered xy.
    for name, en in [
        ("Grid09_MasonrySoffitAndWindowReveals", reg["corner_en"]),
        ("COL_Binjiang_73_Continuous_Bowed_Glazing", reg["window_end_en"]),
    ]:
        closest = min(
            (hypot(v.co.x - en[0], v.co.y - en[1]), list(v.co))
            for v in mesh[name].data.vertices
            if v.co.z > 17
        )
        tol.append({"object": name, "nearest_vertex_en_m": closest[0], "enu": closest[1]})
        assert closest[0] < 0.46, (name, closest)
    result["physical_controls"] = tol
    pose = next(p for p in json.loads((src.parent / "views.json").read_bytes())["views"] if p["id"] == "09-apron-eye")
    eye = Vector(pose["eye_enu"])
    fwd = (Vector(pose["target_enu"])-eye).normalized()
    right = fwd.cross(Vector((0,0,1))).normalized()
    up = right.cross(fwd)
    height = tan(radians(pose["fov_deg"]*.5))
    aspect = pose["resolution"][0]/pose["resolution"][1]
    trees = {name:BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],
                     [face.vertices[:] for face in ob.data.polygons]) for name,ob in mesh.items()}
    rows=[]
    for x,y in ((.339,.740),(.21,.743),(.37,.738),(.39,.740)):
        direction=(fwd+right*((2*x-1)*aspect*height)+up*((1-2*y)*height)).normalized()
        first=[]
        for name,tree in trees.items():
            hit,normal,index,distance=tree.ray_cast(eye,direction,65.)
            if hit is not None:first.append((distance,name,index,hit))
        distance,name,index,hit=min(first,key=lambda h:h[0])
        obj=mesh[name]
        face=obj.data.polygons[index]
        coords=[obj.matrix_world@obj.data.vertices[k].co for k in face.vertices]
        span=max((a.xy-b.xy).length for a in coords for b in coords)
        rise=max(v.z for v in coords)-min(v.z for v in coords)
        assert span<6. or rise>2., (x,y,name,span,rise)
        rows.append({"pixel_fraction":[x,y],"first_mesh":name,"material":obj.data.materials[face.material_index].name,
                     "at_enu":list(hit),"face_horizontal_span_m":span,"face_vertical_span_m":rise})
    result["former_slab_edge_pixels"]=rows
out.write_text(json.dumps(result, indent=1) + "\n")
print("CQ_REOPEN", src.name, len(mesh), len(images))
