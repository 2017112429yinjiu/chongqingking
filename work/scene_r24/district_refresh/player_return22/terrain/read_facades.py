import json,numpy as np,struct,sys
from pathlib import Path
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
f=open('work/project/chongqing_godot_v05/assets/chongqing_district.glb','rb')
f.seek(12);sz,typ=struct.unpack('<II',f.read(8));g=json.loads(f.read(sz));f.read(8);off=f.tell()
dt={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}
def val(i):
 a=g['accessors'][i];b=g['bufferViews'][a['bufferView']];f.seek(off+b.get('byteOffset',0)+a.get('byteOffset',0));d=np.dtype(dt[a['componentType']]);n={'VEC3':3,'SCALAR':1}[a['type']]
 return np.frombuffer(f.read(a['count']*n*d.itemsize),d).reshape((-1,n))
def arrays(name):
 n=next(n for n in g['nodes'] if n.get('name','')==name);p=g['meshes'][n['mesh']]['primitives'][0]
 xyz=val(p['attributes']['POSITION']);enu=np.column_stack((xyz[:,0],-xyz[:,2],xyz[:,1])).astype(float)
 return enu,val(p['indices']).reshape(-1,3)
def solve(id):
 num=id.rsplit('_',2)[0]; src='Context_authored_'+id
 pos,tri=arrays(src)
 ground=pos[:,2].min()
 walls={}
 for ids in tri:
  q=pos[ids];lower=q[q[:,2]<ground+.03]
  if len(lower)==2 and q[:,2].max()>ground+3:
   a,b=lower[:,:2]; l=np.linalg.norm(b-a)
   if l<2:continue
   walls[str(tuple(a))]={'a':a,'b':b,'dir':(b-a)/l,'length':l,'glass':[]}
 for name in ['glass','glass_warm','glass_blue']:
  label='Context_v04_detail_49'+('300' if '_0_' in id else '307')+'_'+name
  p,t=arrays(label); unique,inv=np.unique(p.round(3),axis=0,return_inverse=True);idx=inv[t]
  edges=coo_matrix((np.ones(len(idx)*3),(idx.flatten(),np.roll(idx,1,axis=1).flatten())),shape=(len(unique),len(unique)))
  n,clusters=connected_components(edges,directed=False)
  for k in range(n):
   q=unique[clusters==k];lo,hi=q[:,2].min(),q[:,2].max()
   if lo>ground+4.0 or hi-lo<.35:continue
   cen=q[:,:2].mean(axis=0)
   for wall in walls.values():
    delta=cen-wall['a'];u=delta@wall['dir'];perp=abs(np.cross(wall['dir'],delta))
    if -.1<u<wall['length']+.1 and perp<.7:
     svals=(q[:,:2]-wall['a'])@wall['dir'];wall['glass'].append([round(u,3),[float(x) for x in cen],lo,hi,name,float(svals.min()),float(svals.max())])
 out=[]
 for row in walls.values():
  row['glass'].sort()
  for k in ('a','b','dir'):row[k]=row[k].tolist()
  out.append(row)
 print(id,[(round(w['length'],1),len(w['glass'])) for w in out])
 return {'origin_base':float(ground),'walls':out}
p=Path(__file__).with_name('window-layout.json');p.write_text(json.dumps({i:solve(i) for i in ['3_0_tile_cream','3_7_tile_cream']},indent=1))
