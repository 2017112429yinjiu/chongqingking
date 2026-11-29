"""Fit the 2019 display's visible frame, cap silhouette and the independent player-distance readout."""
import json,math
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import ConvexHull
from mesh_points import Geometry
g=Geometry('district_500/north-38-40-41.glb')
def hull(name,token=''):
    pts=np.unique(np.vstack([v for mat,v,_ in g.surfaces(name) if token in mat]),axis=0)
    return pts[ConvexHull(pts).vertices]
red=hull('North41_HistoricDisplayWall','red')
cap=hull('North41_WallCoping')
shell=hull('COL_North41_PublicRetaining')
observed=np.array([399,222,418,260,404,166,481,438,277,259])
# [red bounds min,max, cap x-left,y-top,x-right,x at highest, near wall lowest,Hud]
def measure(params):
    e,n,h,yaw,pitch=params
    forward=np.array([np.sin(yaw)*np.cos(pitch),np.cos(yaw)*np.cos(pitch),np.sin(pitch)])
    right=np.array([np.cos(yaw),-np.sin(yaw),0]);up=np.cross(right,forward)
    def proj(pts):
        offset=pts-params[:3];d=offset@forward
        focal=243/math.tan(math.radians(34))
        return np.column_stack((432+focal*(offset@right)/np.maximum(d,.15),243-focal*(offset@up)/np.maximum(d,.15)))
    p=proj(red);q=proj(cap);wall=proj(shell)
    return np.array([*p.min(0),*p.max(0),q[:,0].min(),q[:,1].min(),q[:,0].max(),q[q[:,1].argmin(),0],wall[:,1].max(),math.hypot(e+24.29,n+60.2)]),forward
center=np.mean(red,axis=0);solutions=[]
for alpha in np.arange(0,2*math.pi,.26):
    eye=center+np.array([np.sin(alpha)*12,np.cos(alpha)*12,.34])
    aim=center-eye;start=[*eye,math.atan2(aim[0],aim[1]),0.]
    fit=least_squares(lambda s:(measure(s)[0]-observed)*[1,1,1,1,1,1,1,.4,.3,2.1],start,max_nfev=160,loss='soft_l1',f_scale=2)
    m,forward=measure(fit.x)
    if ((shell-fit.x[:3])@forward).min()<=0:continue
    solutions.append((np.abs((m-observed)*[1,1,1,1,1,1,1,.4,.3,2.1]).sum(),fit.x,m,forward))
cost,s,m,d=min(solutions,key=lambda x:x[0])
view=dict(id='03-retaining-display',eye_enu=s[:3].tolist(),target_enu=(s[:3]+d).tolist(),fov_deg=68,resolution=[960,540],
          measured_red_and_cap_at_864_486=observed.tolist(),projected=m.round(2).tolist(),hud_distance_m=m[-1],method='silhouettes of the actual red frame and coping, approximate at 864x486')
print(view)
Path(__file__).with_name('retaining-03.json').write_text(json.dumps({'samples':{},'views':[view]},indent=2)+'\n')
