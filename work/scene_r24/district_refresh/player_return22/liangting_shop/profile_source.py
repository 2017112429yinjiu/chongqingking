"""Slice the installed public meshes in the measured sign frame, then check space above the treads."""
from pathlib import Path
import json,sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from site_frame import ASSETS,LEVEL,ALONG,INWARD,ORIGIN,read

def append(library,names):
    with bpy.data.libraries.load(str(library)) as (src,dst):
        dst.objects=[name for name in src.objects if names(name)]
    for ob in dst.objects:bpy.context.collection.objects.link(ob)

def nameplate(name,face):
    if name=='COL_Shop43_ThreeStreetTrees':return 'street tree wood'
    if 'RegisteredGreenFascia' in name:return 'sign'
    if 'RearStair_43' in name or 'Bearing' in name:return 'game stair and bearings'
    if 'PublicSteps' in name or 'TreadNoses' in name:return 'threshold and treads'
    if 'ArcadePublicSteps' in name or 'SouthSteps' in name:return 'threshold and treads'
    if 'Outer500_Surface_' in name or 'Footway' in name or 'LaneAndShop' in name:return 'public ground'
    if 'JoinedMosaic' in name or 'FoldedCeladon' in name:
        return 'gallery slab' if abs(face.normal.z)>.65 else 'balcony and parapet'
    if 'Building_envelopes' in name:return 'retained building'
    if 'Shop43' in name or 'Player43' in name or 'Review43' in name:return 'public facade'
    return None

def gallery_tree_clearance(tree,route):
    """Sample the whole upper gallery through the standing player's height band."""
    gallery=[]
    for point in route:
        if abs(point[2]-route[0][2])>.005:break
        gallery.append(np.asarray(point))
    closest=None
    narrow=0
    count=0
    for a,b in zip(gallery,gallery[1:]):
        steps=max(1,int(np.ceil(np.linalg.norm(b-a)/.05)))
        for fraction in np.arange(steps+1)/steps:
            foot=a+(b-a)*fraction
            for height in np.linspace(.20,1.60,29):
                centre=foot+[0,0,height]
                hit,_,_,distance=tree.find_nearest(Vector(centre))
                count+=1
                if distance<.32:narrow+=1
                if closest is None or distance<closest['distance_m']:
                    closest={'distance_m':distance,'axis_enu':centre.tolist(),'wood_enu':list(hit)}
    return {'gallery_samples':count,'sample_spacing_m':.05,'axis_height_range_m':[.20,1.60],
            'axis_samples_within_0_32m':narrow,'closest':closest}

def collect(stage,out,layer=None):
    parent=HERE.parent/'public-fronts.blend'
    assert Path(bpy.data.filepath).resolve()==parent.resolve()
    baseline=read(ASSETS/'district_500/return22-fronts.json')
    append(HERE.parents[1]/'acceptance/acceptance-north.blend',lambda n:n.startswith('Review43_') and n not in baseline['retired_objects'])
    if stage=='after':
        plan=read(ASSETS/'district_500/liangting-shop.json')
        for n in plan['replacement_meshes']+plan['retired_objects']:
            assert bpy.data.objects.get(n),n
            bpy.data.objects.remove(bpy.data.objects[n],do_unlink=True)
        append(layer or HERE/'liangting-shop.blend',lambda n:n in plan['new_meshes']+plan['replacement_meshes'])
    bpy.context.view_layer.update()
    cuts={str(c):[] for c in [1.82,4.02,7.46,12.8]};trees={};treads=[];files={}
    for ob in bpy.context.scene.objects:
        if ob.type!='MESH' or not ('43' in ob.name or ob.name in ('COL_Outer500_Surface_06_08','COL_Outer500_Surface_07_08','COL_Outer500_Building_envelopes')):continue
        if 'LeafSprays' in ob.name:continue
        mesh=ob.data;ws=np.asarray([list(ob.matrix_world@p.co) for p in mesh.vertices])
        if not len(ws):continue
        trees[ob.name]=BVHTree.FromPolygons(ws.tolist(),[p.vertices[:] for p in mesh.polygons])
        shift=ws[:,:2]-ORIGIN
        uvh=np.column_stack((shift@ALONG,shift@INWARD,ws[:,2]-LEVEL))
        if ob.name=='COL_Liangtingzi_RearStair_43':
            for f in mesh.polygons:
                if f.normal.z>.95:treads.append(ws[list(f.vertices)])
        files[ob.name]={'faces':len(mesh.polygons),'uv':bool(mesh.uv_layers.active)}
        mesh.calc_loop_triangles()
        inds=np.asarray([list(t.vertices) for t in mesh.loop_triangles])
        triangles=uvh[inds]
        low=triangles.min(axis=1);high=triangles.max(axis=1)
        for key,lines in cuts.items():
            c=float(key)
            ids=np.flatnonzero((low[:,0]<c)&(high[:,0]>=c)&(low[:,1]<3.8)&(high[:,1]>-6)&(low[:,2]<10)&(high[:,2]>-.9))
            for i in ids:
                t=triangles[i];face=mesh.polygons[mesh.loop_triangles[int(i)].polygon_index]
                label=nameplate(ob.name,face)
                if not label:continue
                p=[]
                for a,b in zip(t,np.roll(t,-1,axis=0)):
                    if (a[0]<c)!=(b[0]<c):
                        f=(c-a[0])/(b[0]-a[0]);p.append((a[1:]+f*(b[1:]-a[1:])).round(5).tolist())
                if len(p)==2 and np.linalg.norm(np.subtract(*p))>.002:
                    lines.append({'owner':ob.name,'role':label,'vh':p})
    checks=[];intrusions=[]
    for i,t in enumerate(treads):
        mid=t.mean(axis=0)
        for foot in [mid,*[mid+.68*(v-mid) for v in t]]:
            hits=[]
            for name,tree in trees.items():
                p,_,idx,dist=tree.ray_cast(Vector(foot+[0,0,.035]),Vector((0,0,1)),2.4)
                if p is not None and name!='COL_Liangtingzi_RearStair_43':
                    hits.append({'owner':name,'m_above_foot':float(dist+.035),'enu':list(p)})
            hits.sort(key=lambda h:h['m_above_foot'])
            row={'tread_or_landing':i,'foot_enu':foot.tolist(),'overhead_within_2_435m':hits[:1]}
            checks.append(row)
            if hits and hits[0]['m_above_foot']<1.80:intrusions.append(row)
    result={'stage':stage,'blender':bpy.app.version_string,'sign_origin_en':ORIGIN.tolist(),'sign_floor_up':LEVEL,
            'units':'metres; v positive into frontage, h above shop datum','objects':files,
            'profiles_at_along_m':cuts,'upward_tread_and_landing_polygons':len(treads),
            'headroom_sample_count':len(checks),'clearance_below_1_8_m':intrusions,'headroom':checks}
    if stage=='after':
        result['gallery_to_tree_wood']=gallery_tree_clearance(trees['COL_Shop43_ThreeStreetTrees'],plan['rear_stair']['path_east_north_up'])
    out.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n')
    print('SHOP_PROFILE',stage,len(treads),len(checks),len(intrusions),{k:len(v) for k,v in cuts.items()})
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:];collect(args[0],Path(args[1]),Path(args[2]) if len(args)>2 else None)
