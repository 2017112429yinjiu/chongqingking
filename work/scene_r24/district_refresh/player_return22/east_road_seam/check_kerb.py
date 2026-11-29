"""Measure the ten retained iron posts and three flower boxes against the exported street."""
import argparse
import json
from pathlib import Path
import warnings

import numpy as np
from shapely import STRtree
from shapely.geometry import MultiPoint, Point, Polygon
from shapely.ops import unary_union

from formation import Terrain
from source_mesh import Glb

ASSETS=Path(__file__).resolve().parents[4]/'project/chongqing_godot_v05/assets/district_500'


def connected_parts(vertices, indices):
    points, index=np.unique(vertices.round(5),axis=0,return_inverse=True)
    parents=np.arange(len(points))
    def root(i):
        while parents[i]!=i:
            parents[i]=parents[parents[i]]
            i=parents[i]
        return i
    for a,b,c in index[indices]:
        parents[root(a)]=root(b)
        parents[root(b)]=root(c)
    parts={}
    for i, pos in enumerate(points):
        parts.setdefault(root(i),[]).append(pos)
    return [np.asarray(p) for p in parts.values()]


def measure(game_asset, parent):
    warnings.filterwarnings('ignore',message='Arrays of 2-dimensional vectors')
    terrain=Terrain(json.loads((parent/'geometry.json').read_bytes()))
    signed=Glb(ASSETS/'jiefang-public-02-24-25-26.glb')
    candidate=Glb(game_asset)
    surfaces=[]
    info=[]
    asphalt=[]
    sources=[(candidate,n) for n in ('COL_EastSeam_Jiefang','COL_EastSeam_Walkway','COL_EastSeam_BatteredShoulder')]
    sources.append((signed,'COL_Jiefang24_PublicFlags'))
    for model,name in sources:
        for _,xyz,ids,_ in model.surfaces(name):
            for tri in xyz[ids]:
                if min(tri[:,0])>146 or max(tri[:,0])<124:
                    continue
                face=Polygon(tri[:,:2])
                if face.area<1e-7:
                    continue
                if name=='COL_EastSeam_Jiefang':
                    asphalt.append(face)
                surfaces.append(face)
                plane=np.linalg.solve(np.c_[tri[:,:2],np.ones(3)],tri[:,2])
                info.append((name,plane))
    lane=unary_union(asphalt)
    index=STRtree(surfaces)
    records=[]
    for material,xyz,ids,_ in signed.surfaces('Jiefang24_RoadEdgeFinish'):
        for component in connected_parts(xyz,ids):
            size=np.ptp(component,axis=0)
            post='graphite paint' in material and size[2]>.75 and max(size[:2])<.38
            box='planter masonry' in material and size[2]>.26
            if not (post or box):
                continue
            footprint=MultiPoint(component[:,:2]).convex_hull
            bottom=component[component[:,2]-component[:,2].min()<.072]
            corners=[]
            for x,y,z in bottom:
                point=Point(x,y)
                hits=[(float(np.dot(info[i][1],[x,y,1.])),info[i][0]) for i in index.query(point.buffer(.001))
                      if surfaces[i].distance(point)<.0003]
                h,owner=max(hits)
                corners.append({'foot_enu':[x,y,z], 'parent_ground_up':terrain.at(x,y),'new_surface_up':h,'new_owner':owner})
            records.append({'type':'post' if post else 'planter','footprint_over_road_m2':footprint.intersection(lane).area,
                            'horizontal_clearance_from_road_m':footprint.distance(lane),'corners':corners})
    assert len(records)==13
    gaps=[p['foot_enu'][2]-p['new_surface_up'] for record in records for p in record['corners']]
    return {'items':records,'footprint_over_road_m2':sum(r['footprint_over_road_m2'] for r in records),
            'min_foot_minus_surface_m':min(gaps),'max_foot_minus_surface_m':max(gaps)}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('glb','parent_measurements','output'):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    result=measure(args.glb,args.parent_measurements)
    args.output.write_text(json.dumps(result,indent=1)+'\n')
    print('13 registered street fixtures',result['footprint_over_road_m2'],result['min_foot_minus_surface_m'],result['max_foot_minus_surface_m'])
