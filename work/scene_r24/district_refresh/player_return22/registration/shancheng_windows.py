"""Determine which one-storey mapped house and which two window openings the player saw."""
import json,math
from pathlib import Path
import numpy as np
from fit_camera import solve
from mesh_points import PROJECT
original=np.array([[98,188],[252,142],[260,227],[135,294],
                   [326,125],[356,112],[354,159],[326,181]])*864/600
found=[]
for building in json.loads((PROJECT/'district_500/shancheng_lane.json').read_text())['buildings']:
    way=building['osm'];ring=np.array(building['wall_base_corners']);door=np.array(building['door'][:2])
    bays=building['bays'];mid=bays//2
    i=min(range(4),key=lambda i:np.linalg.norm(ring[i]+(ring[(i+1)%4]-ring[i])*(mid+.5)/bays-door))
    a,b,c,d=[ring[(i+k)%4] for k in range(4)]
    length=np.linalg.norm(b-a);depth=np.linalg.norm(d-a)
    def pt(u,v,h):
        f=u/length;g=v/depth;return [*((1-f)*a+f*b)*(1-g)+((1-f)*d+f*c)*g,building['floor_z']+h]
    bay=length/bays;panes=[k for k in range(bays) if k!=mid]
    for first in panes:
      for step in (1,-1):
        second=first+step
        if second not in panes:continue
        centers=[(k+.5)*bay for k in (first,second)]
        controls=[]
        for u in centers:
            half=min(.88,bay*.28)
            near=u-half*step;far=u+half*step
            controls.extend([pt(near,.01,2.24),pt(far,.01,2.24),pt(far,.01,.92),pt(near,.01,.92)])
        guess=np.array(pt(centers[0]-step*1.75,-2.6,2.35))
        aim=np.mean(controls[:4],axis=0)-guess
        fit=solve('05-mapped-window',controls,original,[*guess,math.atan2(aim[0],aim[1]),-.22])
        e=np.array(fit['eye_enu']);forward=np.array(fit['target_enu'])-e
        if min((np.array(controls)-e)@forward)<=0:continue
        rad=math.dist(e[:2],[-24.29,-60.2]);err=float(np.median(fit['residual_per_control_px']))
        fit.update(osm_way=way,bays=[first,second],front_start=a.tolist(),front_end=b.tolist(),hud_distance_m=rad)
        found.append((err+.72*abs(rad-337),fit))
found.sort(key=lambda x:x[0])
for score,shot in found[:3]:print(shot['osm_way'],shot['bays'],[round(z,2) for z in shot['eye_enu']],round(shot['hud_distance_m'],2),shot['residual_per_control_px'])
Path(__file__).with_name('window-05.json').write_text(json.dumps({'samples':{},'views':[found[0][1]]},indent=2)+'\n')
