import json,sys,math
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
sys.path.insert(0,str(Path('work/scene_r24/district_refresh/player_return22/registration').resolve()))
from fit_camera import solve
d=json.load(open(Path(__file__).parent/'../terrain/window-layout.json'))
px=[[251,167],[340,166],[392,168],[431,165],[93,169],[156,171],[20,167],[64,168],[238,51],[333,75]]
solutions=[]
for group,house in d.items():
 for w in house['walls']:
  for corner in (w['a'],w['b']):
   for adj in house['walls']:
    if adj is w or min(np.linalg.norm(np.array(pt)-corner) for pt in (adj['a'],adj['b']))>.05:continue
    def windows(w,k):
     axis=np.array(w['dir']);a=np.array(w['a']);corner_d=(np.array(corner)-a)@axis
     panes=sorted(w['glass'], key=lambda p:abs(p[0]-corner_d))
     controls=[]
     for pane in panes[:2]:
      ends=sorted(pane[5:7],key=lambda val:abs(corner_d-val))
      shift=np.array(pane[1])-a-pane[0]*axis
      q=[[*list(a+t*axis+shift),float(pane[3])] for t in ends]
      controls.extend(q if k=='right' else q[::-1])
     return controls
    right=windows(w,'right');left=windows(adj,'left');base=house['origin_base']
    # The same bay on the next storey has a sill rather than a head. Source storey pitch is 3.05 m.
    above=[[x,y,z+1.68] for x,y,z in right[:2]]
    controls=right+left+above
    a,b=np.array(w['a']),np.array(w['b']);u=(b-a)/np.linalg.norm(b-a)
    if np.linalg.norm(a-corner)>1:u=-u
    mid=np.array(corner)+u
    ca,cb=np.array(adj['a']),np.array(adj['b']);vv=(cb-ca)/np.linalg.norm(cb-ca)
    if np.linalg.norm(ca-corner)>1:vv=-vv
    forward=(u+vv);forward/=np.linalg.norm(forward)
    cam=np.array(corner)-forward*5.4
    try:
     fit=solve('15-window-grade',controls,px,[*cam,base+4.7,math.atan2(forward[0],forward[1]),-.13])
     radius=float(np.linalg.norm(np.array(fit['eye_enu'][:2])-[-24.29,-60.2]));err=float(np.median(fit['residual_per_control_px']))
     fit['matched_shell']=group;fit['hud_distance_m']=radius;solutions.append((err+abs(radius-259)*.8,err,radius,fit))
    except ValueError:pass
best=sorted(solutions,key=lambda v:v[0])
for _,err,radius,s in best[:3]:print(s['matched_shell'],round(radius,2),round(err,2),s['eye_enu'],s['residual_per_control_px'])
# The original ground here is 30.845 m. Of three registered storeys, the third reproduces
# the grass line, air conditioner and distant skyline together in the real parent renderer.
view=best[0][3]
for key in ['eye_enu','target_enu']:view[key][2]+=6.10
for point in view['controls_enu']:point[2]+=6.10
view['id']='15-elevation-2'
view['storey_translation_m']=6.10
Path('work/scene_r24/district_refresh/player_return22/registration/house-15.json').write_text(json.dumps({'samples':{},'views':[best[0][3]]},indent=2)+'\n')
