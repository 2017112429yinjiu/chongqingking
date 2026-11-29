"""Register the showroom glass doors and bridge passage against the original game screenshots."""
import math,json
from pathlib import Path
import numpy as np
from fit_camera import solve
from mesh_points import PROJECT,Geometry
ROOT=Path(__file__).resolve().parent
g=Geometry('district_500/zhongxing-arcade10.glb')
file=PROJECT/'district_500/zhongxing-arcade10.json';a,b=np.array(json.loads(file.read_text())['pillar_caps_en'])
axis=(b-a)/np.linalg.norm(b-a);west=np.array([-axis[1],axis[0]])
verts=next(pos for name,pos,_ in g.surfaces('Zhongxing10_ContinuousUpperWindowAndTransoms') if 'light door frames' in name)
sd=(verts[:,:2]-a)@np.column_stack((axis,west))
headers=[]
for i,gap in enumerate([.82,5.17,10.15,15.05]):
    s=gap+(1.18 if i%2 else .84);end=s+(1.63 if i%2 else 1.49)
    d=-3.47+.26
    q=[]
    for u in [s-.064,end+.064]:
        near=verts[np.linalg.norm(sd-[u,d],axis=1)<.004];q.append(near[near[:,2].argmax()])
    headers.append(q)
# Left to right in the player's image is north to south. The app resized all source frames to 864 x 486.
px=np.array([[212,146],[262,152],[336,163],[390,170],[466,177],[521,179]])*864/680
probes=[]
for choices in [[3,2,1],[2,1,0]]:
    world=[v for idx in choices for v in headers[idx][::-1]]
    for start in [[236.,161.,50.,1.4,.1],[236.,166.,49.7,1.5,.1],[238.,166.,49.4,1.8,.12]]:
        s=solve('21-arcade-doors',world,px,start);rad=math.dist(s['eye_enu'][:2],[-24.29,-60.2]);rms=np.mean(np.square(s['residual_per_control_px']))**.5
        s.update(hud_distance_m=rad,visible_bays=choices,headers= [[v.tolist() for v in pair] for pair in headers])
        probes.append((rms+.40*abs(rad-341),s))
s21=min(probes,key=lambda q:q[0])[1]
# Four observed outside corners of the glazed link and the wings, checked from each side.
guoco=json.loads((PROJECT/'district_500/guoco-frontages.json').read_text())
soffit=guoco['podium']['soffit_game_m']
# Use the link rather than the chimneys in the background.
(ROOT/'arcade-21.json').write_text(json.dumps({'samples':{},'views':[s21]},indent=2)+'\n')
print(s21['eye_enu'],s21['hud_distance_m'],s21['visible_bays'],s21['residual_per_control_px'])

pixels=np.array([[257,146],[403,148],[256,189],[405,192],[260,124],[405,127]])*864/680
sides=[]
for side,x,y,wing_y,heading in [('northern',197.2,-68.,-67.,math.pi),('southern',187.8,-77.8,-83.,0.)]:
    other=385.-x
    left,right=(197.,188.) if side=='northern' else (188.,197.)
    H=lambda e:soffit+3.36+(.60 if e==188. else .22)
    controls=[[x,y,soffit+2.91],[other,y,soffit+2.91],[x,y,soffit],[other,y,soffit],
              [left,wing_y,H(left)],[right,wing_y,H(right)]]
    f=solve('20-guoco-passage',controls,pixels,[192.,-50. if side=='northern' else -96.,20.,heading,.08])
    f['hud_distance_m']=math.dist(f['eye_enu'][:2],[-24.29,-60.20]);f['observed_side']=side
    cost=np.median(f['residual_per_control_px'])+abs(f['hud_distance_m']-218)*1.5
    sides.append((cost,f))
fit=min(sides,key=lambda row:row[0])[1]
(ROOT/'podium-20.json').write_text(json.dumps({'samples':{},'views':[fit]},indent=2)+'\n')
print(fit['eye_enu'],fit['hud_distance_m'],fit['observed_side'],fit['residual_per_control_px'])
