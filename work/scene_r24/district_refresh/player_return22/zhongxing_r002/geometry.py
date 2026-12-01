from pathlib import Path
import json,math
import numpy as np

HERE=Path(__file__).resolve().parent
def read(path):return json.loads(Path(path).read_bytes())

controls=read(HERE/'registration.json')['registered_arcade_caps']
SOUTH=np.array(controls['south_cap'])
NORTH=np.array(controls['north_cap'])
AXIS=(NORTH-SOUTH)/np.linalg.norm(NORTH-SOUTH)
WEST=np.array([-AXIS[1],AXIS[0]])
LENGTH=float(np.linalg.norm(NORTH-SOUTH))
OLD=np.array([223.45,180.45])

def place(e,n):
    return NORTH - WEST*(e-OLD[0])+AXIS*(n-OLD[1])

def chart(e,n):
    v=np.array([e,n])-SOUTH
    return np.array([v@AXIS,v@WEST])

def en(s,o):
    return SOUTH+AXIS*s+WEST*o

class Ground:
    def __init__(self,triangles):
        self.tris=np.asarray(triangles)
        self.a=self.tris[:,0,:2]
        b=self.tris[:,1,:2]-self.a
        c=self.tris[:,2,:2]-self.a
        self.b=b;self.c=c
        self.det=b[:,0]*c[:,1]-b[:,1]*c[:,0]
        self.valid=np.abs(self.det)>1.e-8
        self.safe=np.where(self.valid,self.det,1.)
    def height(self,e,n):
        v=np.array([e,n])-self.a
        u=(v[:,0]*self.c[:,1]-v[:,1]*self.c[:,0])/self.safe
        t=(self.b[:,0]*v[:,1]-self.b[:,1]*v[:,0])/self.safe
        idx=np.flatnonzero(self.valid & (u>=-1.e-6) & (t>=-1.e-6) & (u+t<=1.000001))
        if not len(idx):raise ValueError(f'No same-layer ground at {e}, {n}')
        z=self.tris[idx,:,2]
        return float(np.max(z[:,0]+u[idx]*(z[:,1]-z[:,0])+t[idx]*(z[:,2]-z[:,0])))
