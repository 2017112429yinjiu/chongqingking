"""Build the road formation and cut the same outer-terrain footprint out of the signed donor."""
import argparse
from collections import defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import warnings

import numpy as np
from shapely import constrained_delaunay_triangles, get_parts, make_valid
from shapely.geometry import Polygon, box
from shapely import STRtree
from old_approach import clearance_planes
from shapely.ops import unary_union

from formation import Terrain, RoadMeshes, low_roads, north_road
from source_mesh import Glb
from roadside import verge_trees
from public_edge import PublicEdge

HERE=Path(__file__).resolve().parent
GAME=HERE.parents[3]/'project/chongqing_godot_v05/assets'
DONOR=GAME/'district_500/outer_district.glb'
CORE=GAME/'chongqing_district.glb'

def clipped_tiles(area, mesh, donor, *, planes=None, only_tiles=None):
    if planes is None:
        planes=clearance_planes(GAME/'district_500/nanqu-rail-grade.glb')
    plane_index=STRtree([polygon for polygon,_ in planes])
    report={}
    for name,node in donor.nodes.items():
        if not name.startswith('COL_Outer500_Surface_'): continue
        if only_tiles is not None and name not in only_tiles: continue
        grid_x,grid_y=map(int,name.rsplit('_',2)[1:])
        x,y=grid_x*50-250,grid_y*50-250
        tile_box=box(x,y,x+50,y+50)
        if area.intersection(tile_box).area<1e-6 and not len(plane_index.query(tile_box,predicate='intersects')): continue
        stats={'before_triangles':0,'affected_triangles':0,'unchanged_triangles':0,'removed_projected_m2':0.,
               'triangles_with_grade_clearance':0,'max_earth_cut_under_existing_road_m':0.}
        tile=defaultdict(list)
        for s,(mat,vertices,indices,uv) in enumerate(donor.surfaces(name)):
            attrs=donor.model['meshes'][node['mesh']]['primitives'][s]['attributes']
            assert set(attrs)=={'POSITION','NORMAL','TEXCOORD_0'}
            gl=donor.array(attrs['NORMAL']);normals=np.column_stack((gl[:,0],-gl[:,2],gl[:,1]))
            packed=np.column_stack((vertices,uv[:,0],1.-uv[:,1],normals))
            slot=f'Terrain{s:02d}_{mat}'
            for ids in indices:
                pts=packed[ids];stats['before_triangles']+=1
                tri=Polygon(pts[:,:2])
                planes_here=plane_index.query(tri,predicate='intersects')
                if tri.area<1e-10 or (not area.intersects(tri) and not len(planes_here)):
                    tile[slot].append(pts.round(8).tolist());stats['unchanged_triangles']+=1
                    continue
                remaining=tri.difference(area)
                loss=tri.area-remaining.area
                affine=np.linalg.solve(np.column_stack((pts[:,:2],np.ones(3))),pts[:,2:])
                pieces=[]
                for idx in planes_here:
                    polygon,ceiling=planes[idx]
                    part=remaining.intersection(polygon)
                    if part.area<1e-9: continue
                    for face in get_parts(part):
                        if face.geom_type!='Polygon' or face.area<1e-9:continue
                        xy=np.array(face.exterior.coords)[:-1]
                        lowers=np.column_stack((xy,np.ones(len(xy))))@(affine[:,0]-ceiling)
                        if lowers.max()>1e-6:
                            pieces.append((face,ceiling))
                            stats['max_earth_cut_under_existing_road_m']=max(stats['max_earth_cut_under_existing_road_m'],float(lowers.max()))
                            remaining=remaining.difference(face)
                if loss<1e-9 and not pieces:
                    tile[slot].append(pts.round(8).tolist());stats['unchanged_triangles']+=1
                    continue
                stats['affected_triangles']+=1;stats['removed_projected_m2']+=loss
                stats['triangles_with_grade_clearance']+=int(bool(pieces))
                pieces.extend((part,None) for part in get_parts(remaining) if part.geom_type=='Polygon' and part.area>1e-9)
                for part,ceiling in pieces:
                    for face in get_parts(constrained_delaunay_triangles(part)):
                        xy=np.asarray(face.exterior.coords)[:-1,:2]
                        if face.area<1e-10: continue
                        if np.linalg.det(xy[1:]-xy[0])<0:xy=xy[::-1]
                        basis=np.column_stack((xy,np.ones(3)))
                        values=np.column_stack((xy,basis@affine))
                        if ceiling is not None:
                            values[:,2]=np.minimum(values[:,2],basis@ceiling)
                            normal=np.cross(values[1,:3]-values[0,:3],values[2,:3]-values[0,:3])
                            values[:,5:8]=normal/max(np.linalg.norm(normal),1e-12)
                        else:
                            values[:,5:8]/=np.maximum(np.linalg.norm(values[:,5:8],axis=1,keepdims=True),1e-9)
                        tile[slot].append(values.round(8).tolist())
        if stats['affected_triangles']:
            mesh.parts[name]=tile
            stats['after_triangles']=sum(map(len,tile.values()))
            report[name]=stats
    return report

def main(parent,output):
    warnings.filterwarnings('ignore',message='Arrays of 2-dimensional vectors are deprecated.*')
    output.mkdir(exist_ok=True,parents=True)
    raw=json.loads((parent/'geometry.json').read_bytes())
    terrain=Terrain(raw)
    mesh=RoadMeshes(terrain)
    spec=json.loads((HERE/'map.json').read_bytes())
    core=Glb(CORE)
    street_edge=PublicEdge(GAME/'district_500',terrain)
    ends=low_roads(mesh,core,spec,street_edge)
    ends.update(north_road(mesh,core,spec,raw))
    parts=[make_valid(x) for x in mesh.surface+mesh.outer if not x.is_empty and x.area>1e-9]
    footprint=unary_union(parts)
    assert footprint.is_valid
    donor=Glb(DONOR)
    tiles=clipped_tiles(footprint,mesh,donor)
    preserved_flags=street_edge.preserve_paving(mesh)
    assert tiles and 85<footprint.bounds[0]<102 and abs(footprint.bounds[2]-250)<1e-5
    with gzip.open(output/'formation.json.gz','wt',encoding='utf-8',compresslevel=3) as f:
        json.dump(mesh.parts,f,separators=(',',':'))
    summary={'core_glb_sha256':hashlib.sha256(CORE.read_bytes()).hexdigest(),
             'terrain_glb_sha256':hashlib.sha256(DONOR.read_bytes()).hexdigest(),
             'source_geometry_sha256':hashlib.sha256((parent/'geometry.json').read_bytes()).hexdigest(),
             'map_sha256':spec['sha256'],'measured_ends':ends,'terrain_tiles':tiles,
             'formation_bounds_en':footprint.bounds,'formation_plan_m2':footprint.area,
             'verge_trees':verge_trees(donor,terrain,footprint),
             'retained_jiefang_flags':preserved_flags,'footway_stations_enu':mesh.footway,
             'removed_outer_terrain_plan_m2':sum(v['removed_projected_m2'] for v in tiles.values()),
             'road_components':{k:sum(map(len,v.values())) for k,v in mesh.parts.items() if k not in tiles}}
    (output/'formation-report.json').write_text(json.dumps(summary,ensure_ascii=False,indent=1)+'\n')
    print(json.dumps({k:summary[k] for k in ('formation_bounds_en','formation_plan_m2','removed_outer_terrain_plan_m2','road_components')}))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('survey',type=Path)
    parser.add_argument('output',type=Path)
    a=parser.parse_args()
    main(a.survey,a.output)
