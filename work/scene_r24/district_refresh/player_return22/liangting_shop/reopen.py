"""Reopen the independent edit source; verify every authored finish has UVs and three real local maps."""
from pathlib import Path
from hashlib import sha256
import json,sys
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent
game=HERE.parents[3]/'project/chongqing_godot_v05/assets/district_500'
plan=json.loads((game/'liangting-shop.json').read_bytes())
objects={}
materials={}
for ob in bpy.context.scene.objects:
    if ob.type!='MESH':continue
    box=[ob.matrix_world@Vector(c) for c in ob.bound_box]
    objects[ob.name]={'polygons':len(ob.data.polygons),'uv_layers':list(ob.data.uv_layers.keys()),
                      'min_enu':[min(p[i] for p in box) for i in range(3)],'max_enu':[max(p[i] for p in box) for i in range(3)]}
    assert ob.data.uv_layers.active,ob.name
for mat in bpy.data.materials:
    if mat.name not in plan['pbr_maps']:continue
    refs={}
    for node in mat.node_tree.nodes:
        if node.type=='TEX_IMAGE' and node.image:
            path=Path(bpy.path.abspath(node.image.filepath)).resolve()
            assert node.image.filepath.startswith('//') and path.stat().st_size>1024,(mat.name,node.image.filepath)
            refs[node.image.filepath]=sha256(path.read_bytes()).hexdigest()
    assert len(refs)==3,mat.name
    materials[mat.name]=refs
assert set(objects)==set(plan['new_meshes']+plan['replacement_meshes'])
assert set(materials)==set(plan['pbr_maps'])
record={'blender':bpy.app.version_string,'file':Path(bpy.data.filepath).name,'source_sha256':sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
        'objects':objects,'material_maps':materials,'rear_stair':plan['rear_stair']}
Path(sys.argv[-1]).write_text(json.dumps(record,indent=1)+'\n')
print('SHOP_REOPEN',len(objects),len(materials))
