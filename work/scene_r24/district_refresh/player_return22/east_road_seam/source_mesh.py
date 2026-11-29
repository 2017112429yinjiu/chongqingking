"""Read the authored road and its terminal section from a standard Blender GLB."""
import json
import struct
from pathlib import Path

import numpy as np

class Glb:
    def __init__(self, path):
        data = Path(path).read_bytes()
        magic, version, size = struct.unpack_from("<4sII", data)
        assert magic == b"glTF" and version == 2 and size == len(data)
        length, kind = struct.unpack_from("<I4s", data, 12)
        assert kind == b"JSON"
        self.model = json.loads(data[20:20+length])
        self.binary = memoryview(data)[28+length:]
        self.nodes = {n["name"]: n for n in self.model["nodes"] if "name" in n}

    def array(self, index):
        acc = self.model["accessors"][index]
        view = self.model["bufferViews"][acc["bufferView"]]
        dtype = np.dtype({5121:"u1",5123:"<u2",5125:"<u4",5126:"<f4"}[acc["componentType"]])
        dim = {"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4}[acc["type"]]
        stride = view.get("byteStride", dim*dtype.itemsize)
        return np.ndarray((acc["count"],dim), dtype=dtype, buffer=self.binary,
                          offset=view.get("byteOffset",0)+acc.get("byteOffset",0),
                          strides=(stride,dtype.itemsize))

    def surfaces(self, name):
        node = self.nodes[name]
        assert not {"matrix","rotation","translation","scale"}.intersection(node), name
        for part in self.model["meshes"][node["mesh"]]["primitives"]:
            assert part.get("mode",4) == 4
            attrs = part["attributes"]
            xyz = self.array(attrs["POSITION"]).astype(float)
            enu = np.column_stack((xyz[:,0],-xyz[:,2],xyz[:,1]))
            ids = self.array(part["indices"]).reshape(-1,3)
            uv = self.array(attrs["TEXCOORD_0"]).astype(float) if "TEXCOORD_0" in attrs else None
            yield self.model["materials"][part["material"]]["name"], enu, ids, uv
