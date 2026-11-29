"""Remove the detached roof of the former six-storey game shell at parcel 56.

Run in Blender 4.3.2 with --python build_public.py -- <output directory>.
The donor is the last published replacement for this city-wide mesh. All other
polygon corners, UVs and material slots must survive the cut unchanged.
"""
from collections import Counter
import json
import math
from pathlib import Path
import sys

import bmesh
import bpy

REFRESH = Path(__file__).resolve().parents[2]
GAME = REFRESH.parents[1] / "project/chongqing_godot_v05/assets/district_500"
DONOR = REFRESH / "street_groups/zhongxing_arcade10/zhongxing-arcade10.blend"
MODEL = "Outer500_Facades_and_storefronts"
LAYER = "return-grid-public"


def original_boxes(plot):
    """Local axes and extents from district_500/build.py's original roof."""
    w, d, h = plot["width"], plot["depth"], plot["roof"]
    boxes = [("roof slab", -w/2-.21, w/2+.21, -d/2-.22, d/2+.22, h-.12, h+.20)]
    for u in [-w/2, w/2-.22]:
        boxes.append(("long parapet", u, u+.22, -d/2, d/2, h, h+.75))
    for v in [-d/2, d/2-.22]:
        boxes.append(("end parapet", -w/2, w/2, v, v+.22, h, h+.75))
    boxes.append(("rooftop housing", -w/4, -w/4+2.5, -1.7, 1.5, h, h+2.1))
    return boxes


def roof_component(corners, boxes):
    for name, left, right, front, back, bottom, top in boxes:
        limits = [(left, right), (front, back), (bottom, top)]
        at_corners = all(
            min(abs(point[i] - low), abs(point[i] - high)) < .002
            for point in corners for i, (low, high) in enumerate(limits)
        )
        if at_corners and any(
            all(abs(point[i] - edge) < .002 for point in corners)
            for i, ends in enumerate(limits) for edge in ends
        ):
            return name
    return None


def face_signature(face, uv):
    # Follow winding as well as per-loop UV. Normalize only the first corner.
    corners = [tuple(round(float(n), 6) for n in (*loop.vert.co, *loop[uv].uv))
               for loop in face.loops]
    first = min(range(len(corners)), key=corners.__getitem__)
    return face.material_index, tuple(corners[first:] + corners[:first])


def build(output):
    output.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(DONOR), link=False) as (source, selected):
        assert MODEL in source.objects
        selected.objects = [MODEL]
    obj = selected.objects[0]
    bpy.context.collection.objects.link(obj)
    assert obj.matrix_world.is_identity
    plots = json.loads((GAME / "layout.json").read_bytes())["plots"]
    plot = next(row for row in plots if row["plot_id"] == 56)
    boxes = original_boxes(plot)
    east, north = plot["east_north"]
    c, s = math.cos(plot["bearing"]), math.sin(plot["bearing"])
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    uv = mesh.loops.layers.uv.active
    assert uv is not None

    def local_point(vertex):
        x, y, height = vertex.co
        return (x-east)*c + (y-north)*s, -(x-east)*s + (y-north)*c, height

    retire = []
    retained = Counter()
    families = Counter()
    for face in mesh.faces:
        component = roof_component([local_point(v) for v in face.verts], boxes)
        if component:
            retire.append(face)
            families[component] += 1
        else:
            retained[face_signature(face, uv)] += 1
    assert families == {"roof slab": 6, "long parapet": 12, "end parapet": 12,
                        "rooftop housing": 6}, families
    assert sum(retained.values()) == 51250
    bounds = [[fn(v.co[i] for face in retire for v in face.verts) for i in range(3)]
              for fn in (min, max)]
    bmesh.ops.delete(mesh, geom=retire, context="FACES")
    assert Counter(face_signature(face, uv) for face in mesh.faces) == retained
    mesh.to_mesh(obj.data)
    mesh.free()
    obj.data.update()

    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(output / (LAYER + ".blend")),
                                compress=True, relative_remap=False)
    bpy.ops.export_scene.gltf(filepath=str(output / (LAYER + ".glb")), export_format="GLB",
                              export_image_format="NONE", export_lights=False, export_cameras=False)
    slots = json.loads((GAME / "zhongxing-arcade10.json").read_bytes())["borrowed_materials"][MODEL]
    plan = {"new_meshes": [], "replacement_meshes": [MODEL], "retired_objects": [],
            "borrowed_materials": {MODEL: slots},
            "player_points": json.loads(Path(__file__).with_name("public-entries.json").read_bytes())}
    (output / (LAYER + ".json")).write_text(json.dumps(plan, ensure_ascii=False, indent=1) + "\n")
    result = {"original_plot": 56, "original_roof_m": plot["roof"], "box_definitions": boxes,
              "deleted_faces": sum(families.values()), "deleted_by_original_component": dict(families),
              "bounds_enu_m": bounds, "unmodified_polygon_and_uv_signatures": sum(retained.values()),
              "parent_resource": str(DONOR.relative_to(REFRESH))}
    (output / "removed-roof.json").write_text(json.dumps(result, indent=1) + "\n")
    print("ORPHANED_PLOT_ROOF", json.dumps(result))


if __name__ == "__main__":
    build(Path(sys.argv[sys.argv.index("--") + 1]).resolve())
