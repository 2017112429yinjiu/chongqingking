"""Check the uppermost physical wearing face over the full width at each measured joint."""
import json
import sys
from pathlib import Path
from compare import ground, sections

EXPECTED = {
    'nanqu': {'COL_EastSeam_Nanqu','COL_Road_1189963547_0_asphalt'},
    'zhongxing_south': {'COL_EastSeam_ZhongxingSouth','COL_Road_1189963552_0_asphalt'},
    'zhongxing_north': {'COL_EastSeam_ZhongxingNorth','COL_Road_1189963552_0_asphalt'},
    'accepted_branch': {'COL_EastSeam_ZhongxingNorth','COL_NanquGrade_EastApproachingBranch'},
}

def report(folder):
    data=json.loads((folder/'ground.json').read_bytes())
    heights=json.loads(Path(__file__).with_name('rings.json').read_bytes())
    result={'core_boundary_sections':sections(data),'skewed_road_joints':{}}
    for name,tracks in data['skewed_joint_tracks'].items():
        missed=[];steps=[];tested=0;higher=[]
        for row in tracks:
            previous=None
            for d,e,n,layers in row['track']:
                top=ground(layers)
                tested+=1
                first=next((h for h in layers if h[2]>.45 and abs(h[0]-heights[name][0][2])<1.5),None)
                if top and first and first[1]!=top[1] and first[0]>top[0]+.01:
                    higher.append({'fraction':row['fraction_from_south'],'perpendicular_m':d,
                                   'en':[e,n],'road_or_earth':top,'higher_face':first,'clearance_m':round(first[0]-top[0],5)})
                if not top or top[1] not in EXPECTED[name]:
                    missed.append({'fraction':row['fraction_from_south'],'perpendicular_m':d,'en':[e,n],'top':top})
                if previous and top:steps.append(abs(previous[0]-top[0]))
                previous=top
        result['skewed_road_joints'][name]={'tested':tested,'expected_first_hits':tested-len(missed),
            'largest_step_each_0125m_m':round(max(steps),5),'unexpected':missed,'higher_local_surface':higher}
    result['passed']=all(v['all_17_near_points_asphalt'] for v in result['core_boundary_sections'].values()) and all(
        not v['unexpected'] and v['largest_step_each_0125m_m']<.08 for v in result['skewed_road_joints'].values())
    return result
if __name__=='__main__':
    result=report(Path(sys.argv[1]))
    print(json.dumps(result,indent=1))
    sys.exit(0 if result['passed'] else 2)
