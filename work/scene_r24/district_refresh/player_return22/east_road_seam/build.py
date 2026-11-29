"""Blender 4.3.2. Reopenable road, shoulders and trimmed game terrain in metres."""
import gzip
import json
import sys
from pathlib import Path
import bpy

HERE=Path(__file__).resolve().parent
ASSET=HERE.parents[3]/'project/chongqing_godot_v05/assets'
LAYER='east-road-seam-09b'
DONORS={'CoreAsphalt':'COL_Road_1189963547_0_asphalt','Footway':'COL_Road_1189963552_0_pavement',
        'Kerb':'COL_Road_1189963552_0_curb_concrete','RoadPaint':'Road_paint_1189963547_line_white',
        'Foundation':'COL_R23_PathFoundations'}
FINISH={'CoreAsphalt':'asphalt_02','Footway':'stone_floor','Kerb':'concrete_wall_006',
        'Foundation':'stone_floor','Shoulder':'leaf_scattered_gravel'}
def texture(kind,ch):
    resolution='1k' if kind=='asphalt_02' else '2k'
    ext='png' if ch=='rough' and kind=='asphalt_02' else 'jpg'
    matches=list(ASSET.glob(f'chongqing_district_{kind}_{ch}_{resolution}.{ext}'))
    if not matches:
        matches=list(ASSET.glob(f'chongqing_district_{kind}_{ch}_{resolution}.*'))
        matches=[p for p in matches if p.suffix in ('.jpg','.png')]
    return matches[0] if matches else None

def material(name):
    key='East seam '+name
    m=bpy.data.materials.get(key)
    if m:return m
    m=bpy.data.materials.new(key);m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=.84
    if name.startswith('Terrain'):
        kind='asphalt_02' if 'Asphalt' in name else 'stone_floor' if 'stone' in name else 'leaf_scattered_gravel'
    else:kind=FINISH.get(name)
    if kind:
        for channel,slot in [('diff','Base Color'),('nor_gl','Normal'),('rough','Roughness')]:
            path=texture(kind,channel)
            if path is None:continue
            img=bpy.data.images.load(str(path),check_existing=True)
            if channel!='diff':img.colorspace_settings.name='Non-Color'
            im=m.node_tree.nodes.new('ShaderNodeTexImage');im.image=img
            out=im.outputs['Color']
            if channel=='nor_gl':
                normal=m.node_tree.nodes.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=.78
                m.node_tree.links.new(out,normal.inputs['Color']);out=normal.outputs['Normal']
            m.node_tree.links.new(out,bs.inputs[slot])
    else:
        bs.inputs['Base Color'].default_value=(.82,.81,.72,1)
    return m

def make_object(name,surfaces):
    vertices=[];lookup={};faces=[];indices=[];loops=[];normals=[]
    mats=[]
    for slot,polys in surfaces.items():
        mats.append(material(slot))
        for poly in polys:
            idx=[]
            for p in poly:
                point=tuple(round(x,6) for x in p[:3])
                if point not in lookup:lookup[point]=len(vertices);vertices.append(point)
                idx.append(lookup[point])
            if len(set(idx))<3:continue
            kept=[i for i,n in enumerate(idx) if n not in idx[:i]]
            faces.append([idx[i] for i in kept]);indices.append(len(mats)-1)
            loops.extend([poly[i][3:5] for i in kept])
            if len(poly[0])>5:normals.extend([poly[i][5:8] for i in kept])
    msh=bpy.data.meshes.new(name);msh.from_pydata(vertices,[],faces)
    obj=bpy.data.objects.new(name,msh);bpy.context.collection.objects.link(obj)
    for m in mats:msh.materials.append(m)
    for p,slot in zip(msh.polygons,indices):p.material_index=slot;p.use_smooth=bool(normals)
    uv=msh.uv_layers.new(name='UVMap')
    assert len(loops)==len(msh.loops)
    uv.data.foreach_set('uv',[x for pair in loops for x in pair])
    if normals:
        assert len(normals)==len(msh.loops)
        msh.normals_split_custom_set(normals)
    msh.update()
    return obj

def build(folder):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    data=json.loads(gzip.decompress((folder/'formation.json.gz').read_bytes()))
    replacements=[]; bindings={};new=[]
    controls=json.loads((folder/'formation-report.json').read_bytes())
    trees=controls['verge_trees']
    markers=bpy.data.collections.new('Retained street tree bases')
    bpy.context.scene.collection.children.link(markers)
    for tree_name, site in trees.items():
        base=bpy.data.objects.new('Base_'+tree_name,None)
        markers.objects.link(base)
        base.empty_display_type='CIRCLE'
        base.empty_display_size=.42
        base.location=site['mesh_enu']
        base['existing_tree']=tree_name
        base['soil_up_m']=site['soil_up']
    for name,slots in data.items():
        obj=make_object(name,slots)
        if name.startswith('COL_Outer500_Surface_'):
            replacements.append(name)
        else:
            new.append(name)
            if next(iter(slots)) in DONORS:bindings[name]=DONORS[next(iter(slots))]
    bpy.context.preferences.filepaths.save_version=0
    # The .blend lives beside this script when installed in a project checkout.
    for img in bpy.data.images:
        if img.filepath and img.source=='FILE':
            img.filepath=bpy.path.relpath(img.filepath,start=str(HERE))
    bpy.ops.wm.save_as_mainfile(filepath=str(folder/(LAYER+'.blend')),compress=True,relative_remap=False)
    bpy.ops.export_scene.gltf(filepath=str(folder/(LAYER+'.glb')),export_format='GLB',
                              export_image_format='NONE',export_lights=False,export_cameras=False)
    # Walk the north footway from the first core joint to the east of the junction.
    walk=controls['footway_stations_enu']
    assert len(walk)>11 and walk[0][2]>10 and 134<walk[-1][0]<139
    surface='East seam Shoulder'
    spec={'new_meshes':new,'replacement_meshes':replacements,'retired_objects':[],
          'verge_trees':{name:{k:v[k] for k in ('mesh_enu','soil_up')} for name,v in trees.items()},
          'core_ground_tip':{'east':100.,'north':-88.,'old_up':9.814,'new_up':9.13},'footway_stations_enu':walk,'player_points':{'grid09-walkway':[walk[0],[*walk[2][:2],walk[2][2]+1.55]],'grid09-east-road':[[99.594,-90.448,9.184],[118.0434,-95.5934,10.08]],
                           'grid09-original-eye':[[99.594,-90.448,9.184],[98.67404,-90.056,10.79102]]},
          'material_donors':bindings,'surface_textures':{surface:'res://assets/'+texture(FINISH['Shoulder'],'diff').name},
          'pbr_maps':{surface:['res://assets/'+texture(FINISH['Shoulder'],'nor_gl').name,'res://assets/'+texture(FINISH['Shoulder'],'rough').name,False,.78]}}
    (folder/(LAYER+'.json')).write_text(json.dumps(spec,indent=1)+'\n')
    print('EAST_SEAM_EXPORTED',len(new),'new meshes,',len(replacements),'terrain tiles')

if __name__=='__main__':build(Path(sys.argv[sys.argv.index('--')+1]).resolve())
