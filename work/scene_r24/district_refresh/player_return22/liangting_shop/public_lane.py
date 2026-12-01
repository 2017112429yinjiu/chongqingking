"""Join the shoulder to the mapped Liangtingzi alignment and the existing public treads."""
from math import ceil, cos, sin
from pathlib import Path
import runpy
import bpy
import numpy as np
from frontage import front_plane
from site_frame import HERE, ASSETS, UVSurface, box, interval, local, point, post, read

def lane(s,m):
    way=read(HERE.parents[1]/'street_groups/run/plot-registration.json')['ways']['1025797976']['east_north']
    ends=[local(*way[k]) for k in (3,4)]
    def lane_edge(u):
        (a,c),(b,d)=ends
        return c+(u-a)*(d-c)/(b-a)+1.255
    def kerb(u):return -2.66+.043*u
    def wall(u):
        if -.5<u<3.55: return .115
        return front_plane(u)+.12
    band=s.mesh('COL_Shop43_PublicFootway',UVSurface)
    verge=s.mesh('Shop43_LaneShoulderAndDrain',UVSurface)
    pits=[(-9.62,kerb(-9.62)+.64),(3.00,-2.06),(12.4,kerb(12.4)+.71)]
    def grade(u,v,rise):return point(u,v,s.grade(u,v)+rise)
    us=sorted(set(np.linspace(-14.65,16.0,93).tolist()+[-.501,-.499,3.549,3.551]+[u+k for u,v in pits for k in (-.49,.49)]))
    for a,b in zip(us,us[1:]):
        for mesh,v0,v1,high,mat in [(verge,lane_edge,kerb,.024,m['road']),(band,kerb,wall,.049,m['flags'])]:
            for i in range(9):
                lo=i/9;hi=(i+1)/9
                ring=[(u,v0(u)+(v1(u)-v0(u))*f) for u,f in [(a,lo),(b,lo),(b,hi),(a,hi)]]
                mid=np.mean(ring,axis=0)
                if mesh is band and any(abs(mid[0]-u)<.477 and abs(mid[1]-v)<.37 for u,v in pits):
                    # A porous, inset grate covers the original substrate around the tree root.
                    finish=m['iron']
                else: finish=mat
                coords=[grade(u,v,high) for u,v in ring]
                uvs=[(u/1.68,v/1.68) for u,v in ring]
                for tri in [(0,1,2),(0,2,3)]:
                    mesh.face([coords[i] for i in tri],finish,[uvs[i] for i in tri])
                if mesh is band and i==0:
                    e,f=coords[:2]
                    mesh.face([(*e[:2],e[2]-.061),(*f[:2],f[2]-.061),f,e],m['stone'])
        ring=[(a,kerb(a)),(b,kerb(b)),(b,kerb(b)+.14),(a,kerb(a)+.14)]
        verge.face([grade(u,v,.057) for u,v in ring],m['stone'])
    for a,v in pits:
        for u in np.arange(a-.40,a+.40,.113):
            p,q=grade(u,v-.32,.059),grade(u,v+.32,.059)
            # Narrow gaps are incised into the tree grate, not new collision.
            verge.face([p,q,(q[0]+.018,q[1],q[2]),(p[0]+.018,p[1],p[2])],m['recess'])
    for a in (-11.66,-5.14,.61,6.93,12.84):
        v=kerb(a)-.17;z=s.grade(a,v)
        box(verge,point,a-.22,a+.22,v-.068,v+.068,z+.021,z+.045,m['iron'])
        for k in range(8):box(verge,point,a-.195+.052*k,a-.17+.052*k,v-.057,v+.057,z+.042,z+.054,m['rail'])
    return pits

def greenery(s,m,pits):
    shapes=runpy.run_path(str(HERE.parents[1]/'street_groups/nanqu_rail_grade/build_landside.py'))
    wood=s.mesh('COL_Shop43_ThreeStreetTrees')
    for i,((u,v),height,width) in enumerate(zip(pits,(8.4,8.8,9.1),(6.2,5.5,6.6))):
        seed=4300+i;z=s.grade(u,v)
        points=[(u,v,z-.08),(u-.08,v+.012,z+2.40),(u-.23,v+.14,z+4.5),(u+.08,v-.07,z+6.6)]
        for a,b,r0,r1 in zip(points,points[1:],(.135,.114,.079),(.114,.079,.036)):
            post(wood,a,b,r0,m['bark'],r1,12)
        for k in range(7):
            angle=k*2.37+i
            start=(u-.14,v+.07,z+3.9+.26*(k%3))
            reach_u=1.44*cos(angle)
            reach_v=1.44*sin(angle)
            if i==1:
                # This tree shares its upper level with the gallery. Train the lower limbs
                # along the street, keeping the crown and the trunk on their registered pit.
                reach_v=min(reach_v,.10)
            if i==2:
                # At the east return the upper gallery runs along the tree's west side.
                reach_u=max(reach_u,-.10)
            end=(u+reach_u,v+reach_v,z+5.9+.23*(k%4))
            post(wood,start,end,.055,m['bark'],.017,8)
        name='Shop43_LeafSprays_%d'%i
        data=shapes['canopy'](name,shapes['lower_lobes'](seed),seed,m['leaf'],spread=1.06,leaf_size=(.030,.053),density=76)
        crown=bpy.data.objects.new(name,data);crown.location=point(u,v,z+.08);crown.scale=(width,width*.95,height)
        crown.rotation_euler.z=i*1.71;bpy.context.collection.objects.link(crown);s.attached_art.append(crown)
