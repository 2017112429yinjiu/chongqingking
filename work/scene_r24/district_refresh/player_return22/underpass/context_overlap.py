"""Intersect actual legacy-context mesh triangles with the registered carriageway centre lines."""
import json,struct,sys
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[5]
scene=root/'work/scene_r24'
assets=root/'work/project/chongqing_godot_v05/assets'
source=assets/'chongqing_district.glb'
road=scene/'district_refresh/street_groups/run/plot-registration.json'
data=source.read_bytes()
size=struct.unpack_from('<I',data,12)[0]
g=json.loads(data[20:20+size]);blob=20+size+8
kind={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}
def take(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
 n={'SCALAR':1,'VEC3':3}[a['type']];dtype=np.dtype(kind[a['componentType']])
 off=blob+v.get('byteOffset',0)+a.get('byteOffset',0)
 return np.ndarray((a['count'],n),dtype=dtype,buffer=data,offset=off,strides=(v.get('byteStride',dtype.itemsize*n),dtype.itemsize))
def covered(tri,a,b):
 # Vectorized Cyrus-Beck clipping against the three inward triangle half planes.
 edge=np.roll(tri,-1,axis=1)-tri
 signed=np.cross(edge[:,0,:],edge[:,1,:])
 valid=abs(signed)>1.e-5
 norm=np.stack((-edge[:,:,1],edge[:,:,0]),axis=-1)*np.sign(signed)[:,None,None]
 start=((a-tri)*norm).sum(axis=2);diff=((b-a)*norm).sum(axis=2)
 valid&=np.all((abs(diff)>1e-9)|(start>=-.00001),axis=1)
 t=-start/np.where(abs(diff)>1e-9,diff,1.)
 lo=np.maximum(np.where(diff>1e-9,t,-np.inf).max(axis=1),0.)
 hi=np.minimum(np.where(diff< -1e-9,t,np.inf).min(axis=1),1.)
 valid&=hi>lo+1e-8
 intervals=sorted(zip(lo[valid],hi[valid]))
 merged=[]
 for left,right in intervals:
  if not merged or left>merged[-1][1]+.00005:merged.append([left,right])
  else:merged[-1][1]=max(merged[-1][1],right)
 return sum(h-l for l,h in merged)*np.linalg.norm(b-a)
ways=json.loads(road.read_bytes())['ways']
audit={}
for node in g['nodes']:
 name=node.get('name','')
 if name not in ['Context_authored_0_6_concrete','Context_authored_0_7_plaster_ochre']:continue
 assert not set(('matrix','translation','rotation','scale')).intersection(node)
 tris=[];all_y=[]
 for p in g['meshes'][node['mesh']]['primitives']:
  xyz=take(p['attributes']['POSITION'])
  xy=xyz[:,[0,2]].copy();xy[:,1]*=-1
  tris.extend(xy[take(p['indices']).reshape(-1,3)])
  all_y+=list(xyz[:,1])
 footprint=np.asarray(tris).astype(float)
 measure={}
 for id in ['1256859184','1375242613','1324001436','59146737']:
  line=np.array(ways[id]['east_north']);measure[id]=round(sum(covered(footprint,a,b) for a,b in zip(line,line[1:])),3)
 audit[name]={'centerline_inside_actual_projected_triangles_m':measure,'stored_height_range':list(map(float,[min(all_y),max(all_y)])),
              'horizontal_bounds_en':[footprint.min(axis=(0,1)).tolist(),footprint.max(axis=(0,1)).tolist()]}
out=Path(sys.argv[1]);out.write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit))
