"""The player-facing landings of the registered Xinglin gate and Liangtingzi gallery.
Work in the actual two parent terrain tiles. Preserve the through road beyond each apron.
"""
from math import ceil
from pathlib import Path
import json,sys
import bpy,bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parent/'rooms')]
from build_rooms import ACCEPT,SCENE,G,Region,box,coordinates,read
from east.textured_goods import UVSurface

class Edge:
    def __init__(self,a,b,h):
        self.origin=np.array(a);self.along=np.array(b)-self.origin
        self.along/=np.linalg.norm(self.along)
        self.inward=np.array([-self.along[1],self.along[0]])
        self.height=h
    def world(self,u,v,z):
        en=self.origin+u*self.along+v*self.inward
        return (float(en[0]),float(en[1]),self.height+z)
    def local(self,e,n):
        p=np.array((e,n))-self.origin
        return p@self.along,p@self.inward

school=Edge([89.55,188.28],[91.67,189.98],43.011869)
store=Edge([105.56,164.43],[108.85,166.05],36.355399)
def weight(value,a,b,blend):
    t=max(0,min(1,1-max(a-value,value-b,0)/blend))
    return t*t*(3-2*t)
def target(edge,e,n,original):
    u,v=edge.local(e,n)
    if edge is school:
        w=weight(u,-2.64,3.78,1.42)*weight(v,-1.13,3.55,1.33)
        new=edge.height-.024+.009*u+.007*min(0,v)
    else:
        w=weight(u,-2.34,6.20,1.06)*weight(v,-.53,1.40,1.08)
        new=edge.height-.032+.012*u+.018*min(0,v)
    return original+w*(new-original),w


def terrain(scope,name,edge):
    part=scope.donor(SCENE/'district_500/outer_district.blend',name)
    bpy.context.view_layer.update()
    mesh=bmesh.new();mesh.from_mesh(part.data)
    matrix=part.matrix_world
    inv=matrix.inverted()
    geometry=[matrix@v.co for v in part.data.vertices]
    tree=BVHTree.FromPolygons(geometry,[p.vertices[:] for p in part.data.polygons])
    def old(e,n):
        pos=tree.ray_cast(Vector((e,n,95)),Vector((0,0,-1)),190)[0]
        assert pos is not None,(name,e,n)
        return pos.z
    nearby=[]
    for ed in mesh.edges:
        a,b=[matrix@v.co for v in ed.verts]
        u,v=edge.local((a.x+b.x)/2,(a.y+b.y)/2)
        if -8<u<12 and -6<v<9:nearby.append(ed)
    bmesh.ops.subdivide_edges(mesh,edges=nearby,cuts=6,use_grid_fill=True)
    diffs=[]
    for vert in mesh.verts:
        point=matrix@vert.co
        u,v=edge.local(point.x,point.y)
        if not (-6<u<9 and -4<v<6):continue
        h,w=target(edge,point.x,point.y,point.z)
        if w:
            diffs.append(h-point.z)
            vert.co=inv@Vector((point.x,point.y,h))
    bmesh.ops.triangulate(mesh,faces=list(mesh.faces))
    mesh.to_mesh(part.data);mesh.free();part.data.update()
    # Normal install assigns the district terrain shader to these tiles after all layers.
    assert diffs
    return old,{'edited_vertices':len(diffs),'min_change_m':min(diffs),'max_change_m':max(diffs)}


def public_pavement(scope,edge,name,old,u0,u1,v0,v1,surface,side):
    mesh=scope.mesh(name,UVSurface)
    nx,ny=ceil((u1-u0)/.35),ceil((v1-v0)/.35)
    def top(u,v):
        e,n,_=edge.world(u,v,0)
        h,_=target(edge,e,n,old(e,n))
        return (e,n,h+.022)
    for i in range(nx):
        a=u0+(u1-u0)*i/nx;b=u0+(u1-u0)*(i+1)/nx
        for j in range(ny):
            c=v0+(v1-v0)*j/ny;d=v0+(v1-v0)*(j+1)/ny
            corners=[(a,c),(b,c),(b,d),(a,d)]
            mesh.face([top(u,v) for u,v in corners],surface,[(u/.97,v/.97) for u,v in corners])
            for cond,first,last in ((j==0,(a,c),(b,c)),(i==nx-1,(b,c),(b,d)),(j==ny-1,(b,d),(a,d)),(i==0,(a,d),(a,c))):
                if cond:
                    left,right=top(*first),top(*last)
                    mesh.face([(*left[:2],left[2]-.055),(*right[:2],right[2]-.055),right,left],side)


