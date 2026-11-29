from math import cos,sin,radians,tan
import numpy as np
from scipy.optimize import least_squares
def solve(label,world,pixels,start):
    world=np.array(world);pixels=np.array(pixels)
    def projected(s):
        e,n,h,yaw,pitch=s
        f=np.array([sin(yaw)*cos(pitch),cos(yaw)*cos(pitch),sin(pitch)])
        r=np.array([cos(yaw),-sin(yaw),0]);u=np.cross(r,f)
        q=world-s[:3];depth=q@f
        return np.column_stack((432+(q@r)/depth*243/tan(radians(34)),243-(q@u)/depth*243/tan(radians(34))))
    s=least_squares(lambda v:(projected(v)-pixels).ravel(),start,loss='soft_l1',f_scale=2).x
    residual=projected(s)-pixels
    d=[sin(s[3])*cos(s[4]),cos(s[3])*cos(s[4]),sin(s[4])]
    return {'id':label,'eye_enu':s[:3].tolist(),'target_enu':(s[:3]+d).tolist(),'fov_deg':68,'resolution':[960,540],
            'controls_enu':world.tolist(),'observation_px_at_864_486':pixels.tolist(),
            'residual_per_control_px':np.linalg.norm(residual,axis=1).round(2).tolist()}
