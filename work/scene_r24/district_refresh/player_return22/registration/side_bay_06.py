"""Identify the side-wall washroom opening from its four stone-sill and lintel corners."""
from pathlib import Path
import math,json
import numpy as np
from fit_camera import solve
from mesh_points import PROJECT
plots=json.loads((PROJECT/'district_500/layout.json').read_text())['plots']
fits=[]
for p in plots:
    en=np.array(p['east_north'])
    if abs(math.dist(en,[-24.29,-60.2])-285)>29:continue
    c,s=np.cos(p['bearing']),np.sin(p['bearing']);a=np.array([c,s]);b=np.array([-s,c])
    def pt(u,v,h):return [*(en+u*a+v*b),p['height']+h]
    for side in (-1,1):
        x=side*p['width']/2
        for direction in (-1,1):
            controls=[pt(x,-direction*1.18,2.13),pt(x,direction*1.18,2.13),pt(x,direction*1.18,.87),pt(x,-direction*1.18,.87)]
            pts=[[187,137],[246,159],[247,201],[187,193]]
            eye=np.array(pt(x+side*3.3,-direction*6.,1.64))
            delta=np.mean(controls,axis=0)-eye
            view=solve('06-blue-awning-lane',controls,pts,[*eye,math.atan2(delta[0],delta[1]),-.05])
            eye=np.array(view['eye_enu']);d=np.array(view['target_enu'])-eye
            if ((np.array(controls)-eye)@d).min()<0 or (eye[:2]-en)@a*side<abs(x):continue
            hud=math.dist(eye[:2],[-24.29,-60.2]);view.update(plot=p['plot_id'],side=side,near_s=-direction,hud_distance_m=hud)
            fits.append((np.median(view['residual_per_control_px'])+abs(hud-285),view))
fits.sort(key=lambda a:a[0])
print([(round(score,2),f['plot'],f['side'],f['near_s'],round(f['hud_distance_m'],2),np.round(f['eye_enu'],2).tolist()) for score,f in fits[:6]])
here=Path(__file__).parent
(here/'alley-06.json').write_text(json.dumps({'samples':{},'views':[fits[0][1]]},indent=2)+'\n')
(here/'alley-06-alternates.json').write_text(json.dumps([x[1] for x in fits[:5]],indent=2)+'\n')
