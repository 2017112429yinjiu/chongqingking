"""Street coordinates follow the camera trajectory. East offsets are in metres."""
import json
from pathlib import Path
import numpy as np

# North, camera-track east, west kerb offset, east kerb offset (horizontal EN).
# Edge widths are model estimates from the paired lateral views, not cadastral lines.
CONTROLS = np.array([
    [135.8304,-55.9459,5.30,4.10], [137.4,-57.53,4.75,3.70], [140., -59.1, 4.1, 3.35],
    [146.945,-62.394,3.8,2.65], [154.554,-63.081,3.72,2.45],
    [160.,-63.50,3.65,2.12], [165.50,-63.66,3.72,2.05], [171.,-63.65,4.08,2.33],
    [176.94,-62.91,4.54,2.66], [181.,-62.38,4.9,3.22], [185.13,-60.71,5.55,4.05],
    [188.6,-57.93,5.4,4.2], [192.063,-53.620,5.35,4.15], [195.,-49.3,5.1,4.]])
def coords(north):
    return tuple(float(np.interp(north, CONTROLS[:,0], CONTROLS[:,i])) for i in (1,2,3))
def xy(north,offset):
    return coords(north)[0]+offset,north
class Ground:
    def __init__(self,path):
        raw=json.loads(Path(path).read_bytes())
        self.tris=np.array([t for k,rows in raw.items() if k.startswith('COL_Outer500_Surface_') for t in rows])
        self.a=self.tris[:,0,:2]
        self.b=self.tris[:,1,:2]-self.a
        self.c=self.tris[:,2,:2]-self.a
        self.det=self.b[:,0]*self.c[:,1]-self.b[:,1]*self.c[:,0]
        self.safe=np.where(abs(self.det)>1e-8,self.det,1.)
    def h(self,e,n):
        d=np.array([e,n])-self.a
        u=(d[:,0]*self.c[:,1]-d[:,1]*self.c[:,0])/self.safe
        v=(self.b[:,0]*d[:,1]-self.b[:,1]*d[:,0])/self.safe
        ids=np.flatnonzero((abs(self.det)>1e-8)&(u>=-1e-6)&(v>=-1e-6)&(u+v<=1.000001))
        if not len(ids): raise ValueError(f'Missing measured ground at {e}, {n}')
        z=self.tris[ids,:,2]
        return float(np.max(z[:,0]+u[ids]*(z[:,1]-z[:,0])+v[ids]*(z[:,2]-z[:,0])))
def clip(poly, line):
    if not poly: return []
    out=[];a=poly[-1]; da=line(a)
    for b in poly:
        db=line(b)
        if (da>=0)!=(db>=0):out.append(a+(b-a)*(da/(da-db)))
        if db>=0:out.append(b)
        a,da=b,db
    return out
def surface(mesh,ground,left,right,lift,finish):
    """Clip each surveyed terrain triangle against the curved strip's piecewise linear limits."""
    for lo,hi in zip(CONTROLS[:-1,0],CONTROLS[1:,0]):
        e0,e1=left(lo),left(hi)
        f0,f1=right(lo),right(hi)
        for tri in ground.tris:
            if max(tri[:,1])<lo or min(tri[:,1])>hi or max(tri[:,0])<min(e0,e1) or min(tri[:,0])>max(f0,f1):continue
            p=list(tri)
            for limit in (lambda p:p[1]-lo,lambda p:hi-p[1],lambda p:p[0]-e0-(e1-e0)*(p[1]-lo)/(hi-lo),
                          lambda p:f0+(f1-f0)*(p[1]-lo)/(hi-lo)-p[0]):
                p=clip(p,limit)
            if len(p)<3:continue
            signed=sum((b[0]-p[0][0])*(c[1]-p[0][1])-(b[1]-p[0][1])*(c[0]-p[0][0]) for b,c in zip(p[1:],p[2:]))
            if abs(signed)<1e-7:continue
            if signed<0:p.reverse()
            mesh.face([(x,y,z+lift) for x,y,z in p],finish)

def register_player_eyes(plan,stations):
    """Use the registered heading at the playable controller's eye height on its new asphalt."""
    for suffix,view in zip(('north','bend','south'),stations['views']):
        e,n,z=view['foot_enu']
        target_e,target_n,_=view['target_enu']
        plan['player_points']['matijie-r066-'+suffix]=[[e,n,z+.035],[target_e,target_n,z+.027+1.65]]
