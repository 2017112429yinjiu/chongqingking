"""Inspect the saved Blender source and report the real metric meshes and each linked PBR map."""
from hashlib import sha256
from pathlib import Path
import json
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

directory=Path(sys.argv[sys.argv.index('--')+1])
directory.mkdir(parents=True,exist_ok=True)
guide=json.loads((Path(__file__).resolve().parent/'stations.json').read_bytes())
assert bpy.app.version[:3]==(4,3,2)
parts={}
trees={}
for obj in bpy.context.scene.objects:
    if obj.type!='MESH':
        continue
    assert obj.data.uv_layers.active, obj.name
    coords=[obj.matrix_world@v.co for v in obj.data.vertices]
    parts[obj.name]={'faces':len(obj.data.polygons),'vertices':len(coords),'uv_loops':len(obj.data.uv_layers.active.data),
        'bounds':[[min(k[i] for k in coords) for i in range(3)],[max(k[i] for k in coords) for i in range(3)]],
        'finishes':[m.name for m in obj.data.materials]}
    if obj.name in ('COL_R061_RiversideUpper','COL_R061_LoadingStreet'):
        trees[obj.name]=BVHTree.FromPolygons(coords,[p.vertices[:] for p in obj.data.polygons])
material={}
for m in bpy.data.materials:
    if not m.use_nodes or not m.users:
        continue
    files=[]
    for tex in m.node_tree.nodes:
        if tex.type!='TEX_IMAGE':continue
        path=Path(bpy.path.abspath(tex.image.filepath))
        assert path.is_file(),str(path)
        files.append({'file':path.name,'size':path.stat().st_size,'sha256':sha256(path.read_bytes()).hexdigest(),'color_space':tex.image.colorspace_settings.name})
    if files:
        assert len(files)==3,m.name
        material[m.name]=files
assert len(material)>=8
measures=[]
for pose in guide['views']:
    e,n,_=pose['foot_enu']
    levels={}
    for name,tree in trees.items():
        hit=tree.ray_cast(Vector((e,n,70)),Vector((0,0,-1)))[0]
        assert hit is not None
        levels[name]=hit.z
    assert levels['COL_R061_RiversideUpper']-levels['COL_R061_LoadingStreet']>6.
    measures.append({'station':pose['id'],'levels_m':levels})
report={'blender':bpy.app.version_string,'opened':Path(bpy.data.filepath).name,'parts':parts,'materials':material,'registered_layers':measures}
(directory/'blender-reopen.json').write_text(json.dumps(report,ensure_ascii=False,indent=1)+'\n')
print('CQ_R061_REOPEN',len(parts),len(material),measures)
