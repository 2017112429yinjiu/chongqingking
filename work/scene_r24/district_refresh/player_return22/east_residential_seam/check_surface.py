"""Compare measured normal-scene contacts on both levels before and after this road extension."""
from pathlib import Path
import collections, json, math, sys

ROAD={'COL_Road_734116595_0_asphalt','COL_Residential734_Road','COL_Residential734_Mouth'}
UPPER='COL_EastRoad_1256840008'
def load(folder,name):return json.loads((folder/name).read_bytes())

def wearing(column):
    # The highest actual support in the residential lane's elevation band includes bare soil in the parent.
    return next((h for h in column if h[2]>.55 and 16. < h[0] < 27. and
                 (h[1] in ROAD or h[1]=='COL_Yard20_CornerSurface' or h[1].startswith(('COL_Terrain_200m','COL_Outer500_Surface','COL_Residential734_','COL_Road_')))),None)

def measure(s):
    sec=s['east_west_profile']
    axis=[]
    for e,n,col in sec:
        if 99.74<=e<=100.26:axis.append([e,n,wearing(col)])
    tracks=[];wrong=[]
    for row in s['road_width_tracks']:
        heights=[];local=[]
        for d,e,n,col in row['track']:
            top=wearing(col)
            if top is None or top[1] not in ROAD:wrong.append([row['fraction'],d,e,n,top])
            if top:
                heights.append(top[0])
                if abs(d)<=.126:local.append([d,*top])
        steps=[abs(b-a) for a,b in zip(heights,heights[1:])]
        tracks.append({'fraction':row['fraction'],'samples':len(row['track']),'max_per_125mm_m':max(steps,default=None),'crossing':local})
    counters=collections.Counter()
    for row in s['centreline_sections']:
        col=next(t[-1] for t in row['offsets'] if t[0]==0.)
        face=wearing(col)
        counters[face[1] if face else 'missing']+=1
    return {'east_west_centre':axis,'perpendicular_tracks':tracks,'total_tracks_samples':sum(r['samples'] for r in tracks),
            'wrong_road_samples':wrong,'centreline_stations':len(s['centreline_sections']),'centreline_first_owners':dict(counters)}

def main(parent,candidate):
    old=load(parent,'surface.json');new=load(candidate,'surface.json')
    a=measure(old);b=measure(new)
    anchors={}
    for field in ('old_lower_and_active_ramp_1256840008','along_ramp_1256840008'):
        rows=old[field];now=new[field]
        same=sum(pa==pb for pa,pb in zip(rows,now))
        upper=[[p[0],p[1],next((v for v in p[2] if v[1]==UPPER and v[2]>.5),None)] for p in now]
        anchors[field]={'samples':len(rows),'all_hits_and_normals_identical':same,'upper':upper,'at_boundary_all_layers':now[len(now)//2]}
    old_near=load(parent,'nearby-nodes.json');new_near=load(candidate,'nearby-nodes.json')
    # Derived local terrain is replaced. Every recorded static tree, facade and street object keeps its transform and bounds.
    def keep(name):return not name.rsplit('/',1)[-1].startswith(('COL_Outer500_Surface','COL_Residential734_'))
    names=set(filter(keep,old_near))|set(filter(keep,new_near))
    diff=[key for key in sorted(names) if old_near.get(key)!=new_near.get(key)]
    protected={'count':len(names),'changed':diff,'paths':sorted(names)}
    mats=new['active_materials']
    textures={k:dict(v) for k,v in mats.items() if k.startswith('COL_Residential734_')}
    quantities=[]
    for row in b['perpendicular_tracks']:
        vals=[h[1] for h in row['crossing']]
        quantities.append(abs(vals[-1]-vals[0]) if len(vals)>1 else 99.)
    recipient=lambda r:next((t for t in r if t[1].startswith(('COL_Outer500_Surface','COL_Road_176034707_')) and t[2]>.55),None)
    host=[]
    for ro,rn in zip(old['mapped_join_on_176034707'],new['mapped_join_on_176034707']):
        for po,pn in zip(ro['offsets'],rn['offsets']):
            was=recipient(po[-1])
            now=next((v for v in pn[-1] if v[2]>.55 and was and abs(v[0]-was[0])<.65),None)
            if was and now:host.append({'en':pn[1:3],'old':was,'new':now,'up_change_m':now[0]-was[0]})
    driving_tracks=collections.Counter();outside=[]
    for station in new['centreline_sections']:
        e,n=station['centre_en']
        if e<100.24:continue
        for lateral,x,y,stack in station['offsets']:
            if abs(lateral)>2.36:continue
            face=wearing(stack)
            actual=face[1] if face else 'missing'
            signed_host=e>119.5 and actual.startswith('COL_Outer500_Surface')
            driving_tracks[actual]+=1
            if actual not in ROAD and not signed_host:outside.append([lateral,x,y,face])
    end=119.8571,-27.4346
    end_street=[sample for sample in host if math.dist(end,sample['en'])<.28]
    ensure={'all_231_signed_width_contacts':not b['wrong_road_samples'] and b['total_tracks_samples']==231,
            'no_vertical_cap_in_half_step_pair':max(quantities)<.05,
            'per_125mm_slope_continuous':max(row['max_per_125mm_m'] for row in b['perpendicular_tracks'])<.034,
            'same_all_upper_and_lower_ramp_contacts':all(v['all_hits_and_normals_identical']==v['samples']==17 and all(p[-1] for p in v['upper']) for v in anchors.values()),
            'whole_new_carriageway_wheel_tracks':bool(driving_tracks) and not outside,
            'same_level_at_mapped_host':bool(end_street) and max(abs(h['up_change_m']) for h in end_street)<.025,
            'same_nearby_existing_static_objects':bool(names) and not diff,
            'all_five_active_meshes_have_uv_and_maps':len(textures)==5 and all(d['uv_vertices']>2 and d['textures'] for d in textures.values())}
    result={'before':a,'after':b,'existing_upper_controls':anchors,'nearby_unchanged_objects':protected,'runtime_materials':textures,
            'joint_max_rise_over_250mm_m':max(quantities),'receiving_street_station_contacts':host,'mapped_host_centre':end_street,
            'whole_new_carriageway':{'five_laterals_m':[-2.35,-1.15,0,1.15,2.35],'owners':dict(driving_tracks),'outside':outside},'checks':ensure}
    (candidate/'comparison.json').write_text(json.dumps(result,indent=1)+'\n')
    print(json.dumps({'checks':ensure,'max_joint_pair_delta_m':max(quantities),'upper_centres':[v['upper'][8] for v in anchors.values()], 'changed_nearby':diff,'materials':list(textures)}))
    return all(ensure.values())
if __name__=='__main__':sys.exit(0 if main(*(Path(p) for p in sys.argv[1:])) else 2)