def make(scope):
    stone='chongqing_district_stone_floor_'
    pavement=scope.pbr('split grey flags',(.74,.75,.72),stone+'diff_2k.jpg',stone+'nor_gl_2k.jpg',stone+'rough_2k.png',tint=(.83,.85,.84),ambient=.14)
    masonry=scope.finish('grey stone reveals',(.57,.58,.55),'brick_wall_08_diff_2k.jpg',.14)
    footing=scope.finish('dressed bearing stones',(.68,.67,.64),'stone_wall_05_diff_2k.jpg',.15)
    panel=scope.finish('shaded blue limewash',(.48,.57,.52),'concrete_wall_006_diff_2k.jpg',.12)
    a,am=terrain(scope,'COL_Outer500_Surface_06_08',school)
    b,bm=terrain(scope,'COL_Outer500_Surface_07_08',store)
    public_pavement(scope,school,'Player42_SchoolFlagApron',a,-2.80,4.10,-1.22,.43,pavement,footing)
    public_pavement(scope,store,'Player43_LaneAndShopThreshold',b,-2.40,6.22,-.92,.29,pavement,footing)
    # Exact parent tread levels. Separate collision and the original fan mosaic remain aligned.
    stairs=scope.mesh('COL_Player42_PublicEntranceSteps')
    for i in range(3):
        box(stairs,school.world,.247,3.064,.31+i*.29,1.18,-.14,.148*(i+1)-.003,footing)
    box(stairs,school.world,-.052,3.391,1.18,3.43,-.17,.443,footing)
    # Side returns close the ends of the gate masonry on the downslope face.
    ends=scope.mesh('COL_Player42_GateStoneReturns')
    box(ends,school.world,-2.41,-2.22,.46,1.72,-.27,.43,footing)
    box(ends,school.world,-2.36,-.13,1.49,1.70,-.28,.39,masonry)
    box(ends,school.world,3.16,3.49,.46,2.77,-.14,.39,footing)
    # Join the observed shop bays to the residential plinth. Each return reaches the old
    # wall plane; the public passage stops at the recessed gate. The two stair runs are separate.
    body=scope.mesh('COL_Player43_ArcadeLoadBearingReturns')
    for x0,x1 in [(-2.19,-1.92),(-.18,.015),(3.63,3.83),(5.91,6.16)]:
        box(body,store.world,x0,x1,.28,1.52,-.25,2.58,masonry)
    for u0,u1,front in [(-2.19,.43,-.56),(.43,3.20,-.81),(3.20,6.10,-.44)]:
        for z in (2.58,5.04):
            box(body,store.world,u0,u1,front+.15,1.39,z-.116,z+.004,footing)
            box(body,store.world,u0,u0+.17,.91,1.40,z+.16,z+2.0,masonry)
            box(body,store.world,u1-.17,u1,.91,1.40,z+.16,z+2.0,masonry)
            box(body,store.world,u0,u1,1.24,1.39,z+.16,z+2.0,panel)
    step=scope.mesh('COL_Player43_ArcadePublicSteps')
    for i in range(3):
        box(step,store.world,.12,3.40,.11+i*.255,1.12,-.13,.13*(i+1)-.003,footing)
    box(step, store.world,.10,3.42,1.12,1.32,-.14,.387,footing)
    return {'42':am,'43':bm,'datum_42':school.height,'datum_43':store.height}


if __name__=='__main__':
    out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
    scope=Region('public-fronts')
    result=make(scope)
    sys.path.insert(0,str(here))
    from recess import carve
    result["recess"]=carve(scope,store,here.parent/"house-rooms.blend",ACCEPT/"acceptance-north.blend",read(G/"return22-rooms.json"))
    scope.save(out)
    (out/'terrain-grade.json').write_text(json.dumps(result,indent=2)+'\n')
