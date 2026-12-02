"""Run after opening each saved repair source in Blender 4.3.2."""
from pathlib import Path
import bpy,json,hashlib,sys
p=Path(bpy.data.filepath)
assert bpy.app.version[:3]==(4,3,2),bpy.app.version
meshes={o.name:{"faces":len(o.data.polygons),"uv_loops":len(o.data.uv_layers.active.data) if o.data.uv_layers.active else 0}
        for o in bpy.context.scene.objects if o.type=="MESH"}
assert meshes and all(v["faces"]>0 and v["uv_loops"]>0 for v in meshes.values()),meshes
paths={}
for im in bpy.data.images:
    if im.source=='FILE' and im.filepath:
        path=Path(bpy.path.abspath(im.filepath,library=im.library))
        paths[im.name]=path.is_file() or bool(im.packed_file)
assert all(paths.values()),[p for p,found in paths.items() if not found]
Path(sys.argv[-1]).write_text(json.dumps({"source":p.name,"sha256":hashlib.sha256(p.read_bytes()).hexdigest(),
        "blender":bpy.app.version_string,"objects":meshes,"image_paths_resolve":paths},indent=1)+"\n")
