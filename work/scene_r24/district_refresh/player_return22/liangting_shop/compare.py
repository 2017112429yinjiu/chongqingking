"""Compare two real Godot runs, keeping sampled owners and camera equality by station."""
from pathlib import Path
import json,sys
from collections import Counter
from PIL import Image
import numpy as np

def load(file):return json.loads(file.read_bytes())
def owners(view,ids):
    hits=Counter()
    for i in ids:
        rows=view['rays'][i]['visible']
        hits[rows[0]['owner'].split('/')[-1] if rows else '(none)']+=1
    return dict(hits)

def analyse(guide,parent_pictures,new_pictures,parent_rays,new_rays,output):
    a,b=(load(d/'native-settings.json') for d in (parent_pictures,new_pictures))
    old={row['id']:row for row in a['frames']};new={row['id']:row for row in b['frames']}
    ap=load(parent_rays)['views'];bp=load(new_rays)['views']
    light=['sun_energy','sun_rotation_rad','sun_shadows','root_3d_scale']
    assert all(a[k]==b[k] for k in light)
    result={'renderer':b['renderer'],'device':b['device'],'engine':b['engine'],'scene':b['scene'],
            'lighting_matches':{k:b[k] for k in light},'views':{}}
    for view in load(guide)['views']:
        k=view['id'];first,last=old[k],new[k]
        keys=['eye_enu','target_enu','fov_deg','pixels','projection_columns','camera_near_far','cull_mask']
        keys+= [name for name in first if name.startswith('view_')]
        assert all(first[name]==last[name] for name in keys),(k,keys)
        for pose in (first,last):
            assert len(pose['resident_high'])==5 and set(pose['wanted'])==set(pose['resident_high']) and not pose['pending']
        assert set(first['resident_high'])==set(last['resident_high']),k
        before=np.asarray(Image.open(parent_pictures/(k+'.png')).convert('RGB'),dtype=np.int16)
        after=np.asarray(Image.open(new_pictures/(k+'.png')).convert('RGB'),dtype=np.int16)
        diff=np.abs(after-before).max(axis=2)
        banners=[i for i,label in enumerate(view['pixel_labels']) if label.startswith('sign_')]
        rows=list(range(49))
        for i in rows+banners:
            pa,pb=ap[k]['rays'][i],bp[k]['rays'][i]
            assert pa['screen_px']==pb['screen_px'] and pa['pixel01']==pb['pixel01'],(k,i)
        result['views'][k]={'original_pixels':first['pixels'],'same_camera_and_projection':True,'matching_fields':keys,
             'resident_sets':[first['resident_high'],last['resident_high']],'fraction_channel_delta_gt12':float(np.mean(diff>12)),
             'registered_49_before':owners(ap[k],rows),'registered_49_after':owners(bp[k],rows),
             'sign_targets_before':owners(ap[k],banners),'sign_targets_after':owners(bp[k],banners),
             'source_ground_before':ap[k]['down'],'source_ground_after':bp[k]['down']}
    output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':analyse(*(Path(x) for x in sys.argv[1:]))
