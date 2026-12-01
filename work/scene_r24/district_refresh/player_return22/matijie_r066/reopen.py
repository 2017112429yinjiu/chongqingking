"""Audit the saved public .blend in a fresh Blender process."""
import json,sys
from pathlib import Path
from collections import Counter
from hashlib import sha256
import bpy
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1])
objects={};images={}
for part in bpy.context.scene.objects:
    if part.type!='MESH':continue
    bounds=[part.matrix_world@Vector(c) for c in part.bound_box]
    objects[part.name]={'faces':len(part.data.polygons),'uv':list(part.data.uv_layers.keys()),
        'min_enu':[min(p[i] for p in bounds) for i in range(3)],'max_enu':[max(p[i] for p in bounds) for i in range(3)]}
for mat in bpy.data.materials:
    if mat.name.startswith('R066 '):
        paths=[n.image.filepath for n in mat.node_tree.nodes if n.type=='TEX_IMAGE' and n.image]
        assert len(paths)==3 and all(Path(bpy.path.abspath(p)).is_file() and p.startswith('//') for p in paths),mat.name
        images[mat.name]=paths
assert len(objects)>=10 and all(v['faces'] and v['uv'] for v in objects.values())
plan=Path(__file__).resolve().parents[4]/'project/chongqing_godot_v05/assets/district_500/matijie-r066.json'
assert set(images)==set(json.loads(plan.read_bytes())['pbr_maps'])
here=Path(__file__).resolve().parent
cut=json.loads((here/'evidence/retaining-cut.json').read_bytes())
name=cut['owner']; revised=bpy.data.objects[name]
source=here.parents[1]/'street_groups/zhongxing_arcade10/zhongxing-arcade10.blend'
lamp=json.loads((here/'evidence/retired-lamp.json').read_bytes())
furniture=bpy.data.objects[lamp['owner']]
with bpy.data.libraries.load(str(source),link=False) as (_,items):items.objects=[name]
props_source=here.parent/'house-rooms.blend'
with bpy.data.libraries.load(str(props_source),link=False) as (_,props_items):props_items.objects=[lamp['owner']]
def polygons(obj):
    data=obj.data;uv=data.uv_layers.active.data
    def signature(face):
        corners=[tuple(round(v,5) for v in (*data.vertices[data.loops[k].vertex_index].co,*uv[k].uv)) for k in face.loop_indices]
        return face.material_index,min(tuple(corners[i:]+corners[:i]) for i in range(len(corners)))
    return Counter(signature(f) for f in data.polygons)
before,after=polygons(items.objects[0]),polygons(revised)
matched=sum((before&after).values())
assert matched==cut['faces_before']-len(cut['matched_parent_faces'])
wall={'parent_blend_sha256':sha256(source.read_bytes()).hexdigest(),'unchanged_faces_with_material_and_uv':matched,
      'original_faces':sum(before.values()),'result_faces':sum(after.values()),'clipped_end_faces':sum((after-before).values())}
old_props,new_props=polygons(props_items.objects[0]),polygons(furniture)
assert not new_props-old_props and sum((old_props-new_props).values())==len(lamp['removed_pole_and_head_faces'])
props={'parent_blend_sha256':sha256(props_source.read_bytes()).hexdigest(),'original_faces':sum(old_props.values()),'unchanged_faces_with_material_and_uv':sum(new_props.values()),'removed_faces':sum((old_props-new_props).values())}
out.write_text(json.dumps({'blender':bpy.app.version_string,'source':Path(bpy.data.filepath).name,'meshes':objects,'materials':images,'retaining_audit':wall,'furniture_audit':props},indent=1)+'\n')
print('R066_REOPEN',len(objects),'meshes',len(images),'three-channel materials')
