"""Join measured, depth-tested pixels to the same court mesh the normal player contacted."""
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image

def load(path):
    return json.loads(path.read_bytes())

def check(folder, walk_dir):
    views=load(folder/'views.json')
    walk=load(walk_dir/'walk.json')
    floor=walk['field_contact']['owner']
    wing=walk['gallery_contact']['owner']
    assert floor==walk['field_node'] and wing==walk['teaching_wing_node']
    assert walk['outside_ticks']==0 and len(walk['gate_crossings'])==2
    result={}
    for station in views['stations']:
        name=station['id']
        def image(suffix):
            return np.asarray(Image.open(folder/(name+suffix+'.png')).convert('RGB'),dtype=np.int16)
        delta=image('-ids-on')-image('-ids-off')
        # The court fill and stripes are the first and second diagnostic colours.
        strong=delta.max(axis=2)
        bit=(delta>=np.maximum(48,strong[:,:,None]*.60)).astype(np.uint8)
        ids=bit[:,:,0]+2*bit[:,:,1]+4*bit[:,:,2]
        field=(ids==1)|(ids==2)
        wing_mask=(ids==3)|(ids==5)|(ids==6)
        sample={}
        for point in station['court_sections']:
            x,y=map(round,point['pixel'])
            block=field[max(0,y-2):y+3,max(0,x-2):x+3]
            recorded=sample.setdefault(str(point['depth']),[])
            if point['first_owner']==floor and block.any():
                recorded.append(point['across'])
        result[name]={'section_fractions_seen':sample,'field_and_paint_pixels':int(field.sum()),
                      'wing_pixels':int(wing_mask.sum()),'basket_pixels':int((ids==4).sum()),
                      'windows_pixels':int((ids==6).sum()),'court_node':floor,'building_node':wing}
        if not all(sample.values()) or not wing_mask.any() or not (ids==4).any():
            raise ValueError(f'{name} failed a measured section, teaching wing, or hoop: {result[name]}')
    return result

if __name__=='__main__':
    f,w=map(Path,sys.argv[1:3])
    (f/'same-court.json').write_text(json.dumps(check(f,w),indent=1)+'\n')
