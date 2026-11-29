"""Register the old 200 m clip face on way 809889604 using its two jambs and transverse end."""
from math import atan2,dist
from pathlib import Path
import json
import numpy as np
from fit_camera import solve
h=36.49336;top=55.21336
tests=[]
for near,far,side in [(54.215,78.430,89.519),(78.43,54.215,90.871)]:
    delta=.07 if near<far else .052
    endx=near+delta
    control=[[far,100,h],[far,100,top],[near,100,h],[endx,side,h],
             [endx,side,top]]
    pix=[[239.,369.],[270.,156.],[495.,388.],[596.,382.],[568.,103.]]
    eye=[near-9 if near<far else near+9,112.,39.6]
    look=np.array(control[2])-eye
    view=solve('10-core-end-wall',control,pix,[*eye,atan2(look[0],look[1]),.23])
    result=np.array(view['eye_enu']);f=np.array(view['target_enu'])-result
    if min((np.array(control)-result)@f)<=0:continue
    hud=dist(result[:2],[-24.29,-60.2]);view.update(way=809889604,hud_distance_m=hud,clip_north_m=100.)
    tests.append((np.median(view['residual_per_control_px'])+.9*abs(hud-186),view))
best=min(tests,key=lambda t:t[0])[1]
print(best['eye_enu'],best['hud_distance_m'],best['residual_per_control_px'])
Path(__file__).with_name('core-10.json').write_text(json.dumps({'samples':{},'views':[best]},indent=2)+'\n')
