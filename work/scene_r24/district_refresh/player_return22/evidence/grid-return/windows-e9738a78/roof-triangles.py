"""Intersect the four reported sky rays directly with the installed, untransformed GLB facade node."""
from pathlib import Path
import hashlib,json,math,struct,sys
import numpy as np
def load_mesh(file):
    data=file.read_bytes();magic,v,length=struct.unpack_from('<4sII',data)
    assert (magic,v,length)==(b'glTF',2,len(data))
    n,typ=struct.unpack_from('<I4s',data,12);assert typ==b'JSON'
    model=json.loads(data[20:20+n]);n2,typ2=struct.unpack_from('<I4s',data,20+n);assert typ2==b'BIN\0'
    blob=memoryview(data)[28+n:28+n+n2];name='Outer500_Facades_and_storefronts'
    index,node=next((i,node) for i,node in enumerate(model['nodes']) if node.get('name')==name)
    assert not ({'matrix','rotation','translation','scale'}&node.keys()) and not any(index in x.get('children',[]) for x in model['nodes'])
    def array(id):
        a=model['accessors'][id];v=model['bufferViews'][a['bufferView']]
        t=np.dtype({5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
        cols={'SCALAR':1,'VEC3':3}[a['type']]
        return np.ndarray((a['count'],cols),dtype=t,buffer=blob,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',t.itemsize*cols),t.itemsize))
    triangles=[]
    for primitive in model['meshes'][node['mesh']]['primitives']:
        assert primitive.get('mode',4)==4
        positions=array(primitive['attributes']['POSITION']);indices=array(primitive['indices']).reshape(-1,3)
        triangles.append(positions[indices])
    return hashlib.sha256(data).hexdigest(),np.concatenate(triangles).astype(float)
def gl(p):return np.array([p[0],p[2],-p[1]])
def norm(x):return x/np.linalg.norm(x)
def hits(tri,origin,ray):
    a=tri[:,0];e=tri[:,1]-a;f=tri[:,2]-a;h=np.cross(ray,f)
    det=np.einsum('ij,ij->i',h,e);valid=np.abs(det)>1e-10
    inv=np.divide(1,det,out=np.zeros_like(det),where=valid)
    s=origin-a;u=inv*np.einsum('ij,ij->i',s,h)
    k=np.cross(s,e);v=inv*(k@ray);t=inv*np.einsum('ij,ij->i',k,f)
    mask=valid & (u>=0) & (v>=0) & (u+v<=1) & (t>0) & (t<=350)
    return sorted(set(round(float(x),7) for x in t[mask]))
old,new,owner_json,out=map(Path,sys.argv[1:]);report=json.loads(owner_json.read_bytes())['07a'];eye=gl(report['view']['eye']);forward=norm(gl(report['view']['look'])-eye)
right=norm(np.cross(forward,[0,1,0]));up=np.cross(right,forward)
results={}
for label,src in [('parent',old),('candidate',new)]:
    oid,tri=load_mesh(src);points=[]
    for row in report['rays'][:4]:
        u,v=row['uv'];t=math.tan(math.radians(34));d=norm(forward+(2*u-1)*16/9*t*right+(1-2*v)*t*up)
        distances=hits(tri,eye,d)
        first=eye+distances[0]*d if distances else None
        points.append({'uv':row['uv'],'intersections_m':distances,'nearest_enu':None if first is None else [first[0],-first[2],first[1]],'windows_d':row['hits'][0]['d'] if row['hits'] else None})
    results[label]={'object':src.name,'sha256':oid,'triangles':len(tri),'rays':points}
a,b=results['parent']['rays'],results['candidate']['rays']
assert all(r['intersections_m'] and abs(r['intersections_m'][0]-r['windows_d'])<.02 for r in a[:3]) and not a[3]['intersections_m']
assert all(not r['intersections_m'] for r in b)
out.write_text(json.dumps(results,indent=1)+'\n')
print([r['intersections_m'][:1] for r in a],[r['intersections_m'][:1] for r in b])

