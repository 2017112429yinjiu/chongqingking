import json,sys,math
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path('work/scene_r24/district_refresh/player_return22/registration').resolve()))
from fit_camera import solve
f=json.load(open(Path(__file__).parent/'../terrain/window-layout.json'))
pixels=[[81,220],[805,273],[155,137],[242,149],[328,157],[402,166],[477,173],[543,179],[607,187],[658,192],[708,198],[760,202]]
choices=[]
for group,v in f.items():
 for w in v['walls']:
  if len(w['glass'])!=10:continue
  for rev in [False,True]:
   a,b=np.array([w['a'],w['b']][::(-1 if rev else 1)])
   g=w['glass'][::(-1 if rev else 1)]
   coords=[[*a,v['origin_base']],[*b,v['origin_base']]]+[[*p[1],(p[2]+p[3])/2] for p in g]
   axis=(b-a)/np.linalg.norm(b-a);forward=np.array([-axis[1],axis[0]]);mid=(a+b)/2
   cam=mid-16.*forward
   h=math.atan2(forward[0],forward[1])
   s=solve('09-undercroft',coords,pixels,[*cam,v['origin_base']-1,h,.3])
   radius=np.linalg.norm(np.array(s['eye_enu'][:2])-[-24.29,-60.2])
   rms=np.sqrt(np.mean(np.square(s['residual_per_control_px'])))
   print(group,rev,w['a'],radius,rms,s['eye_enu'])
   s['matched_shell']=group;s['hud_distance_m']=float(radius)
   choices.append((rms+abs(radius-235),s))
best=min(choices,key=lambda v:v[0])[1]
Path('work/scene_r24/district_refresh/player_return22/registration/house-09.json').write_text(json.dumps({'samples':{},'views':[best]},indent=2)+'\n')
