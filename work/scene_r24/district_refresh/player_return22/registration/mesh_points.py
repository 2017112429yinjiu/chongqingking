"""Read primitive geometry in the ENU coordinates of the project exports."""
import json,struct
from pathlib import Path
import numpy as np
PROJECT=Path(__file__).resolve().parents[5]/'work/project/chongqing_godot_v05/assets'
class Geometry:
    def __init__(self,asset):
        self.raw=(PROJECT/asset).read_bytes()
        s=struct.unpack_from('<I',self.raw,12)[0]
        self.gl=json.loads(self.raw[20:20+s]);self.offset=28+s
        self.nodes={n['name']:n for n in self.gl['nodes'] if 'mesh' in n}
    def array(self,i):
        a=self.gl['accessors'][i];v=self.gl['bufferViews'][a['bufferView']]
        n={'VEC3':3,'SCALAR':1,'VEC2':2,'VEC4':4}[a['type']]
        t=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']])
        return np.ndarray((a['count'],n),dtype=t,buffer=self.raw,offset=self.offset+a.get('byteOffset',0)+v.get('byteOffset',0),
            strides=(v.get('byteStride',n*t.itemsize),t.itemsize))
    def surfaces(self,name):
        node=self.nodes[name]
        assert not {'matrix','translation','rotation','scale'}.intersection(node),name
        for p in self.gl['meshes'][node['mesh']]['primitives']:
            pos=self.array(p['attributes']['POSITION'])
            enu=np.stack([pos[:,0],-pos[:,2],pos[:,1]],axis=1).astype('float64')
            yield self.gl['materials'][p['material']]['name'],enu,self.array(p['indices']).reshape(-1,3)
