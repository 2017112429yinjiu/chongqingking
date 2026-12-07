"""Check the visible colour and UV streams in the exported Godot input mesh."""
import json
import struct
import sys
from pathlib import Path

import numpy as np


def check(path):
    with path.open("rb") as stream:
        stream.seek(12)
        length, _ = struct.unpack("<II", stream.read(8))
        doc = json.loads(stream.read(length))
        stream.read(8)
        buffer = stream.read()

    def values(index):
        attr = doc["accessors"][index]
        view = doc["bufferViews"][attr["bufferView"]]
        count = {"VEC4":4, "VEC3":3, "VEC2":2, "SCALAR":1}[attr["type"]]
        dtype = np.dtype({5121:"u1", 5123:"<u2", 5125:"<u4", 5126:"<f4"}[attr["componentType"]])
        return np.ndarray((attr["count"],count),dtype,buffer,
                          offset=view.get("byteOffset",0)+attr.get("byteOffset",0),
                          strides=(view.get("byteStride",count*dtype.itemsize),dtype.itemsize))

    result = {}
    all_uv = set()
    for mesh in doc["meshes"]:
        for piece in mesh["primitives"]:
            material = doc["materials"][piece["material"]]
            if material["name"] != "terrazzo":
                continue
            pbr = material["pbrMetallicRoughness"]
            assert "baseColorTexture" in pbr and "metallicRoughnessTexture" in pbr and "normalTexture" in material
            attrs = piece["attributes"]
            col = values(attrs["COLOR_0"])
            pos,uv = values(attrs["POSITION"]),values(attrs["TEXCOORD_0"])
            tris = values(piece["indices"]).reshape(-1,3)
            tones = set()
            mapping = {}
            for tri in tris:
                assert np.all(col[tri]==col[tri[0]])
                tones.add(tuple(col[tri[0],:3]))
                centre = np.mean(pos[tri],axis=0)
                key = tuple(np.floor(centre[[0,2]]/.64).astype(int))
                # Triangles in one world cell, including split edges at a slab cut,
                # must keep the same tone and matching linear texture directions.
                xy = pos[tri][:,[0,2]]
                jac = np.linalg.solve(xy[1:]-xy[0],uv[tri[1:]]-uv[tri[0]])
                offset = uv[tri[0]]-(xy[0]-np.array(key)*.64) @ jac
                if key in mapping:
                    old_colour,old_jac,old_offset = mapping[key]
                    assert old_colour==tuple(col[tri[0]]) and np.allclose(jac,old_jac,atol=.0005)
                    assert np.allclose(offset,old_offset,atol=.0005)
                else:
                    mapping[key] = tuple(col[tri[0]]),jac,offset
            transforms = {tuple(np.round(v[1].ravel(),3)) for v in mapping.values()}
            uv_maps = {tuple(np.round(np.r_[jac.ravel(),offset],5)) for _,jac,offset in mapping.values()}
            assert len(uv_maps)==len(mapping) and uv_maps.isdisjoint(all_uv)
            all_uv.update(uv_maps)
            assert len(tones)>300 and len(mapping)>3000 and len(transforms)>len(mapping)*.85
            result[mesh["name"]] = {"tiles":len(mapping),"distinct_rgb":len(tones),
                                     "distinct_uv_maps_including_offset":len(uv_maps),
                                     "distinct_uv_transforms_rounded":len(transforms)}
    assert len(result)==3
    return result


if __name__ == "__main__":
    result=check(Path(sys.argv[1]))
    Path(sys.argv[2]).write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
