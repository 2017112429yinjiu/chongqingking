import bpy,json,sys
from pathlib import Path
objects={o.name:{"position":list(o.location),"members":len(o.instance_collection.objects)} for o in bpy.context.scene.objects if o.instance_collection}
paths={l.name:{"relative":l.filepath,"loaded":not l.is_missing and Path(bpy.path.abspath(l.filepath)).is_file()} for l in bpy.data.libraries}
assert len(objects)==7 and "Lower school court, teaching frontage and pedestrian bridge" in objects and len(paths)>=5 and all(x["loaded"] for x in paths.values()),paths
assert all(x["members"]>0 for x in objects.values()),objects
Path(sys.argv[-1]).write_text(json.dumps({"blender":bpy.app.version_string,"source":Path(bpy.data.filepath).name,"linked_groups":objects,"libraries":paths},indent=1)+"\n")
