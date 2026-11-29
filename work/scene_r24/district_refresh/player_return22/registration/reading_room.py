"""Register the 13 reading-room eye to the two rows of brick posts on the exposed upper floor."""
import json,math,numpy as np
from pathlib import Path
from fit_camera import solve
from mesh_points import PROJECT
r=Path(__file__).resolve().parent
room=next(p for p in json.loads((PROJECT/'district_500/historic_courts.json').read_text())['buildings'] if p['id']=='jinma_classrooms')
a,b,c,d=np.array(room['ring']);height=room['floor'];length=np.linalg.norm(b-a)
def at(k,row,z):
    u=max(.18/length,k/13);v=row
    pt=((1-u)*a+u*b)*(1-v)+((1-u)*d+u*c)*v
    return [*pt,height+z]
# Centers of plinths (lower edge) and top of the first two exposed masonry shafts.
px=np.asarray([[201,244],[202,86],[328,207],[328,123],[381,194],[405,186],[536,237],[539,95],[521,206]])*864/600
fits=[]
for k in [6,8,10,12]:
    for kr in [k-2,k,k+2]:
        if kr>=13:continue
        controls=[at(k,.32,3.48),at(k,.32,6.76),at(k-2,.32,3.48),at(k-2,.32,6.76),at(k-4,.32,3.48),at(k-6,.32,3.48),
                  at(kr,.70,3.48),at(kr,.70,6.76),at(kr-2,.70,3.48)]
        s=solve('13-player-gallery',controls,px,[-120.5,51.0,28.1,-1.20,.08])
        rad=math.dist(s['eye_enu'][:2],[-24.29,-60.2])
        s['hud_distance_m']=rad;s['post_bays']=[k,kr]
        fits.append((np.median(s['residual_per_control_px'])+abs(rad-147)*1.2,s))
fit=min(fits,key=lambda q:q[0])[1]
print(fit['eye_enu'],fit['hud_distance_m'],fit['post_bays'],fit['residual_per_control_px'])
path=r/'library-13.json';group=json.loads(path.read_text())
group['views']=[x for x in group['views'] if x['id']!='13-player-gallery']
group['views'].insert(0,fit);path.write_text(json.dumps(group,indent=2)+'\n')
(r/'gallery-control.json').write_text(json.dumps({'samples':{},'views':[fit]},indent=2)+'\n')
