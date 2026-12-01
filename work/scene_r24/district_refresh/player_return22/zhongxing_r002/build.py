"""Build the surveyed contact between Zhongxing Road, its stop and the playable market."""
from pathlib import Path
from math import ceil
import json,sys
import bpy,bmesh
import numpy as np
from mathutils import Vector
HERE=Path(__file__).resolve().parent
SCENE=HERE.parents[2]
ASSETS=SCENE.parent/'project/chongqing_godot_v05/assets'
sys.path[:0]=[str(HERE),str(HERE.parents[1]/'street_groups')]
from geometry import read, Ground, en, place, chart, NORTH, SOUTH, OLD, AXIS, LENGTH
from factory import Mesh

OUT=Path(sys.argv[sys.argv.index('--')+1]).resolve()
OUT.mkdir(parents=True,exist_ok=True)
ground=Ground(read(HERE/'parent-ground.json'))
textures={};pbr={};aliases={}
OLD_MARKET=HERE.parents[1]/'street_groups/zhongxing/collectibles/collectibles-market.blend'
TRIM=('COL_Huihuigou_SharedPodium','Huihuigou_Recessed_Glazing_Louvers_and_Plinths')
def material(label,base,res,tint):
    m=bpy.data.materials.new('R002 '+label);m.diffuse_color=(*tint,1);m.use_nodes=True
    surf=m.node_tree.nodes.get('Principled BSDF')
    surf.inputs['Roughness'].default_value=.88
    names=['chongqing_district_'+base+'_'+q+'_'+res+ext for q,ext in (('diff','.jpg'),('nor_gl','.jpg'),('rough','.png'))]
    for i,n in enumerate(names):
        path=ASSETS/n
        assert path.is_file(),path
        im=bpy.data.images.load(str(path),check_existing=True)
        im.filepath='//../../../../project/chongqing_godot_v05/assets/'+n
        u=m.node_tree.nodes.new('ShaderNodeTexImage');u.image=im
        if i:im.colorspace_settings.name='Non-Color'
        if i==0:
            mix=m.node_tree.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1.;mix.inputs[2].default_value=(*tint,1)
            m.node_tree.links.new(u.outputs['Color'],mix.inputs[1]);m.node_tree.links.new(mix.outputs[0],surf.inputs['Base Color'])
        elif i==1:
            normal=m.node_tree.nodes.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=.65
            m.node_tree.links.new(u.outputs['Color'],normal.inputs['Color']);m.node_tree.links.new(normal.outputs[0],surf.inputs['Normal'])
        else:m.node_tree.links.new(u.outputs['Color'],surf.inputs['Roughness'])
    textures[m.name]='res://assets/'+names[0];pbr[m.name]=['res://assets/'+names[1],'res://assets/'+names[2],False,.65,.40]
    return m
def cut(poly,axis,bound,keep_above):
    if not poly:return []
    result=[];a=poly[-1];fa=(a[axis]-bound)*(1 if keep_above else -1)
    for b in poly:
        fb=(b[axis]-bound)*(1 if keep_above else -1)
        if (fa>=0)!=(fb>=0):
            result.append(a+(b-a)*(fa/(fa-fb)))
        if fb>=0:result.append(b)
        a,fa=b,fb
    return result
def band(mesh,faces,s0,s1,o0,o1,lift,mat):
    for raw in faces:
        if max(v[0] for v in raw)<s0 or min(v[0] for v in raw)>s1:continue
        poly=list(raw)
        for axis,bound,positive in ((0,s0,True),(0,s1,False),(1,o0,True),(1,o1,False)):poly=cut(poly,axis,bound,positive)
        if len(poly)<3:continue
        a=poly[0]
        area=sum((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]) for b,c in zip(poly[1:],poly[2:]))
        if abs(area)<1.e-6:continue
        if area<0:poly.reverse()
        mesh.face([(*en(s,o),z+lift) for s,o,z in poly],mat)
