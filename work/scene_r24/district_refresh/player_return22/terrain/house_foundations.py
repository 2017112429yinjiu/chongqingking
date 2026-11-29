"""Reconcile the retained two contextual tiled buildings with the playable terrain.
The house façades/windows are measured from the currently drawn GLB. No private entrance is inferred.
"""
import json,math,sys
from pathlib import Path
import bpy,bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'rooms'))
from build_rooms import Region,SCENE,coordinates,UVSurface
plans=json.loads((HERE/'window-layout.json').read_text())
def ease(t):
    u=min(1.,max(0.,t))
    return u*u*(3-2*u)
def domain(point,edges):
    distance=float('inf')
    inside=False
    x,y=point
    for wall in edges:
        a,b=np.asarray(wall['a']),np.asarray(wall['b'])
        d=b-a;at=max(0,min(1,np.dot(point-a,d)/np.dot(d,d)))
        distance=min(distance,np.linalg.norm(point-a-at*d))
        if (a[1]>y)!=(b[1]>y) and x < a[0]+(y-a[1])*(b[0]-a[0])/(b[1]-a[1]):inside=not inside
    return -distance if inside else distance

def make(out):
    group=Region('house-footings')
    base='chongqing_district_'
    stone=group.mossy_wall('coursed grey earth-retaining masonry',(.68,.65,.60))
    concrete=group.pbr('mineral concrete cap',(.66,.63,.58),base+'concrete_wall_006_diff_2k.jpg',base+'concrete_wall_006_nor_gl_2k.jpg',base+'concrete_wall_006_rough_2k.png',ambient=.13)
    gravel=group.pbr('exposed grey channel stone',(.59,.61,.55),base+'leaf_scattered_gravel_diff_2k.jpg',base+'leaf_scattered_gravel_nor_gl_2k.jpg',base+'leaf_scattered_gravel_rough_2k.png',ambient=.16)
    east=plans['3_7_tile_cream'];west=plans['3_0_tile_cream']
    donors={}
    for key in ['08_06','09_06','00_06']:
        name='COL_Outer500_Surface_'+key
        if key=='00_06':
            ob=group.donor(SCENE/'district_500/outer_district.blend',name)
        else:
            with bpy.data.libraries.load(str(SCENE/'district_500/outer_district.blend')) as (_,linked):linked.objects=[name]
            ob=linked.objects[0];bpy.context.collection.objects.link(ob)
        world=coordinates(ob)
        donors[key]=(ob,BVHTree.FromPolygons(world.tolist(),[p.vertices[:] for p in ob.data.polygons]))
    def ground(e,n):
        for _,tree in donors.values():
            hit=tree.ray_cast(Vector((e,n,120)),Vector((0,0,-1)),230)[0]
            if hit:return hit.z
        return None
    # Two lower repeated rows lie behind the historical grade. The player sees the row 6.10 m above the lowest sash.
    # Regrade only within the district, preserving the remotely visible roof and the original glazing.
    sill=min(p[2] for w in west['walls'] for p in w['glass'])+6.10
    bed=sill-.49
    def west_grade(e,n,h):
        dist=domain(np.array([e,n]),west['walls'])
        w=ease((3.05-dist)/1.87)
        return h+w*(min(h,bed+.018*max(0.,dist))-h)
    ob=donors['00_06'][0];mat=ob.matrix_world
    inv=mat.inverted();bm=bmesh.new();bm.from_mesh(ob.data)
    edges=[ed for ed in bm.edges if all((mat@v.co).x< -226 and 45<(mat@v.co).y<91 for v in ed.verts)]
    bmesh.ops.subdivide_edges(bm,edges=edges,cuts=5,use_grid_fill=True)
    grade=[]
    for v in bm.verts:
        p=mat@v.co
        if p.x>=-227 or not 46<p.y<90:continue
        target=west_grade(p.x,p.y,p.z)
        if abs(target-p.z)>.0001:grade.append(float(p.z-target));v.co=inv@Vector((p.x,p.y,target))
    bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free();ob.data.update()
    foundations=group.mesh('COL_Player09_ContinuousFoundation',UVSurface)
    footing=group.mesh('Player09_FoundationCoping',UVSurface)
    walk=group.mesh('COL_Player15_DrainedWindowApron',UVSurface)
    results={'09':[],'15':[]}
    for tag,plan in [('09',east),('15',west)]:
        z=plan['origin_base'];wall_samples=[]
        for wall in plan['walls']:
            a,b=np.array(wall['a']),np.array(wall['b'])
            tangent=(b-a)/np.linalg.norm(b-a);normal=np.array([tangent[1],-tangent[0]])
            if domain((a+b)/2+normal*.23,plan['walls'])<0:normal=-normal
            parts=math.ceil(wall['length']/.45)
            for index in range(parts):
                p,q=[a+(b-a)*f/parts for f in (index,index+1)]
                if tag=='09':
                    pt,qt=p+normal*.03,q+normal*.03
                    a0,b0=ground(*pt),ground(*qt)
                    if a0 is None or b0 is None:continue
                    low1,low2=min(a0-.17,z-.17),min(b0-.17,z-.17)
                    wall_samples.append(z-min(a0,b0))
                    x0,x1=index*wall['length']/parts,(index+1)*wall['length']/parts
                    foundations.face([(*pt,low1),(*qt,low2),(*qt,z+.055),(*pt,z+.055)],stone,
                        [(x0/2.3,low1/2.3),(x1/2.3,low2/2.3),(x1/2.3,z/2.3),(x0/2.3,z/2.3)])
                    rim=[(*u,v) for u,v in [(pt+normal*.055,z-.10),(qt+normal*.055,z-.10),(qt+normal*.055,z+.057),(pt+normal*.055,z+.057)]]
                    footing.face(rim,concrete)
                    footing.face([rim[-1],rim[2],(*qt-normal*.065,z+.057),(*pt-normal*.065,z+.057)],concrete)
                else:
                    # The west scene boundary is not a new park or an extension of the play envelope.
                    en=[p+normal*.018,q+normal*.018,q+normal*.96,p+normal*.96]
                    if min(v[0] for v in en)<-249.98:continue
                    original=[ground(*v) for v in en]
                    if None in original:continue
                    corners=[(*v,west_grade(*v,h)+.024) for v,h in zip(en,original)]
                    walk.face(corners,gravel,[(index*.45,0.),((index+1)*.45,0.),((index+1)*.45,.94),(index*.45,.94)])
                    wall_samples.append(sill-max(pt[2] for pt in corners))
        assert wall_samples,tag
        results[tag]={'samples':len(wall_samples),'min_m':min(wall_samples),'max_m':max(wall_samples),'meaning':'foundation above ground' if tag=='09' else 'visible sill above channel'}
    results['western_vertex_cuts']={'count':len(grade),'max_m':max(grade),'sill':sill}
    group.save(out);(out/'sections.json').write_text(json.dumps(results,indent=2)+'\n')

if __name__=='__main__':make(Path(sys.argv[sys.argv.index('--')+1]).resolve())
