"""Count actual depth-tested facade and field pixels of the exported game, before and after the turn."""
from argparse import ArgumentParser
import json
from pathlib import Path
import numpy as np
from PIL import Image

COLOURS = {1:'gable',2:'gallery',3:'other_elevation',4:'playing_surface',5:'top',6:'hoops'}

def pixels(image):
    with Image.open(image) as frame:
        return np.array(frame.convert('RGB'),dtype=np.int16)

def measure(folder):
    source=json.loads((folder/'corner.json').read_bytes())
    walk=json.loads((folder/'walk.json').read_bytes())
    assert all(row['pass'] for row in walk['checks'])
    assert len(walk['gate_crossings'])==2 and walk['between_leg_placements']==0
    assert walk['field_contact']['owner']==walk['field_node']
    assert walk['gallery_contact']['owner']==walk['teaching_wing_node']
    result={}
    for station in source['stations']:
        name=station['id']
        delta=pixels(folder/(name+'-ids.png'))-pixels(folder/(name+'-off.png'))
        peak=np.maximum(0,delta.max(axis=2))
        bits=(delta>=np.maximum(54.,peak[:,:,None]*.64)).astype(np.uint8)
        ids=bits[:,:,0]+2*bits[:,:,1]+4*bits[:,:,2]
        counts={label:int(np.count_nonzero(ids==i)) for i,label in COLOURS.items()}
        architectural=counts['gable']+counts['gallery']
        result[name]={'pixels':counts,'gable_fraction_of_gable_and_gallery':round(counts['gable']/max(1,architectural),5),
                      'heading_deg':station['heading_deg'],'view_origin_enu':station['view_origin_enu'],
                      'angle_from_gallery_normal_deg':station['angle_from_gallery_outward_normal_deg']}
    fixed=result['fixed-street'];inner=result['inside-facing'];stand=result['street-player']
    turn_angle=abs((fixed['heading_deg']-inner['heading_deg']+180.)%360.-180.)
    foot_eye=next(s['eye_above_feet_m'] for s in source['stations'] if s['id']=='street-player')
    tests={
        'frozen_street_matrix':np.allclose(fixed['view_origin_enu'],(70.,166.6,41.),atol=.0001) and abs(fixed['heading_deg']+4.9784307)<.01,
        'street_view_from_actual_player_height':1.60<=foot_eye<=1.70,
        'three_live_cameras':len(source['stations'])==3 and all(s['is_current'] for s in source['stations']),
        'court_and_hoop_visible_at_both_street_eyes':all(s['pixels']['playing_surface']>1200 and s['pixels']['hoops']>120 for s in (fixed,stand)),
        'readable_end_and_receding_front_at_both_street_eyes':all(s['pixels']['gable']>500 and s['pixels']['gallery']>120 and s['gable_fraction_of_gable_and_gallery']>.35 for s in (fixed,stand)),
        'court_faces_gallery':inner['pixels']['gallery']>5000 and inner['gable_fraction_of_gable_and_gallery']<.12 and inner['angle_from_gallery_normal_deg']<23,
        'distinct_absolute_views':turn_angle>55,
        'passed_gate_and_grounded_return':walk['return_error_m']<.46 and walk['outside_ticks']==0 and all(stage['max_unfloored_ticks']==0 for stage in walk['main_stages']),
        'continuous_turn':len(source['turn'])>=7 and len({q['body_id'] for q in source['turn']})==1 and all(a['physics_tick']<b['physics_tick'] for a,b in zip(source['turn'],source['turn'][1:]))
    }
    return {'new_wing':source['new_wing'],'backend':source['backend'],'device':source['device'],'pixels_at_800x500':result,
            'street_to_court_heading_change_deg':turn_angle,'eye_above_feet_m':foot_eye,'walk_m':walk['main_distance_m'],
            'closure_m':walk['return_error_m'],'turn_frames':len(source['turn']),'checks':{k:bool(v) for k,v in tests.items()}}

if __name__=='__main__':
    parser=ArgumentParser(description=__doc__);parser.add_argument('path',type=Path)
    args=parser.parse_args();report=measure(args.path)
    (args.path/'surface-areas.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,ensure_ascii=False))
    if report['new_wing'] and not all(report['checks'].values()):raise SystemExit(2)
