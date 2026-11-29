"""Grade the public side of the last two windows on the mapped Shancheng house."""
import json
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'rooms'))
from build_rooms import G, Region, SCENE, UVSurface, coordinates


def fade(t):
    t = max(0., min(1., t))
    return t*t*(3.-2.*t)


def build(out):
    layout = json.loads((G/'shancheng_lane.json').read_text())
    house = next(h for h in layout['buildings'] if h['osm'] == 'w704006741@1')
    view = json.loads((HERE.parent/'registration/window-05.json').read_text())['views'][0]
    a, b = map(np.array, (view['front_start'], view['front_end']))
    length = float(np.linalg.norm(b-a))
    along = (b-a)/length
    outside = np.array([along[1], -along[0]])
    if (np.mean(house['wall_base_corners'], axis=0)-a) @ outside > 0:
        outside *= -1
    base = house['floor_z']
    bay = length/house['bays']
    begin, end = 5*bay-.37, length+.43
    def en(u,v):
        return a + along*u + outside*v
    def local(p):
        q = np.array(p[:2])-a
        return q@along, q@outside
    region = Region('mapped-window-verge')
    originals = []
    edits = {}
    # Clip the actual triangle boundary instead of folding it into a steep verge.
    sys.path.insert(0,str(HERE.parent/'public_edges'))
    from recess import subtract_faces
    class Plane:
        height=0.
        def local(self,e,n):return local([e,n])
    front=4.*bay+.16
    back=length+.55
    side=1.89
    for tile in ('00_09','01_09'):
        ob=region.donor(SCENE/'district_500/interior_terrain.blend','COL_Outer500_Surface_'+tile)
        pts=coordinates(ob)
        originals.append(BVHTree.FromPolygons(pts.tolist(),[p.vertices[:] for p in ob.data.polygons]))
        cut=subtract_faces(ob,Plane(),np.array([front,-.16,-100.]),np.array([back,side,140.]),vertical_only=False)
        edits[tile]={'clipped_original_faces':len(cut),'square_metres_of_original_faces':sum(e['area_removed_m2'] for e in cut)}
    def terrain(u,v):
        x,y=en(u,v)
        heights=[t.ray_cast(Vector((x,y,100)),Vector((0,0,-1)),200)[0] for t in originals]
        return max(p.z for p in heights if p is not None)
    flags=region.mesh('COL_Player05_WindowSideDrainageFlags',UVSurface)
    mat=region.pbr('worn grey drainage flags',(.65,.63,.59),'chongqing_district_stone_floor_diff_2k.jpg',
        'chongqing_district_stone_floor_nor_gl_2k.jpg','chongqing_district_stone_floor_rough_2k.png',
        tint=(.72,.72,.67),ambient=.14)
    retaining=region.mesh('COL_Player05_WindowCourtMasonry',UVSurface)
    coping=region.mesh('Player05_HonedCopingAndDrips',UVSurface)
    masonry=region.mossy_wall('grey coursed wall on the uphill side',(.79,.75,.70))
    edge=region.pbr('pale dressed coping stone',(.83,.80,.72),'chongqing_district_concrete_floor_worn_001_diff_2k.jpg',
        'chongqing_district_concrete_floor_worn_001_nor_gl_2k.jpg','chongqing_district_concrete_floor_worn_001_rough_2k.png',ambient=.19)
    sections=[]
    def floor(u,v):
        blend=fade((u-front)/2.35)
        low=base+.072+.006*(u-front)+.014*v
        return (1.-blend)*terrain(u,v)+blend*low+.012
    def quad(mesh,points,mat,tex,normal=None):
        if normal is not None and np.dot(np.cross(np.subtract(points[1],points[0]),np.subtract(points[2],points[0])),normal)<0:
            points=points[::-1];tex=tex[::-1]
        mesh.face(points,mat,tex)
    def face_wall(one,two,direction,axis):
        u0,v0=one;u1,v1=two
        a,b=en(u0,v0),en(u1,v1)
        z0,z1=floor(u0,v0)-.065,floor(u1,v1)-.065
        t0=max(z0+.02,terrain(u0,v0)+.018);t1=max(z1+.02,terrain(u1,v1)+.018)
        metric0=u0 if axis=='u' else v0;metric1=u1 if axis=='u' else v1
        pp=[(*a,z0),(*b,z1),(*b,t1),(*a,t0)]
        quad(retaining,pp,masonry,[(metric0/1.9,z0/1.9),(metric1/1.9,z1/1.9),(metric1/1.9,t1/1.9),(metric0/1.9,t0/1.9)],(*direction,0))
        c=a+direction*.095;d=b+direction*.095
        quad(coping,[(*a,t0+.012),(*b,t1+.012),(*d,t1+.012),(*c,t0+.012)],edge,[(metric0,0),(metric1,0),(metric1,.095),(metric0,.095)],(0,0,1))
        quad(coping,[(*c,t0-.084),(*d,t1-.084),(*d,t1+.012),(*c,t0+.012)],edge,[(metric0,0),(metric1,0),(metric1,.096),(metric0,.096)],(*direction,0))
    for k in range(48):
        s,t=[front+(back-front)*i/48 for i in (k,k+1)]
        for l,r in ((-.16,.22),(.22,.68),(.68,1.28),(1.28,side)):
            corners=[(s,l),(s,r),(t,r),(t,l)]
            pp=[(*en(u,v),floor(u,v)) for u,v in corners]
            quad(flags,pp,mat,[(u/1.64,v/1.64) for u,v in corners],(0,0,1))
        face_wall((s,side),(t,side),-outside,'u')
        u=(s+t)/2
        if begin<u<end:sections.append({'east_north':en(u,.13).tolist(),'original_ground':terrain(u,.13),
                                        'new_verge':floor(u,.13),'sill':base+.92})
    for k in range(9):
        v0,v1=[-.16+(side+.16)*j/9 for j in (k,k+1)]
        face_wall((back,v0),(back,v1),-along,'v')
    region.save(out)
    (out/'window-sections.json').write_text(json.dumps({'way':house['osm'],'floor':base,'tiles':edits,
                        'outside_en':outside.tolist(),'sections':sections},indent=2)+'\n')

if __name__=='__main__':
    build(Path(sys.argv[sys.argv.index('--')+1]).resolve())