def junction():
    asphalt=material('road asphalt','asphalt_02','1k',(.79,.80,.80))
    red=material('muted bus bay','concrete_floor_worn_001','2k',(.61,.32,.29))
    flags=material('grey public flags','stone_floor','2k',(.81,.83,.82))
    stone=material('stone kerb','concrete_wall_006','2k',(.72,.75,.73))
    white=material('worn painted margin','concrete_floor_worn_001','2k',(.92,.93,.89))
    road=Mesh('COL_R002_Carriageway');walk=Mesh('COL_R002_PublicFootway');edge=Mesh('COL_R002_Kerb')
    apron=Mesh('COL_R002_MainAndSideAprons');paint=Mesh('R002_BusBayMarking')
    faces=[[np.array([*chart(e,n),z]) for e,n,z in row] for row in ground.tris]
    join=LENGTH+3.10
    band(road,faces,join,44.5,5.99,18.5,.027,asphalt)
    band(road,faces,24.25,39.95,6.64,8.89,.037,red)
    band(paint,faces,24.25,39.95,8.89,9.02,.043,white)
    band(walk,faces,join,44.5,-.16,5.99,.080,flags)
    # The camera starts just south of the former arcade paving. Meet its exact outer ends.
    band(road,faces,-8.8,-6.15,7.08,15.15,.027,asphalt)
    band(walk,faces,-8.8,-6.15,.2,7.08,.080,flags)
    for s in np.linspace(join,44.5,ceil(44.5-join)+1)[:-1]:
        t=min(44.5,s+(44.5-join)/ceil(44.5-join));ring=[(s,5.88),(t,5.88),(t,6.22),(s,6.22)]
        low=[];high=[]
        for k,o in ring:
            xy=en(k,o);h=ground.height(*xy);low.append((*xy,h-.035));high.append((*xy,h+.082))
        edge.solid(low,high,stone)
    dz=-.12
    # Preserve both original flights. Blend the uneven native street to the first nose.
    def landing(x0,x1,y0,y1,along_x,first_nose):
        def top(i,j):
            u,v=i/20.,j/18.
            x=x0+(x1-x0)*(u if along_x else v)
            y=y0+(y1-y0)*(v if along_x else u)
            xy=place(x,y)
            base=ground.height(*xy)+.085
            # The public footway crosses this apron along its side. Feather the side into the same flagstones.
            across=min(v,1.-v)*(y1-y0 if along_x else x1-x0)
            blend=min(1.,max(0.,across/(.90 if along_x else .32)))
            fraction=u*u*(3.-2.*u)*blend*blend*(3.-2.*blend)
            return (*xy,base+max(0.,first_nose-base)*fraction)
        for i in range(20):
            for j in range(18):
                pts=[top(i,j),top(i+1,j),top(i+1,j+1),top(i,j+1)]
                if not along_x:pts.reverse()
                apron.face(pts,flags)
        # The two side returns are at street level. Close only the free edges down to the supporting terrain.
        boundary=[(i,0) for i in range(21)]+[(20,j) for j in range(1,19)]+[(i,18) for i in range(19,-1,-1)]+[(0,j) for j in range(17,0,-1)]
        rim=[top(i,j) for i,j in boundary]
        if not along_x:rim.reverse()
        for a,b in zip(rim,rim[1:]+rim[:1]):
            apron.face([(*a[:2],ground.height(*a[:2])-.025),(*b[:2],ground.height(*b[:2])-.025),b,a],stone)
    landing(217.68,219.354,190.76,196.61,True,52.388+.151999+dz-.055)
    landing(226.20,228.22,179.30,184.005,False,51.54343+dz-.055)
    return [m.save() for m in (road,walk,edge,apron,paint)],dz
def trim_originals():
    with bpy.data.libraries.load(str(OLD_MARKET),link=False) as (src,dst):dst.objects=list(TRIM)
    objects=[]
    for o in dst.objects:
        bpy.context.collection.objects.link(o)
        bm=bmesh.new();bm.from_mesh(o.data)
        # The original southern trial bays cross the proven public arcade. The joint sits on its measured north cap.
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1.e-5,
                               plane_co=Vector((0,OLD[1],0)),plane_no=Vector((0,1,0)),clear_inner=True)
        remnants=[f for f in bm.faces if max(abs(v.co.y-OLD[1]) for v in f.verts)<.0001 and f.normal.y>.98]
        if remnants:bmesh.ops.delete(bm,geom=remnants,context='FACES')
        bm.to_mesh(o.data);bm.free();o.data.update()
        materials={}
        for slot in o.material_slots:
            previous=slot.material.name
            alias='R002 original '+previous
            donor=bpy.data.materials.get(alias) or bpy.data.materials.new(alias)
            donor.diffuse_color=slot.material.diffuse_color
            # The normal game restores the original textured material after import.
            slot.material=donor;materials[alias]=previous
        aliases[o.name]=materials;objects.append(o)
    return objects
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    new,dz=junction();old=trim_originals()
    bpy.data.orphans_purge(do_recursive=True)
    bpy.context.preferences.filepaths.save_version=0
    for o in bpy.context.selected_objects:o.select_set(False)
    for o in new+old:o.select_set(True)
    plan={'new_meshes':[o.name for o in new],'replacement_meshes':list(TRIM),'retired_objects':[],'borrowed_materials':aliases,
          'surface_textures':textures,'pbr_maps':pbr,'surface_tints':{m.name:list(m.diffuse_color[:3]) for m in bpy.data.materials if m.name in textures},
          'original_bay_en':OLD.tolist(),'join_to_arcade_en':NORTH.tolist(),'facade_axis_en':AXIS.tolist(),'hall_vertical_offset_m':dz,
          'player_points':{'zhongxing-r002':[[231.58,146.83,45.651],[243.58,148.09,47.81]],'zhongxing-r002-stop':[[*en(17.,3.5),ground.height(*en(17.,3.5))+.09],[*en(21.,-.4),52.45]]}}
    (OUT/'zhongxing-r002.json').write_text(json.dumps(plan,indent=1,ensure_ascii=False)+'\n')
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'zhongxing-r002.blend'),compress=True)
    bpy.ops.export_scene.gltf(filepath=str(OUT/'zhongxing-r002.glb'),use_selection=True,export_format='GLB',export_image_format='NONE',export_lights=False,export_cameras=False)
    print('CQ_R002_BUILD',[(o.name,len(o.data.polygons)) for o in new+old])
if __name__=='__main__':main()
