"""Support the exhibit wall, pave the gap by plot 45 and face both sides of plot 46's real back stair."""
from math import ceil,cos,sin,pi
import json,sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'rooms'))
from build_rooms import Region,G,SCENE,UVSurface,coordinates,box

def cylinder(mesh,a,b,r,mat):
    a,b=np.array(a),np.array(b)
    direction=b-a;direction/=np.linalg.norm(direction)
    seed=np.array([0.,0.,1.]) if abs(direction[2])<.8 else np.array([1.,0.,0.])
    left=np.cross(direction,seed);left/=np.linalg.norm(left)
    front=np.cross(direction,left)
    ring=[r*(left*cos(k*pi/7)+front*sin(k*pi/7)) for k in range(14)]
    mesh.solid([tuple(a+d) for d in ring],[tuple(b+d) for d in ring],mat)

def orient(mesh,pts,mat,uv,normal):
    if np.dot(np.cross(np.subtract(pts[1],pts[0]),np.subtract(pts[2],pts[0])),normal)<0:
        pts=pts[::-1];uv=uv[::-1]
    mesh.face(pts,mat,uv)

def build(out):
    ground=json.loads((HERE/'ground-controls.json').read_text())
    site=Region('north-public-yards')
    stem='chongqing_district_'
    def mapped(label,root,suffix,tint):
        return site.pbr(label,tint,stem+root+'_diff_'+suffix+'.jpg',stem+root+'_nor_gl_'+suffix+'.jpg',stem+root+'_rough_'+suffix+'.png',
                        tint=tint,ambient=.18)
    ashlar=site.mossy_wall('retained coursed stone',(.78,.75,.68))
    stone=mapped('brushed flag with mineral inclusions','stone_floor','2k',(.77,.76,.69))
    timber=mapped('stained door leaf and threshold','wood_table_worn','2k',(.49,.41,.32))
    steel=site.finish('brushed tube and fixings',(.41,.44,.44),'district_500/acceptance_textures/repair-workshop-steel-albedo.jpg',.13,metal=.67,rough=.43)
    soil=mapped('settled leaf gravel and soil','leaf_scattered_gravel','2k',(.63,.66,.50))
    # Retaining section from the installed upper edge. The public exhibit and all its openings stay put.
    bank=site.mesh('COL_Player03_BackfilledRetainingTerrace',UVSurface)
    edge=site.mesh('Player03_ReturnsDripAndCap',UVSurface)
    front={}
    for row in ground['03']:front.setdefault(row['u'],{})[round(row['v'],2)]=row
    stations=sorted(front)
    def original(row):return max(val[1] for val in row['parent_surfaces'] if val[0].startswith('COL_Outer500_Surface'))
    def point(s,v):
        row=front[s][v];en=row['en'];old=original(row)
        high=next(x[1] for x in front[s][2.89]['parent_surfaces'] if x[0]=='COL_North41_PublicRetaining')-.21
        mix={2.89:1.,3.1:1.,3.56:1.,4.7:.95,5.8:.57,7.3:0.}[v]
        return (*en,old+(high-old)*mix+.018)
    for a,b in zip(stations,stations[1:]):
        for lo,hi in [(3.1,3.56),(3.56,4.7),(4.7,5.8),(5.8,7.3)]:
            pts=[point(a,lo),point(b,lo),point(b,hi),point(a,hi)]
            orient(bank,pts,stone if hi<=4.7 else soil,[(a/2,lo/2),(b/2,lo/2),(b/2,hi/2),(a/2,hi/2)],(0,0,1))
    for s,idx in [(stations[0],0),(stations[-1],-1)]:
        away=np.array(front[s][3.1]['en'])-np.array(front[stations[1] if idx==0 else stations[-2]][3.1]['en'])
        away/=np.linalg.norm(away)
        for lo,hi in [(2.89,3.1),(3.1,3.56),(3.56,4.7),(4.7,5.8),(5.8,7.3)]:
            a,b=point(s,lo),point(s,hi);oa=original(front[s][lo])-.075;ob=original(front[s][hi])-.075
            pts=[(*a[:2],oa),(*b[:2],ob),b,a]
            orient(bank,pts,ashlar,[(lo/2,oa/2),(hi/2,ob/2),(hi/2,b[2]/2),(lo/2,a[2]/2)],(*away,0))
            qa=tuple(np.array(a)+np.array([away[0]*.06,away[1]*.06,.03]));qb=tuple(np.array(b)+np.array([away[0]*.06,away[1]*.06,.03]))
            orient(edge,[a,b,qb,qa],stone,[(lo,0),(hi,0),(hi,.09),(lo,.09)],(0,0,1))
    # Use the actual currently installed 46 stair tread levels and the ground beyond each flank.
    p=next(x for x in json.loads((G/'layout.json').read_text())['plots'] if x['plot_id']==46)
    angle=p['bearing'];center=np.array(p['east_north']);e=np.array([cos(angle),sin(angle)]);n=np.array([-e[1],e[0]])
    def at(u,v,z):return (*list(center+u*e+(p['depth']/2+v)*n),z)
    mid=p['door_u'];rows={}
    for row in ground['07']:rows.setdefault(int(row['id']),{})[round(row['u']-mid,2)]=row
    stairs=site.mesh('Player07_FittedStoneRisersAndFlanks',UVSurface)
    rails=site.mesh('COL_Player07_ContinuousHandrails',UVSurface)
    door=site.mesh('Player07_ShadedBackDoorReveal',UVSurface)
    def top(row):return max(h[1] for h in row['parent_surfaces'] if h[0]=='COL_Outer500_Retaining_and_boundaries' and h[2]>.6)
    def low(row):return min(h[1] for h in row['parent_surfaces'] if h[0].startswith('COL_Outer500_Surface'))
    steps=[(0.,1.4,0)]+[(1.4+i*.32,1.4+(i+1)*.32,i+2) for i in range(33)]
    checks=[];handrails=[[],[]]
    for i,(a,b,idx) in enumerate(steps):
        h=top(rows[idx][0.]);z=h+.012
        for j in range(4):
            l=mid-1.252+j*2.504/4;r=l+2.504/4
            box(stairs,at,l,r,a+.001,b+.0005,z-.019,z,stone)
        lower=top(rows[idx+1][0.]) if idx<34 else low(rows[idx][1.27])-.015
        box(stairs,at,mid-1.254,mid+1.254,b+.001,b+.013,min(h-.01,lower),z-.006,stone)
        for k,sign in enumerate((-1,1)):
            u=mid+sign*1.263;depth=low(rows[idx][round(sign*1.27,2)])-.09
            pts=[at(u,a,depth),at(u,b,depth),at(u,b,z-.02),at(u,a,z-.02)]
            orient(stairs,pts,ashlar,[(a/1.84,depth/1.84),(b/1.84,depth/1.84),(b/1.84,z/1.84),(a/1.84,z/1.84)],(*list(sign*e),0))
            if i==0 or i%4==1 or i==33:
                v=min(max(a+.10,.18),11.88);u=mid+sign*1.135
                cylinder(rails,at(u,v,z),at(u,v,z+.93),.029,steel)
                box(door,at,u-.068,u+.068,v-.065,v+.065,z,z+.026,steel)
                handrails[k].append((u,v,z))
        checks.append([a,b,h])
    for row in handrails:
        for l,r in zip(row,row[1:]):
            for z,d in ((.92,.036),(.51,.019)):
                cylinder(rails,at(l[0],l[1],l[2]+z),at(r[0],r[1],r[2]+z),d,steel)
    z=p['height']
    for u in (mid-1.055,mid+.96):
        box(door,at,u,u+.085,-.31,.018,z+.015,z+2.41,timber)
    box(door,at,mid-1.05,mid+1.048,-.28,.03,z+2.36,z+2.45,timber)
    # Fixed-open leaf lines the inside jamb, leaving the through passage at its measured level.
    box(door,at,mid-.98,mid-.91,-1.10,-.25,z+.06,z+2.30,timber)
    for h in (.38,1.04,1.90):
        box(door,at,mid-.998,mid-.89,-.38,-.28,z+h,z+h+.062,steel)
    # Connect the space between 45 and 46 to the recorded low end of the Liangtingzi public walk.
    obj_name='COL_Outer500_Surface_08_08'
    with bpy.data.libraries.load(str(SCENE/'district_500/outer_district.blend')) as (_,lib):lib.objects=[obj_name]
    tile=lib.objects[0];bpy.context.collection.objects.link(tile);xyz=coordinates(tile)
    tree=BVHTree.FromPolygons(xyz.tolist(),[p.vertices[:] for p in tile.data.polygons])
    def existing(xy):
        hit=tree.ray_cast(Vector((*xy,100)),Vector((0,0,-1)),200)[0]
        assert hit is not None,xy
        return hit.z
    lane=site.mesh('COL_Player06_ShadedPavedLink',UVSurface);gutter=site.mesh('Player06_ChannelAndKerbJoints',UVSurface)
    line=np.array([[159.65,155.9],[159.40,159.5],[158.75,163.1],[158.16,166.2],[157.55545,169.17816]])
    chain=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]
    def lanept(s,v):
        k=min(len(line)-2,max(0,np.searchsorted(chain,s,side='right')-1));d=(line[k+1]-line[k])/(chain[k+1]-chain[k]);pt=line[k]+(s-chain[k])*d+v*np.array([d[1],-d[0]])
        return (*pt,existing(pt)+.032)
    joins=[]
    for i in range(48):
        a,b=chain[-1]*i/48,chain[-1]*(i+1)/48
        for l,r,mat in [(-1.035,-.87,stone),(-.87,.66,stone),(.66,.78,ashlar),(.78,.97,stone)]:
            pts=[lanept(a,l),lanept(b,l),lanept(b,r),lanept(a,r)]
            orient(lane,pts,mat,[(a/1.60,l/1.60),(b/1.60,l/1.60),(b/1.60,r/1.60),(a/1.60,r/1.60)],(0,0,1))
        if i%3==0:
            pts=[lanept(a+l,v) for l,v in [(0,.676),(.027,.676),(.027,.765),(0,.765)]]
            pts=[(x,y,z+.007) for x,y,z in pts];orient(gutter,pts,steel,[(0,0),(.03,0),(.03,.10),(0,.10)],(0,0,1))
        joins.append(lanept(a,0.))
    joins.append(lanept(chain[-1],0.))
    site.save(out)
    (out/'north-sections.json').write_text(json.dumps({'03_wall_stations':len(stations),'46_back_treads':checks,
              '46_existing_center_width_m':2.50,'46_clear_between_handrails_m':2*(1.135-.036),'06_centerline_enu':joins},indent=2)+'\n')
if __name__=='__main__':build(Path(sys.argv[sys.argv.index('--')+1]).resolve())
