"""Complete only the part of OSM 809889604 cropped from the original 200 m asset."""
from pathlib import Path
import json, math, sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'rooms'))
from build_rooms import Region,SCENE,UVSurface,coordinates,box

def build(out):
    spec=json.loads((here/'footprint.json').read_text())
    ring=np.array(spec['remaining_ring'])
    if np.sum(ring[:,0]*np.roll(ring[:,1],-1)-np.roll(ring[:,0],-1)*ring[:,1])<0:ring=ring[::-1]
    # These are the levels on the actual surviving cream residence, measured in its GLB.
    base=36.49336
    pitch=3.12
    roof=55.21336
    source=SCENE/'district_500/outer_district.blend'
    with bpy.data.libraries.load(str(source)) as (_,lib):lib.objects=['COL_Outer500_Surface_06_07']
    tile=lib.objects[0];bpy.context.collection.objects.link(tile)
    verts=coordinates(tile)
    bvh=BVHTree.FromPolygons(verts.tolist(),[p.vertices[:] for p in tile.data.polygons])
    def grade(p):
        point=bvh.ray_cast(Vector((*p,100)),Vector((0,0,-1)),200)[0]
        return point.z if point else base-1.5
    s=Region('mapped-604-wing')
    body=s.mesh('COL_Player10_OSM809889604_NorthWing',UVSurface)
    wall=s.mesh('Player10_EndWall_WindowReveals',UVSurface)
    glass=s.mesh('Player10_PublicFacingWindowLights',UVSurface)
    trims=s.mesh('Player10_TileSillsAndMetalFrames',UVSurface)
    stone=s.mossy_wall('battered foundation courses',(.66,.64,.59))
    stock='chongqing_district_'
    tilemat=s.pbr('warm glazed ceramic wall',(.81,.75,.61),stock+'tile_cream_v4_diff.jpg',
                  stock+'plastered_wall_04_nor_gl_1k.jpg',stock+'plastered_wall_04_rough_1k.png',
                  tint=(.82,.79,.69),ambient=.14,normal_strength=.23)
    render=s.pbr('roughcast window returns',(.61,.60,.55),stock+'plastered_wall_04_diff_1k.jpg',
                 stock+'plastered_wall_04_nor_gl_1k.jpg',stock+'plastered_wall_04_rough_1k.png',
                 tint=(.73,.72,.64),ambient=.16)
    cap=s.pbr('concrete sill and cap',(.71,.69,.61),stock+'concrete_wall_006_diff_2k.jpg',
              stock+'concrete_wall_006_nor_gl_2k.jpg',stock+'concrete_wall_006_rough_2k.png',ambient=.14)
    steel=s.finish('weathered aluminium',(.56,.55,.51),'district_500/acceptance_textures/repair-workshop-steel-albedo.jpg',.10,metal=.47,rough=.48)
    glazing=[]
    for i,tint in enumerate([(.55,.65,.67),(.72,.73,.64),(.46,.54,.57),(.61,.68,.72)]):
        mat=s.finish('patinated residential glass '+str(i),tint,'district_500/return22_textures/patinated-glass.jpg',.15,metal=.23,rough=.36)
        s.tints[mat.name]=tint
        s.map_pbr(mat,'district_500/return22_textures/glass-normal.png','district_500/return22_textures/glass-roughness.png',normal_strength=.18,specular=.47)
        glazing.append(mat)
    # The original internal floor remains open for its whole area. No new private entrance is invented.
    top=[(*p,roof) for p in ring]
    body.solid([(x,y,roof-.25) for x,y,_ in top],top,cap)
    facades=[]
    for k,(a,b) in enumerate(zip(ring,np.roll(ring,-1,axis=0))):
        length=np.linalg.norm(b-a)
        if max(a[1],b[1])<100.002 or length<.18:continue
        axis=(b-a)/length;n=np.array([axis[1],-axis[0]])
        def at(u,v,h):return (*list(a+axis*u+n*v),h)
        def slab(mesh,l,r,inside,outside,low,high,mat):
            box(mesh,at,float(l),float(r),inside,outside,low,high,mat)
        count=max(1,round(length/3.4))
        count=count if length>3.75 else 0
        ground_range=[]
        for i in range(max(1,math.ceil(length/.6))):
            u0=length*i/math.ceil(length/.6);u1=length*(i+1)/math.ceil(length/.6)
            z0=grade(a+axis*u0+n*.06);z1=grade(a+axis*u1+n*.06)
            ground_range.extend((z0,z1))
            body.face([at(u0,.002,min(base-.20,z0-.23)),at(u1,.002,min(base-.20,z1-.23)),
                       at(u1,.002,base+.42),at(u0,.002,base+.42)],stone,
                      [(u0/2,z0/2),(u1/2,z1/2),(u1/2,base/2),(u0/2,base/2)])
        if not count:
            slab(body,0,length,-.23,0.,base+.39,roof-.12,tilemat)
        else:
            for level in range(6):
                datum=base+level*pitch
                for i in range(count):
                    l,r=length*i/count,length*(i+1)/count
                    half=min(.82,(r-l)*.28)
                    mid=(l+r)*.5
                    x0,x1=mid-half,mid+half
                    sill=datum+.89;head=datum+2.33
                    for u,v,lo,hi in [(l,r,datum,sill),(l,r,head,datum+pitch),
                                       (l,x0,sill,head),(x1,r,sill,head)]:
                        slab(body,u,v,-.25,0.,lo,hi,tilemat)
                    depth=-.185
                    for side in [x0+.02,x1-.073,mid-.026]:
                        slab(trims,side,side+.052,depth-.018,depth+.028,sill,head,steel)
                    slab(trims,x0-.065,x1+.065,-.23,.080,sill-.068,sill+.020,cap)
                    for d0,d1 in [(x0+.066,mid-.026),(mid+.026,x1-.068)]:
                        glass.face([at(d0,depth-.020,sill+.055),at(d1,depth-.020,sill+.055),
                                    at(d1,depth-.020,head-.055),at(d0,depth-.020,head-.055)],
                                   glazing[(level//2+i*3+k)%4],[(0,0),(1,0),(1,1),(0,1)])
                    slab(wall,x0,x1,-.246,-.232,sill,head,render)
        slab(trims,0,length,-.25,.055,roof-.13,roof+.045,cap)
        facades.append({'edge':[a.tolist(),b.tolist()],'length':float(length),'regular_windows':count*6,
                        'ground_min_max':list(map(float,[min(ground_range),max(ground_range)]))})
    s.save(out)
    (out/'facades.json').write_text(json.dumps({'way':809889604,'base_m':base,'roof_m':roof,'storeys':6,
             'facades':facades,'interior':'existing first_shift rooms retained; no new private room'},indent=2)+'\n')
if __name__=='__main__':build(Path(sys.argv[sys.argv.index('--')+1]).resolve())
