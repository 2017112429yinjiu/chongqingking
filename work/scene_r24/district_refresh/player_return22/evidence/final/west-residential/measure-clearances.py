from pathlib import Path
import json,itertools
import numpy as np
repo=Path.cwd();p=Path(__file__).resolve().parent
raw=json.loads((repo/'work/scene_r24/district_age/road_queries.json').read_bytes())
line=np.asarray([[x[2],-x[3]]for x in raw['sections'] if x[0]==25 and x[1]==1])
walk=np.asarray(json.loads((repo/'work/project/chongqing_godot_v05/assets/district_500/return22-slope-route.json').read_bytes())['walking_enu'])[:,:2]
unit=np.array([.75,.42]);unit/=np.linalg.norm(unit);left=np.array([-unit[1],unit[0]])
def distance(point,path):
 v=np.diff(path,axis=0);den=(v*v).sum(1);t=np.clip(np.sum((point-path[:-1])*v,axis=1)/np.maximum(den,1e-20),0,1)
 q=path[:-1]+t[:,None]*v
 i=np.argmin(np.linalg.norm(point-q,axis=1));return np.linalg.norm(point-q[i]),q[i]
def test(center):
 c=np.array(center);a=2.41;b=1.20
 vertices=[c+x*unit+y*left for x,y in [(-a,-b),(a,-b),(a,b),(-a,b)]]
 boundary=np.concatenate([np.linspace(x,y,161) for x,y in zip(vertices,vertices[1:]+vertices[:1])])
 def nearest(path):return min((distance(v,path)[0],tuple(v),tuple(distance(v,path)[1])) for v in boundary)
 return dict(center=list(center),corners=[v.tolist()for v in vertices],road_centreline=nearest(line),court_centreline=nearest(walk),road_half_width=1.35,walk_half_width=1.43)
rows=[test(c)for c in [[-66.4,97.8],[-66.4,99.3],[-66.4,100.0],[-66.4,100.4],[-66.4,101.2],[-66.4,101.8]]]
print([(r['center'],round(r['road_centreline'][0],3),round(r['court_centreline'][0],3)) for r in rows])
(p/'west-link-plan-clearances.json').write_text(json.dumps(rows,indent=1)+'\n')
