"""Reconnect the player-visible green-pier span to the two existing carriageway grades."""
from math import cos,sin,pi,hypot
from pathlib import Path
import json,sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'rooms'))
from build_rooms import Region,SCENE,G,read

def smooth(x):
    t=max(0,min(1,x))
    return t*t*(3-2*t)
def build(scope):
    ways=read(here.parents[1]/'street_groups/run/plot-registration.json')['ways']
    points=sorted(ways['1256859184']['east_north'])
    def plan(east):
        for (x0,y0),(x1,y1) in zip(points,points[1:]):
            if x0<=east<=x1:
                slope=(y1-y0)/(x1-x0)
                return y0+(east-x0)*slope,slope
        raise ValueError(east)
    ground=[]
    with bpy.data.libraries.load(str(SCENE/'district_500/outer_district.blend')) as (source,imports):
        imports.objects=[n for n in source.objects if n.startswith('COL_Outer500_Surface_') and n.endswith(('_00','_01','_02'))]
    for obj in imports.objects:bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.update()
    for obj in imports.objects:
        ground.append(BVHTree.FromPolygons([obj.matrix_world@v.co for v in obj.data.vertices],[p.vertices[:] for p in obj.data.polygons]))
    def floor(e,n):
        return next(h.z for b in ground if (h:=b.ray_cast(Vector((e,n,105)),Vector((0,0,-1)),190)[0]) is not None)
    def at(e,offset,zoff=0):
        n,k=plan(e)
        dx=-k/hypot(1,k);dy=1/hypot(1,k)
        x,y=e+offset*dx,n+offset*dy
        # The witnessed centre bay retains its prior grade. Approaches taper to the actual
        # existing game lane, including its crossfall, before reaching either connection.
        alpha=smooth((e+16.)/67.)*smooth((196.-e)/88.)
        height=(1-alpha)*floor(x,y)+alpha*(3.94-.00903*(e-77.64)-.012*abs(offset))
        return (x,y,height+.012+zoff)
    road=scope.mesh('COL_Player02_ThroughCarriageway')
    fascia=scope.mesh('Player02_BoxBeamsAndCoping')
    marks=scope.mesh('Player02_RoadEdgeAndBrokenLines')
    rail=scope.mesh('COL_Player02_FlyoverSideProtection')
    support=scope.mesh('COL_Player02_BearingSeats')
    root='chongqing_district_'
    def pbr(label,base,tone):
        return scope.pbr(label,tone,root+base+'_diff_1k.jpg',root+base+'_nor_gl_1k.jpg',root+base+'_rough_1k.png',tint=tone,ambient=.10)
    asphalt=pbr('weathered upper asphalt','asphalt_02',(.70,.71,.70))
    concrete=scope.pbr('cast weathered bridge concrete',(.69,.70,.67),root+'concrete_wall_006_diff_2k.jpg',root+'concrete_wall_006_nor_gl_2k.jpg',root+'concrete_wall_006_rough_2k.png',tint=(.74,.75,.71),ambient=.17)
    white=scope.finish('faded thermoplastic edge',(.90,.87,.75),'concrete_floor_worn_001_diff_2k.jpg',.08)
    blue=scope.finish('steel blue traffic rail',(.15,.29,.42),metal=.48,rough=.57)
    steel=scope.finish('bearing pads',(.18,.19,.19),metal=.45,rough=.75)
    scope.retired+=['COL_Changbin02_RegisteredFlyoverBay','Changbin02_ParapetAndSoffitRibs']
    def width(e):return 3.13+2.61*smooth((e+9.)/53.)*smooth((187.-e)/72.)
    def depth(e):return .08+.86*smooth((e+16.)/42.)*smooth((196.-e)/48.)
    def strip(mesh,e0,e1,fn0,fn1,z0,z1,mat):
        stations=[(e0,fn0(e0)),(e1,fn0(e1)),(e1,fn1(e1)),(e0,fn1(e0))]
        mesh.solid([at(e,w,z0(e)) for e,w in stations],[at(e,w,z1(e)) for e,w in stations],mat)
    sections=sorted(set([-16.,196.,*[float(v) for v in range(-15,196)],*[x for x,n in points if -16<x<196]]))
    for i,(a,b) in enumerate(zip(sections,sections[1:])):
        half=lambda e:-width(e)
        # The deck skin is shared across every section; no joint slab overlaps its neighbour.
        corners=[(a,half(a)),(b,half(b)),(b,width(b)),(a,width(a))]
        top=[at(e,w) for e,w in corners]
        under=[at(e,w,-depth(e)) for e,w in corners]
        road.face(top,asphalt);road.face(under[::-1],concrete)
        for l,r in [(0,1),(2,3)]:road.face([under[l],under[r],top[r],top[l]],concrete)
        if i==0:road.face([under[3],under[0],top[0],top[3]],concrete)
        if b==sections[-1]:road.face([under[1],under[2],top[2],top[1]],concrete)
        for side in (-1,1):
            line=sorted([side*(width(a)-.51),side*(width(a)-.4)])
            nxt=sorted([side*(width(b)-.51),side*(width(b)-.4)])
            marks.face([at(a,line[0],.007),at(b,nxt[0],.007),at(b,nxt[1],.007),at(a,line[1],.007)],white)
            if -10<=a and b<=189:
                left=lambda e,s=side:min(s*width(e),s*(width(e)-.28))
                right=lambda e,s=side:max(s*width(e),s*(width(e)-.28))
                rise=lambda e:.13+.46*smooth((e+10)/31.)*smooth((189-e)/35.)
                strip(rail,a,b,left,right,lambda e:0.,rise,concrete)
                strip(fascia,a,b,left,right,rise,lambda e:rise(e)+.041,blue)
        if a>=0 and b<=176:
            for fraction in (-.6,.18,.72):
                strip(fascia,a,b,lambda e,s=fraction:width(e)*s-.10,lambda e,s=fraction:width(e)*s+.10,
                      lambda e:-depth(e)-.14,lambda e:-depth(e)+.013,concrete)
        if int(a)%9<3:
            marks.face([at(a,-.048,.008),at(b,-.048,.008),at(b,.048,.008),at(a,.048,.008)],white)
    for station in (7.,29.,126.,150.,169.):
        x,y,z=at(station,2.85)
        low=floor(x,y)-.15;top=z-depth(station)-.22
        if top-low<1.3:continue
        ring=[(x+.43*cos(k*pi/12),y+.43*sin(k*pi/12)) for k in range(24)]
        support.solid([(*p,low) for p in ring],[(*p,top) for p in ring],concrete)
        strip(support,station-.49,station+.49,lambda e:1.96,lambda e:3.74,lambda e:-depth(e)-.26,lambda e:-depth(e)+.01,steel)
    guide=[]
    for e in sections[::2]+[sections[-1]]:
        guide.append(list(at(e,0)))
    owners={'Context_authored_0_6_concrete','Context_authored_0_7_plaster_ochre'}
    source=json.loads((G.parent/'district_r21/layout.json').read_text(encoding='utf-8-sig'))
    rooftop=[r for r in source['rooftops'] if r['donor'] in owners]
    assert len(rooftop)==1
    return {'retired_rooftops':rooftop,'osm_way':1256859184,'west_join_enu':at(-16.,0),'east_join_enu':at(196.,0),'centerline_enu':guide,
            'kept_green_piers':3,'approach_design':'Game grades through the current measured endpoints; intermediate bearing positions are inferred.',
            'purpose':'Upper carriageway over the 2020 documented pier, independent of the adjacent OSM layer-1 ramps.'}

if __name__=='__main__':
    out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
    scope=Region('pier-deck')
    report=build(scope)
    scope.save(out)
    (out/'through-road.json').write_text(json.dumps(report,indent=2)+'\n')
