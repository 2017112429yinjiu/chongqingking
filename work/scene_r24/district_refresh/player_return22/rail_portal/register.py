"""Record the bridge-to-tunnel nodes and read the existing box and enclosure section."""
from pathlib import Path
from hashlib import sha256
from xml.etree import ElementTree as ET
import json,sys,numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'registration'))
from mesh_points import Geometry
src=Path(sys.argv[1]).read_bytes();doc=ET.fromstring(src);nodes={q.get('id'):[float(q.get('lon')),float(q.get('lat'))] for q in doc.findall('node')}
tr=json.loads((here.parents[1]/'street_groups/north_edges/field.json').read_text())['transform']
records=[]
for a,b in [('878019566','878019565'),('1134456893','1134456895')]:
 def ids(w):return [n.get('ref') for n in doc.find(f"way[@id='{w}']").findall('nd')]
 common=set(ids(a))&set(ids(b));assert len(common)==1
 joined=common.pop();track=ids(b)
 if track[-1]==joined:track=track[::-1]
 assert track[0]==joined
 coords=np.array([nodes[k] for k in track[:5]])
 en=np.c_[coords-tr['wgs_origin'],np.ones(len(coords))]@tr['matrix']
 records.append({'bridge':a,'tunnel':b,'join_node':joined,'northward_enu_plan':en.round(5).tolist()})
geom=Geometry('district_500/nanqu-rail-grade.glb')
n=-47.60;data={}
for k in ['Grade__COL_Nanjimen_NorthRailSteelBox','Grade__Nanjimen_NorthAcousticHood','COL_NanquGrade_RegisteredNorthAbutment']:
 v=np.unique(np.vstack([p for _,p,_ in geom.surfaces(k)]),axis=0);end=v[v[:,1]>-54.8]
 data[k]={'terminal_bounds_enu':[end.min(0).round(4).tolist(),end.max(0).round(4).tolist()]}
axis=np.mean([q['northward_enu_plan'][0] for q in records],axis=0)
forward=np.mean([np.array(q['northward_enu_plan'][1])-q['northward_enu_plan'][0] for q in records],axis=0);forward/=np.linalg.norm(forward)
v=np.unique(np.vstack([a for _,a,_ in geom.surfaces('Grade__COL_Nanjimen_NorthRailSteelBox')]),axis=0);v=v[v[:,1]>-52]
lowest=v[np.abs(v[:,2]-v[:,2].min())<.002];end=lowest.mean(0)
right=lowest[np.argsort(lowest[:,0])[-1],:2]-lowest[np.argsort(lowest[:,0])[0],:2];right/=np.linalg.norm(right)
normal=np.array([-right[1],right[0]])
out={'attribution':'© OpenStreetMap contributors, ODbL 1.0','source_sha256':sha256(src).hexdigest(),'source':'https://api.openstreetmap.org/api/0.6/map?bbox=106.56130,29.55067,106.56756,29.55576','registered_nodes':records,'model_boxes':data,'original_centreline_terminal_enu':end.tolist(),'section_right':right.tolist(),'former_bridge_direction':normal.tolist(),'mapped_bore_direction':forward.tolist(),'map_pair_midpoint':axis.tolist()}
(here/'join.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n');print(end,normal,forward)
