"""Build the hard standing, two planted terraces and a public link from the old tiled house to Matis Street."""
from pathlib import Path
import json,math,sys
import numpy as np
import bpy
from mathutils.kdtree import KDTree
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parent/'rooms'),str(here.parent/'north_lane')]
from build_rooms import Region,UVSurface,SCENE,coordinates
from connect_yards import orient
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def build(out):
    stage=Region('mati-courtyard')
    sources=json.loads((here/'plan.json').read_text())['ways']
    samples=json.loads((here/'grade-control.json').read_text())
    tree=KDTree(len(samples))
    for i,(e,n,h) in enumerate(samples):tree.insert((e,n,0),i)
    tree.balance()
    def grade(en):
        closest=tree.find_n((*en,0),6)
        if closest[0][2]<.0001:return samples[closest[0][1]][2]
        values=np.array([(samples[i][2],1./max(.001,d*d)) for _,i,d in closest])
        return float(values[:,0]@values[:,1]/values[:,1].sum())
    root='chongqing_district_'
    def pbr(name,tex,color):return stage.pbr(name,color,root+tex+'_diff_2k.jpg',root+tex+'_nor_gl_2k.jpg',root+tex+'_rough_2k.png',ambient=.14)
    slabs=pbr('walked grey courtyard flags','stone_floor',(.68,.69,.65))
    border=pbr('smooth granite nosing','concrete_wall_006',(.69,.67,.61))
    wall=stage.mossy_wall('weathered terrace courses',(.61,.60,.54))
    gravel=pbr('mineral planted verge','leaf_scattered_gravel',(.61,.60,.49))
    turf=stage.pbr('living low cover',(.62,.69,.53),'district_500/acceptance_textures/turf-albedo.jpg','district_500/acceptance_textures/turf-normal.jpg','district_500/acceptance_textures/turf-rough.jpg',ambient=.16)
    iron=stage.finish('dark cast drainage iron',(.33,.33,.31),'district_500/acceptance_textures/repair-workshop-steel-albedo.jpg',.1,rough=.72,metal=.41)
    paving=stage.mesh('COL_Player11_PublicCourtToMatiStreet',UVSurface)
    retaining=stage.mesh('COL_Player11_TerraceWallsAndSeatEdges',UVSurface)
    garden=stage.mesh('Player11_GravelTurfAndRainChannel',UVSurface)
    # This is a game court on a measured slope. Both old properties and the mapped carriageway stay in place.
    road=np.asarray(sources['1513362409']['en'])
    a,b=road[:2];direction=(b-a)/np.linalg.norm(b-a);left=np.array([-direction[1],direction[0]])
    end=b+left*2.84
    path=np.array([[-61.77,88.36],[-61.82,91.7],[-61.1,95.0],[-58.55,98.5],
         [-56.9,101.4],[-54.2,104.0],[-51.8,106.9],[-50.55,109.05],end.tolist()])
    d=np.diff(path,axis=0);lens=np.linalg.norm(d,axis=1);at=np.r_[0,lens.cumsum()];unit=d/lens[:,None]
    sides=np.c_[-unit[:,1],unit[:,0]];half=(sides[:-1]+sides[1:]);half/=np.einsum('ij,ij->i',half,sides[1:])[:,None]
    sides=np.vstack((sides[0],half,sides[-1]))
    anchors=np.array([grade(x) for x in path])
    def point(s,v,z=0.):
        i=int(np.clip(np.searchsorted(at,s,'right')-1,0,len(lens)-1));f=(s-at[i])/lens[i]
        center=path[i]+f*d[i];normal=(1-f)*sides[i]+f*sides[i+1]
        en=center+v*normal
        ramp=np.clip(min(s,at[-1]-s)/2.5,0,1)
        level=(1-f)*anchors[i]+f*anchors[i+1]
        return (*en,max(grade(en)+.022,level+.048+.009*v*ramp)+z)
    def top(obj,points,material,scale=1.8):
        orient(obj,points,material,[(x/scale,y/scale) for x,y,z in points],(0,0,1))
    def facing(obj,a,b,c,d,material):
        v=np.array(b)-a;l=np.linalg.norm(v[:2]);dir=(v[1],-v[0],0)
        orient(obj,[a,b,c,d],material,[(0,a[2]/2),(l/2,b[2]/2),(l/2,c[2]/2),(0,d[2]/2)],dir)
    times=np.unique(np.r_[[-.55],np.arange(0,at[-1],.55),at,[at[-1]+.25]])
    for s,t in zip(times,times[1:]):
        for lo,hi,mat in [(-1.43,-1.28,border),(-1.28,-.03,slabs),(-.03,1.01,slabs),(1.01,1.26,border),(1.26,1.43,slabs)]:
            top(paving,[point(s,lo),point(t,lo),point(t,hi),point(s,hi)],mat)
        for side in [-1,1]:
            aa=point(s,1.43*side);bb=point(t,1.43*side)
            facing(retaining,(*aa[:2],grade(aa[:2])-.09),(*bb[:2],grade(bb[:2])-.09),bb,aa,wall)
        # Discrete water entries sit next to the side course with very small, walkable recesses.
        if int(s*3)%5<2 and t-s>.19:
            top(garden,[point(s+.035,1.06,.009),point(s+.091,1.06,.009),point(s+.091,1.20,.009),point(s+.035,1.20,.009)],iron)
    trees=[]
    def terrace(center,axis,extent,width,donor,num):
        c=np.array(center);u=np.array(axis);u=u/np.linalg.norm(u);v=np.array([-u[1],u[0]])
        own=grade(c)
        def pt(x,y):return c+x*u+y*v
        # Model each shell against its own terrain profile and turn its low edge back into the hill.
        corners=[pt(-extent,-width),pt(extent,-width),pt(extent,width),pt(-extent,width)]
        heights=[grade(k) for k in corners];topz=max(own+.26,float(np.mean(heights))+.30)
        for i in range(4):
            aa,bb=corners[i],corners[(i+1)%4];in_a=c+(aa-c)*.93;in_b=c+(bb-c)*.93
            higha=(*aa,max(grade(aa)+.15,topz));highb=(*bb,max(grade(bb)+.15,topz))
            facing(retaining,(*aa,grade(aa)-.09),(*bb,grade(bb)-.09),highb,higha,wall)
            top(retaining,[higha,highb,(*in_b,highb[2]),(*in_a,higha[2])],border)
            inner_a=c+(aa-c)*.78;inner_b=c+(bb-c)*.78
            top(garden,[(*in_a,higha[2]-.055),(*in_b,highb[2]-.055),(*inner_b,highb[2]-.064),(*inner_a,higha[2]-.064)],gravel)
            top(garden,[(*inner_a,higha[2]-.064),(*inner_b,highb[2]-.064),(*c,topz-.065)],turf)
        trees.append({'name':'Player11_CourtTree_'+str(num),'donor':donor,'enu':[*c,topz-.083]})
    # The original 2.7 m residential road turns below this court. Keep the planter inside the yard.
    terrace([-66.4,101.2],[.75,.42],2.41,1.20,'Outer500_Plant_018',1)
    terrace([-57.6,106.9],[.48,.88],2.17,1.24,'Outer500_Plant_010',2)
    terrace([-55.9,117.8],[-.45,.89],3.10,1.42,'Outer500_Plant_018',3)
    # The public satellite and independent footprint agree on the long low rear roof.
    # The smaller neighbouring roof is in deep shade and is only a keep-clear boundary.
    footprint=next(q for q in json.loads((here/'roof-control.json').read_text())['source_footprints'] if q['model_long_roof'])
    ring=np.array(footprint['en']);A,B,C,D=ring
    with bpy.data.libraries.load(str(SCENE/'district_500/outer_district.blend')) as (_,library):library.objects=['COL_Outer500_Surface_03_07']
    ground_mesh=library.objects[0];bpy.context.collection.objects.link(ground_mesh)
    gmesh=BVHTree.FromPolygons(coordinates(ground_mesh).tolist(),[poly.vertices[:] for poly in ground_mesh.data.polygons])
    def local_grade(p):
        pos=gmesh.ray_cast(Vector((*p,100)),Vector((0,0,-1)),170)[0]
        return pos.z if pos else grade(p)
    shell=stage.mesh('COL_Player11_Overture_FFE3_RoofAndWalls',UVSurface)
    edging=stage.mesh('Player11_RoofDripSeatsAndFlashings',UVSurface)
    face=pbr('limewashed weathered backing','concrete_wall_006',(.73,.71,.66))
    gray=pbr('weathered cement roof bedding','concrete_floor_worn_001',(.64,.63,.59))
    # Separate three stepped roof runs on the licensed ring. Elevations and
    # the enclosed wall finish are authored; there is no private entry point.
    for step,(begin,finish) in enumerate([(0.,.33),(.33,.74),(.74,1.)]):
        def roofpoint(t,f):
            return (A+(D-A)*t)*(1-f)+(B+(C-B)*t)*f
        pts=[roofpoint(begin,0),roofpoint(begin,1),roofpoint(finish,1),roofpoint(finish,0)]
        eave=max(local_grade(q) for q in pts)+[3.14,3.42,3.03][step]
        for i in range(4):
            v=pts[i];z=pts[(i+1)%4]
            base1,base2=local_grade(v)-.15,local_grade(z)-.15
            facing(shell,(*v,base1),(*z,base2),(*z,eave),(*v,eave),face)
            facing(edging,(*v,base1+.16),(*z,base2+.16),(*z,base2+.45),(*v,base1+.45),wall)
        for lo,hi in [(0.,.51),(.51,1.)]:
            pp=[(begin,lo),(finish,lo),(finish,hi),(begin,hi)]
            def rh(f):return eave+.08+.92*(1-abs(2*f-1))
            top(shell,[(*roofpoint(t,f),rh(f)) for t,f in pp],gray)
            for t in np.arange(begin+.014,finish,.035):
                top(edging,[(*roofpoint(u,f),rh(f)+.024) for u,f in [(t,lo),(t+.0022,lo),(t+.0022,hi),(t,hi)]],border)
        for t in [begin,finish]:
            v,z=roofpoint(t,0),roofpoint(t,1);mid=roofpoint(t,.51)
            orient(shell,[(*v,eave-.015),(*z,eave-.015),(*mid,rh(.51))],face,[(0,0),(2.6,0),(1.3,.5)],(*(D-A),0))
    stage.save(out)
    solutions=[point(t,0.) for t in np.linspace(0,at[-1],22)]
    (out/'slope-route.json').write_text(json.dumps({'walking_enu':solutions,'mapped_road':'1513362409','old_house':'1413081560','public_shoulder_distance_m':2.84,'trees':trees,'design':'The mapped house and residential street constrain the link. Court paving, planting and positions are authored for play.'},indent=1)+'\n')
if __name__=='__main__':build(Path(sys.argv[sys.argv.index('--')+1]).resolve())
