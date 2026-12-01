"""Trim only the R22 optical bank triangles beneath the independently surfaced loading street."""
from hashlib import sha256
from pathlib import Path
import json
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'nanqu_wall_foot'),str(HERE.parent/'east_road_seam')]
from alignment import TRACK, centre, SERVICE_WEST, SERVICE_EAST
from mesh_delta import forms, enu, write_mesh, partition, fans
from source_mesh import Glb


def crop(rows):
    west,east=SERVICE_WEST+.5,SERVICE_EAST-.5
    xs=[west]+[x for x,_ in TRACK if west<x<east]+[east]
    bands=[]
    for a,b in zip(xs,xs[1:]):
        n=centre(a); slope=(centre(b)-n)/(b-a)
        bands.append((a,b,n,slope))
    changed=0
    records=[]
    for material,attrs,faces in rows:
        world=enu(attrs['POSITION'])
        indices=[]
        extra={key:[] for key in attrs}
        next_index=len(world)
        for face in faces:
            xyz=world[face]
            X,N=xyz[:,0],xyz[:,1]
            if X.max()<west or X.min()>east or N.max()<-218 or N.min()>-165:
                indices.append(face)
                continue
            keep=[list(np.eye(3))]
            clipped=False
            for a,b,n,slope in bands:
                if X.max()<=a or X.min()>=b:continue
                t=N-(n+(X-a)*slope)
                halfspaces=(X-a,b-X,t+7.24,9.64-t)
                if any(np.max(along)<0 for along in halfspaces):continue
                new=[]
                for piece in keep:
                    inside=piece
                    outside=[]
                    for signed in halfspaces:
                        if len(inside)<3:break
                        if min(p@signed for p in inside)>=-1.e-10:continue
                        inside,other=partition(inside,signed)
                        if len(other)>=3:outside.append(other)
                    if len(inside)>=3 and any(True for _ in fans(inside,xyz)):
                        clipped=True
                        new.extend(outside)
                    else:
                        new.append(piece)
                keep=new
            if not clipped:
                indices.append(face)
                continue
            changed+=1
            for piece in keep:
                for weights in fans(piece,xyz):
                    for key,data in attrs.items():
                        values=weights@data[face]
                        if key=='NORMAL':
                            values/=np.maximum(np.linalg.norm(values,axis=1,keepdims=True),1.e-12)
                        extra[key].extend(values)
                    indices.append([next_index,next_index+1,next_index+2])
                    next_index+=3
        newattrs={key:np.vstack([array,np.asarray(extra[key]).reshape(-1,array.shape[1])]).astype(array.dtype) for key,array in attrs.items()}
        records.append((material,newattrs,np.asarray(indices,dtype='<u4')))
    return records,changed


def main(out):
    assets=HERE.parents[2].parent/'project/chongqing_godot_v05/assets/district_500'
    old=assets/'nanqu-wall-bank.glb'
    rows=forms(Glb(old),'R22_Bank_Outer')
    result,changed=crop(rows)
    if not 10 < changed < 8000:
        raise RuntimeError(('unexpected number of intersecting bank triangles',changed))
    write_mesh(out/'r061-bank.glb','R22_Bank_Outer',result,generator='Chongqing R061 loading street')
    report={'parent_sha256':sha256(old.read_bytes()).hexdigest(),'input_faces':sum(len(v[2]) for v in rows),
            'original_faces_intersecting_service_strip':changed,'untouched_source_triangles':sum(len(v[2]) for v in rows)-changed,
            'result_faces':sum(len(v[2]) for v in result),'trim_east_extent':[SERVICE_WEST+.5,SERVICE_EAST-.5],
            'lateral_bounds_to_station_track':[-7.24,9.64],'collision_bodies':0}
    (out/'bank-cut.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)

if __name__=='__main__':
    main(Path(sys.argv[1]))
