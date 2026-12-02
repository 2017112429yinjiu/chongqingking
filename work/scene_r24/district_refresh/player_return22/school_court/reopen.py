"""Check the editable game set after re-opening the saved file in Blender."""
import bpy,sys,json,hashlib
from pathlib import Path
scene=bpy.context.scene
expected={"GateMasonry","OpenedDoubleGate","CourtSurfaces","BasketballHoopsAndNets","ClassroomWing","CourtyardEnclosure"}
parts={obj.name:{"faces":len(obj.data.polygons),"bounds_local_m":[list(v) for v in obj.bound_box],
                 "uv_corners":len(obj.data.uv_layers.active.data),"parent":obj.parent.name}
       for obj in scene.objects if obj.type=="MESH"}
assert set(parts)==expected
assert all(p["uv_corners"]>0 for p in parts.values())
images={im.name:len(im.packed_file.data) for im in bpy.data.images if im.packed_file}
assert len(images)>=30
source=Path(bpy.data.filepath)
Path(sys.argv[-1]).write_text(json.dumps({"blender":bpy.app.version_string,"source_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),"objects":parts,"packed_images":images},indent=2)+"\n")
