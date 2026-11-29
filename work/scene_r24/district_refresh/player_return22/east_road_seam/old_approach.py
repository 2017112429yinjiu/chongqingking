"""Lower only the original earth intruding into the already-built Zhongxing carriageway."""
import numpy as np
from shapely.geometry import Polygon
from source_mesh import Glb

def clearance_planes(asset):
    pavement=Glb(asset)
    _,points,_,_=next(pavement.surfaces('COL_NanquGrade_EastApproachingBranch'))
    vertices=np.unique(points.round(5),axis=0)
    rings=[]
    for height in sorted(set(vertices[:,2])):
        ring=vertices[vertices[:,2]==height]
        if len(ring)!=2: continue
        centre=ring[:,0].mean()
        if 132.<centre<148.: rings.append(ring[np.argsort(ring[:,1])])
    assert len(rings)>=12 and abs(rings[0][:,0].mean()-133.108)<.01
    planes=[]
    def station(ring):
        left,right=ring
        tangent=(right[:2]-left[:2])/np.linalg.norm(right[:2]-left[:2])
        shoulder=np.r_[right[:2]+tangent*1.35,right[2]+.98]
        return [left-[0,0,.055],right-[0,0,.055],shoulder]
    for prev,nxt in zip(rings,rings[1:]):
        a,b=station(prev),station(nxt)
        for side in range(2):
            corners=[a[side],b[side],b[side+1],a[side+1]]
            for ids in ((0,1,2),(0,2,3)):
                tri=np.asarray([corners[i] for i in ids])
                poly=Polygon(tri[:,:2])
                plane=np.linalg.solve(np.column_stack((tri[:,:2],np.ones(3))),tri[:,2])
                planes.append((poly,plane))
    return planes
