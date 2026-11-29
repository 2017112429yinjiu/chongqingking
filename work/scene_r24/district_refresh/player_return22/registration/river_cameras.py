"""Recover the two different player cameras that include the former isolated 02 bridge bay."""
import json,math
from pathlib import Path
import numpy as np
from fit_camera import solve
root=Path(__file__).resolve().parent
c=np.array([[51.544,-176.737,4.757],[106.544,-183.612,4.258],[107.994,-172.013,4.258],[52.994,-165.138,4.757]])
pixels=[[238,151],[293,146],[547,193],[482,216]]
def fit(label,world,points,starts,distance):
    choices=[]
    for start in starts:
        try: s=solve(label,world,points,start)
        except (ValueError,OverflowError):continue
        eye=s['eye_enu'];f=np.asarray(s['target_enu'])-eye
        if min((np.asarray(world)-eye)@f)<=0:continue
        rad=np.linalg.norm(np.asarray(eye[:2])-[-24.29,-60.20]);rms=np.mean(np.square(s['residual_per_control_px']))**.5
        s['reproject_rms_px']=round(float(rms),3);s['hud_distance_m']=round(float(rad),3)
        choices.append((rms+.23*abs(rad-distance),s))
    return choices
possible=[]
for roll in range(4):
 for flip in (1,-1):
    corners=np.roll(c[::flip],roll,axis=0)
    possible+=fit('18-green-span',corners,pixels,[[40,-132,18,2.5,-.30],[50,-130,24,2.7,-.45],[89,-125,25,-2.70,-.6],[80,-201,14,.8,-.4]],101)
s18=min(possible,key=lambda row:row[0])[1]
# Eastern pier alone is close enough to the HUD radius. Fit its visible reach, the two
# ends of the underside and the sloping rail fascia. The lowest edge is the paved margin.
road=Path(__file__).resolve().parents[2]/'street_groups/jiefang_public_24_25_26/field.json'
f=json.loads(road.read_text())['pier_02'];en=np.array(f['en'])
t=np.array([1.,-.125]);t/=np.linalg.norm(t);perp=np.array([-t[1],t[0]])
near=en+t*(47.6-25.2);z=f['fit_game']['beam_underside_y']-.009*22.4
far=[106.543,-183.622,2.958];inner=[107.998,-171.983,2.958]
# Coordinates read on a 680-wide inspection of the original, scaled back to the 864 working grid.
points=np.array([[110,131],[95,209],[351,157],[219,178],[352,134]])*864/680
possible=[]
for ends in ((far,inner),(inner,far)):
    controls=[[*near,z],[*near,-1.2],ends[0],ends[1],[*ends[0][:2],ends[0][2]+.71+.59]]
    possible+=fit('19-under-span',controls,points,[[98,-181,0.,1.4,.28],[103,-168,-.60,2.8,.40],[110,-170,-.55,-2.,.4],[97,-178,-.5,2.4,.44]],172)
s19=min(possible,key=lambda row:row[0])[1]
s18['method']='Four visible upper outside corners of original bay; independent HUD distance.';
s19['method']='East green-pier axis and far deck contours. Approximate eye; lower pier vanishes behind raised pavement.'
(root/'river-18-19.json').write_text(json.dumps({'samples':{},'views':[s18,s19]},indent=2)+'\n')
print([(s['id'],s['reproject_rms_px'],s['hud_distance_m'],s['eye_enu']) for s in (s18,s19)])
