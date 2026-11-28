import json,sys
import numpy as np
from pathlib import Path
from scipy.optimize import least_squares
from math import sin,cos,tan,radians
here=Path(__file__).resolve().parent
root=here.parents[4]
g=root/'work/project/chongqing_godot_v05/assets/district_500'
p=next(p for p in json.load(open(g/'layout.json'))['plots'] if p['plot_id']==45)
edge=-p['width']/2+.27
front=-p['depth']/2
origin=np.array([*p['east_north'],p['height']]);b=p['bearing'];rot=np.array([[cos(b),-sin(b),0],[sin(b),cos(b),0],[0,0,1]])
# Reduced images use the original 16:9 game viewport, excluding window borders.
observed=np.array([[39,137],[280,153],[282,249],[61,273],[330,270],[332,319],[420,259],[421,300],[533,323]])
sol=[]
for win in p['street_windows']:
 l,r,lo,hi=win['left'],win['right'],win['sill'],win['head']
 q=np.array([(r,front+.116,hi),(l,front+.116,hi),(l,front+.116,lo),(r,front+.116,lo),
             (edge+2.94,front+1.04,.74),(edge+2.94,front+1.04,.14),(edge+1.48,front+1.04,.74),(edge+1.48,front+1.04,.14),
             (edge+1.05,front+2.61,.04)])
 def project(s):
  u,v,z,a,t=s; f=np.array([sin(a)*cos(t),-cos(a)*cos(t),sin(t)]);right=np.array([-cos(a),-sin(a),0]);up=np.cross(right,f)
  vs=q-s[:3];d=vs@f;return np.column_stack((432+vs@right/(d+1e-9)*243/tan(radians(34)),243-vs@up/(d+1e-9)*243/tan(radians(34))))
 def fun(s):return (project(s)-observed).ravel()
 fit=least_squares(fun,[-2.,-.8,1.70,-.6,-.15],bounds=([-6,-3,.7,-1.48,-.8],[3,4,2.7,1.48,.6]),loss='soft_l1',f_scale=3)
 rms=np.mean(fun(fit.x)**2)**.5
 sol.append((rms,fit.x,win)); print(round(rms,2),fit.x,project(fit.x).round().astype(int).tolist())
rms,s,win=min(sol,key=lambda i:i[0]);u,v,z,a,t=s;eye=origin+rot@s[:3];direction=rot@np.array([sin(a)*cos(t),-cos(a)*cos(t),sin(t)])
view={'id':'08-washroom','eye_enu':eye.tolist(),'target_enu':(eye+direction).tolist(),'resolution':[960,540],'fov_deg':68}
(here/'washroom-08.json').write_text(json.dumps({'samples':{},'views':[view],'local_camera':s.tolist(),'matched_window':win,'reprojection_rms_px_864x486':rms,'points_px':observed.tolist()},indent=2)+'\n')
