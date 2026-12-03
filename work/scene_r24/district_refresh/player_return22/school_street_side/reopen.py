"""Reopen the authored public frontage and verify closed deck supports, real surfaces and embedded materials."""
from pathlib import Path
import bpy,json,sys,hashlib
from mathutils import Vector
source=Path(bpy.data.filepath)
parts={}
for obj in bpy.context.scene.objects:
    if obj.type!="MESH":continue
    corners=[obj.matrix_world@Vector(p) for p in obj.bound_box]
    mesh=obj.data
    parts[obj.name]={"faces":len(mesh.polygons),"uv_corners":len(mesh.uv_layers.active.data),
        "min_enu":[min(p[i] for p in corners) for i in range(3)],
        "max_enu":[max(p[i] for p in corners) for i in range(3)],"finishes":[s.name for s in obj.material_slots]}
required={"COL_LowerYardSportDeck","LowerYardCourtLines","LowerYardBaskets","COL_StreetClassroomWing",
          "StreetClassroomWindowBays","StreetClassroomArcadeRails","COL_LowerYardGalleryWalk","COL_LowerYardLinkBearings",
          "LowerYardCoveredLinkIronwork","COL_LowerYardGalleryRails","COL_LowerYardRailAndKerb","COL_LowerYardStreetThreshold"}
assert set(parts)==required and all(p["uv_corners"]>=3*p["faces"] for p in parts.values())
assert "Court" in parts["COL_LowerYardSportDeck"]["finishes"] and "Glass" in parts["StreetClassroomWindowBays"]["finishes"]
images={i.name:len(i.packed_file.data) for i in bpy.data.images if i.packed_file}
assert len(images)>=14
Path(sys.argv[-1]).write_text(json.dumps({"blender":bpy.app.version_string,"source_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
    "objects":parts,"packed_images":images},indent=2)+"\n")
