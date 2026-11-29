"""Use measured first-shift ground to fix both approach cameras and the two-direction wheel course."""
import json, math, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def register(measured):
    c=json.loads((HERE/'controls.json').read_bytes())
    survey=json.loads((measured/'surface.json').read_bytes())
    rows=survey['centreline_sections']
    def centre_height(at):
        row=min(rows,key=lambda r:math.dist(at,r['centre_en']))
        _,e,n,hits=next(s for s in row['offsets'] if not s[0])
        usable=[h for h in hits if h[2]>.5 and (h[1] in ('COL_Road_734116595_0_asphalt','COL_Road_176034707_0_asphalt','COL_Yard20_CornerSurface') or h[1].startswith(('COL_Terrain_200m','COL_Outer500_Surface')))]
        assert usable,(at,hits)
        return [e,n,usable[0][0]]
    def cam(e,offset=1.62):
        row=min(rows,key=lambda r:abs(r['centre_en'][0]-e))
        p=centre_height(row['centre_en']);p[2]+=offset
        return p
    poses=[('approach-from-the-core',cam(95.5),cam(108.1,.55)),
           ('return-to-the-old-road',cam(104.7),cam(95.8,.75)),
           ('junction-and-footpath',cam(118.75),cam(109.4,.66))]
    edge=survey['road_width_tracks'][0]['track'][23]
    pos=[edge[1]-.70,edge[2]-.56,c['old_road_centre_enu'][2]+.52]
    poses.append(('low-wheel-seam',pos,cam(99.9,.02)))
    guide={'source_commit':'de60bd1d7466dc49818e933c7a47e361bc415d8b','actor_from_reported_eye':False,
           'views':[{'id':name,'eye_enu':eye,'target_enu':target,'fov_deg':68,'resolution':[1280,720],'pixels':[]} for name,eye,target in poses],
           'wheel_course_enu':[[e,n,centre_height([e,n])[2]] for e,n in c['wheel_course_en']]}
    (HERE/'guide.json').write_text(json.dumps(guide,indent=1)+'\n')
    if 'curbs_at_original_end' in survey:
        controls={'engine':survey['engine'],'basis':'Original COL_Road_734116595_0_curb_concrete. Full-detail casts just inside the preserved core stone on both sides. Distances measured along the mapped outgoing road, heights in ENU up metres.','tracks':[]}
        for row in survey['curbs_at_original_end']:
            top=[]
            for d,e,n,stack in row['track']:
                if d not in (-.027,-.003):continue
                h,owner,up=stack[0]
                assert owner=='COL_Road_734116595_0_curb_concrete'
                top.append([d,h,e,n,up])
            assert len(top)==2
            controls['tracks'].append({'side':row['side'],'lateral_m':row['lateral_m'],'original_upper_support':top})
        (HERE/'kerb-controls.json').write_text(json.dumps(controls,indent=1)+'\n')
if __name__=='__main__':register(Path(sys.argv[1]))
