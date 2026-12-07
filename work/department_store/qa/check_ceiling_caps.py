"""Read the world elevation of the faces responsible for the luggage-aisle lines."""
import json
import struct
import sys
from pathlib import Path
import numpy as np

def inspect(path):
    with path.open("rb") as f:
        f.seek(12)
        size,_=struct.unpack("<II",f.read(8))
        g=json.loads(f.read(size))
        f.read(8)
        raw=f.read()
    def values(index):
        a=g["accessors"][index]
        view=g["bufferViews"][a["bufferView"]]
        n={"VEC3":3,"SCALAR":1}[a["type"]]
        dt=np.dtype({5123:"<u2",5125:"<u4",5126:"<f4"}[a["componentType"]])
        return np.ndarray((a["count"],n),dt,raw,view.get("byteOffset",0)+a.get("byteOffset",0),
                          (view.get("byteStride",n*dt.itemsize),dt.itemsize))
    result={}
    for node in g["nodes"]:
        if node["name"] not in ("Column grid and gallery beams","Tea room and wash room partitions"): continue
        levels=[]
        for prim in g["meshes"][node["mesh"]]["primitives"]:
            if g["materials"][prim["material"]]["name"]!="plaster": continue
            pts=values(prim["attributes"]["POSITION"])+node.get("translation",[0,0,0])
            tris=pts[values(prim["indices"]).reshape(-1,3)]
            up=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0])[:,1]>.00001
            flat=np.ptp(tris[:,:,1],axis=1)<.00005
            levels.extend(tris[up & flat & (tris[:,0,1]>8) & (tris[:,0,1]<8.41),0,1].tolist())
        assert levels
        result[node["name"]]={"highest_cap_m":round(max(levels),4),
            "cap_triangles_on_walking_surface":sum(abs(v-8.4)<.00005 for v in levels)}
    assert len(result)==2
    return result

if __name__=="__main__":
    old,new,out=map(Path,sys.argv[1:])
    result={"before":inspect(old),"after":inspect(new)}
    assert all(v["cap_triangles_on_walking_surface"]>0 for v in result["before"].values())
    assert all(v["highest_cap_m"]<=8.16 for v in result["after"].values())
    out.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
