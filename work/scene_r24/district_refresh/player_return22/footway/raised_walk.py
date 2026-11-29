"""Back the exposed edge of the original ridge walkway and join the higher verge."""
from pathlib import Path
import json,math,sys
import numpy as np,bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parent/'rooms'),str(here.parent/'north_lane')]
from build_rooms import Region,SCENE,G,UVSurface,coordinates
from connect_yards import orient

def build(out):
    group=Region('ridge-public-footway');base='chongqing_district_'
    flag=group.pbr('weathered grey paving',(.72,.72,.67),base+'stone_floor_diff_2k.jpg',base+'stone_floor_nor_gl_2k.jpg',base+'stone_floor_rough_2k.png',normal_strength=.45)
    masonry=group.mossy_wall('stone riser returns',(.63,.64,.56))
    cap=group.pbr('stone nosing',(.78,.76,.69),base+'concrete_wall_006_diff_2k.jpg',base+'concrete_wall_006_nor_gl_2k.jpg',base+'concrete_wall_006_rough_2k.png')
    slab=group.mesh('COL_Player04_ContinuousPublicFootway',UVSurface);skirt=group.mesh('Player04_MasonryReturnsAndJoints',UVSurface)
    with bpy.data.libraries.load(str(SCENE/'district_500/outer_district.blend')) as (_,items):
        items.objects=['COL_Outer500_Surface_05_08','COL_Outer500_Surface_06_08','COL_Outer500_Retaining_and_boundaries']
    for obj in items.objects:bpy.context.collection.objects.link(obj)
    wall=items.objects[-1]
    bvhs=[BVHTree.FromPolygons(coordinates(ground).tolist(),[p.vertices[:] for p in ground.data.polygons]) for ground in items.objects[:-1]]
    def land(en):
        hit=next((p for bvh in bvhs if (p:=bvh.ray_cast(Vector((*en,95)),Vector((0,0,-1)),150)[0]) is not None),None)
        if hit is None:raise ValueError(en)
        return hit.z
    xyz=coordinates(wall);segments=[]
    for f in wall.data.polygons:
        p=xyz[list(f.vertices)]
        if min(p[:,0])<69.60 or max(p[:,0])>91 or not 177<np.mean(p[:,1])<194:continue
        if np.ptp(p[:,2])<1.12:continue
        # Keep the top edge of each original quadrilateral on the public ridge.
        if len(p)!=4:continue
        high=p[np.argsort(p[:,2])[-2:]];high=high[np.argsort(high[:,0])]
        if .5<np.linalg.norm(high[1,:2]-high[0,:2])<2.05:segments.extend(high)
    chain=np.unique(np.round(segments,4),axis=0);chain=chain[np.argsort(chain[:,0])]
    assert len(chain)>=10
    pts=chain[:,:2];d=np.diff(pts,axis=0);length=np.linalg.norm(d,axis=1);cum=np.r_[0,length.cumsum()];axis=d/length[:,None]
    b=np.c_[-axis[:,1],axis[:,0]];mid=b[:-1]+b[1:];mid/=np.einsum('ij,ij->i',mid,b[1:])[:,None];normal=np.vstack((b[0],mid,b[-1]))
    def plan(s,v):
        i=int(np.clip(np.searchsorted(cum,s,side='right')-1,0,len(length)-1));t=(s-cum[i])/length[i]
        return pts[i]+d[i]*t+v*((1-t)*normal[i]+t*normal[i+1])
    plots=json.loads((G/'layout.json').read_text())['plots']
    rings=[]
    for house in plots:
        if house['plot_id'] not in [41,42]:continue
        c=np.array(house['east_north']);angle=house['bearing']
        u=np.array([math.cos(angle),math.sin(angle)])*house['width']/2
        v=np.array([-math.sin(angle),math.cos(angle)])*house['depth']/2
        rings.append(np.array([c-u-v,c+u-v,c+u+v,c-u+v]))
    def frontage(s):
        origin=plan(s,0);n=plan(s,1)-origin;distance=3.48
        for ring in rings:
            for a,b in zip(ring,np.roll(ring,-1,axis=0)):
                matrix=np.column_stack((n,a-b))
                if abs(np.linalg.det(matrix))<.00001:continue
                d,t=np.linalg.solve(matrix,a-origin)
                if 0<=t<=1 and d>.08:distance=min(distance,max(.86,d-.09))
        return distance
    # The original bulk envelope also includes a projecting bay at head height.
    # Taper the outer edge on the existing shoulder, leaving a full walk past that bay.
    scans=json.loads((here/'frontage-clearances.json').read_text())
    def edges(s):
        inner=frontage(s)
        for row in scans:
            distance=row['inner_first_contact_m']-.12+.42*abs(s-row['s'])
            inner=min(inner,distance)
        return min(0.,inner-1.55),inner
    # The original 42 approach crosses this ridge almost perpendicular to the wall.
    # Its second station is the foot of the existing residential stair.
    stair_base = np.array([85.299676, 191.684520])
    gate_s = float((stair_base - pts[0]) @ axis[0])
    def crossing_weight(s):
        distance = abs(s - gate_s)
        t = float(np.clip((3.20 - distance) / 1.95, 0., 1.))
        return t * t * (3. - 2. * t)
    def at(s,v):
        outer,inner=edges(s)
        actual=outer+v if v<0 else outer+v*(inner-outer)/3.48
        en=plan(s,actual);z=land(en)
        # The two ramps meet the public verge without changing the old street under the wall.
        blend=np.clip(min((s+5.)/5.,(cum[-1]+5.-s)/5.),0,1)
        target=np.interp(s,cum,chain[:,2])+.05+.012*v
        if actual>max(.10,inner*.58):target+=(z+.018-target)*np.clip((actual-max(.10,inner*.58))/max(.05,inner-max(.10,inner*.58)),0,1)
        # Behind the retained stone crest, meet the lower original stair landing.
        landward = float(np.clip((actual - .10) / .98, 0., 1.))
        target += (z + .024 - target) * crossing_weight(s) * landward
        return (*en,z+.018+blend*(target-z-.018))
    def approach(s, fraction):
        lip = at(s, -.08)
        outer, _ = edges(s)
        depth = 2.10 * crossing_weight(s)
        en = plan(s, outer - .08 - depth * fraction)
        smooth = fraction * fraction * (3. - 2. * fraction)
        return (*en, lip[2] * (1. - smooth) + (land(en) + .020) * smooth)

    stations=np.unique(np.r_[np.arange(-5.,cum[-1]+5.,.54),cum,cum[-1]+5.,gate_s+np.array([-3.20,-1.25,0.,1.25,3.20])])
    for i,(s,t) in enumerate(zip(stations,stations[1:])):
        if t-s<.006:continue
        for l,r,mat in [(-.08,.12,cap),(.12,.92,flag),(.92,1.93,flag),(1.93,2.12,cap),(2.12,3.48,flag)]:
            p=[at(s,l),at(t,l),at(t,r),at(s,r)]
            orient(slab,p,mat,[(s/2,l/2),(t/2,l/2),(t/2,r/2),(s/2,r/2)],(0,0,1))
        if max(crossing_weight(s), crossing_weight(t)) > .001:
            # Make the short street-side apron meet the lip and existing pavement
            # as actual UV-mapped stone faces that also support the walking body.
            bands = [0., .09, .25, .50, .75, 1.]
            for inner, outer in zip(bands, bands[1:]):
                corners = [approach(s, inner), approach(t, inner),
                           approach(t, outer), approach(s, outer)]
                mat = cap if inner == 0. else flag
                orient(slab, corners, mat, [(x/2., y/2.) for x,y,z in corners], (0,0,1))
        l,r=at(s,-.08),at(t,-.08)
        low=[(*q[:2],min(q[2]-.024,land(q[:2])-.075)) for q in (l,r)]
        vec=plan(t,-.08)-plan(s,-.08)
        orient(skirt,[*low,r,l],masonry,[(s/2,low[0][2]/2),(t/2,low[1][2]/2),(t/2,r[2]/2),(s/2,l[2]/2)],(vec[1],-vec[0],0))
    group.save(out)
    route=[at(s,1.28) for s in np.linspace(-4.8,cum[-1]+4.8,19)]
    (out/'footway-route.json').write_text(json.dumps({'ridge_parent':'COL_Outer500_Retaining_and_boundaries','old_top_enu':chain.tolist(),'outermost_shift_toward_shoulder_m':min(edges(s)[0] for s in stations),'actual_minimum_width_m':min(edges(s)[1]-edges(s)[0] for s in stations),'width_next_to_occupied_fronts_m':[min(frontage(t) for t in stations),max(frontage(t) for t in stations)],'walking_enu':route,'residential_crossing':{'original_stair_base_en':stair_base.tolist(),'ridge_station_m':gate_s,'street_apron_depth_m':2.10,'full_width_along_ridge_m':2.50,'taper_each_side_m':1.95,'type':'authored graded stone apron between the retained ridge and the original residential stair'}},indent=1)+'\n')
if __name__=='__main__':build(Path(sys.argv[sys.argv.index('--')+1]).resolve())
