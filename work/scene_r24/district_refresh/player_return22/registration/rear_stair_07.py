"""Check original door header, both wing corners and the rear stepped apron against all plots."""
from pathlib import Path
from math import cos,sin,atan2,dist
import json
import numpy as np
from fit_camera import solve
from mesh_points import PROJECT
rows=[]
for p in json.loads((PROJECT/'district_500/layout.json').read_text())['plots']:
    if not p.get('back_stair_m') or p['back_stair_m']<5:continue
    c,s=cos(p['bearing']),sin(p['bearing'])
    t=np.array([c,s]);v=np.array([-s,c]);center=np.array(p['east_north'])
    w,d,z=p['width'],p['depth'],p['height']
    def pt(u,n,h):return [*(center+t*u+v*n),z+h]
    for sign in (-1,1):
        for side in (1,-1):
            a=sign*w/2;b=-a;f=side*d/2;far=-f
            half=1.92 if p['name'] else 1.08
            pts=[pt(a,f,0),pt(b,f,p['roof']-z),pt(a,far,p['roof']-z),
                 pt(a,f,2.95),pt(b,f,2.95),
                 pt(p['door_u']+sign*half,f,2.45),pt(p['door_u']-sign*half,f,2.45)]
            pix=[[366,179],[524,90],[271,98],[369,115],[525,178],[426,140],[458,150]]
            eye=np.array(pt(a+sign*5.8,f+side*6.6,-1.2))
            q=np.array(pts[0])-eye
            fit=solve('07-rear-stair',pts,pix,[*eye,atan2(q[0],q[1]),.03])
            eye=np.array(fit['eye_enu']);forward=np.array(fit['target_enu'])-eye
            if np.min((np.array(pts)-eye)@forward)<0:continue
            hud=dist(eye[:2],[-24.29,-60.2])
            err=np.mean(np.square(fit['residual_per_control_px']))**.5
            fit.update(plot=p['plot_id'],face='back' if side==1 else 'front',near_corner_sign=sign,original_back_run=p['back_stair_m'],hud_distance_m=hud)
            rows.append((err+1.1*abs(hud-274),err,fit))
rows.sort(key=lambda x:x[0])
for score,err,f in rows[:5]:print(round(score,2),round(err,2),f['plot'],f['face'],f['hud_distance_m'],f['eye_enu'])
Path(__file__).with_name('rear-07.json').write_text(json.dumps({'views':[rows[0][2]],'samples':{}},indent=2)+'\n')
