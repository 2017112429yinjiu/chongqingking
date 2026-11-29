"""Register the residential road, its footpath junction and the independent high ramp."""
import hashlib
import json
from pathlib import Path
import sys
from xml.etree import ElementTree
import numpy as np
from shapely.geometry import LineString, Point
from shapely.ops import substring

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0,str(ROOT/'work/scene_r24/street_blocks'))
sys.path.insert(0,str(HERE.parent/'east_road_seam'))
from source_ground import registration
from source_mesh import Glb

def make_controls():
    source = ROOT/'work/assets_incoming/r24_stall/osm_east.osm'
    game = ROOT/'work/project/chongqing_godot_v05/assets'
    xml = ElementTree.parse(source)
    nodes = {p.get('id'):(float(p.get('lon')),float(p.get('lat'))) for p in xml.iter('node')}
    local,_ = registration()
    ways = {}
    for way in xml.iter('way'):
        key=way.get('id')
        if key not in ('734116595','734116598','176034707'):continue
        ids=[node.get('ref') for node in way.findall('nd')]
        ways[key]={'ids':ids,'en':local([nodes[i] for i in ids]),'tags':{tag.get('k'):tag.get('v') for tag in way.findall('tag')}}
    road=LineString(ways['734116595']['en'])
    core=Glb(game/'chongqing_district.glb')
    def vertices(name):
        return np.unique(np.concatenate([v for _,v,_,_ in core.surfaces(name)]).round(6),axis=0)
    old=vertices('COL_Road_734116595_0_asphalt')
    z=old[old[:,0]>97,2].min()
    ring=old[(abs(old[:,2]-z)<.00001) & (old[:,0]>97)]
    ring=ring[np.argsort(ring[:,1])]
    assert len(ring)==2 and abs(ring[:,0].mean()-100)<.002
    flags=vertices('COL_Road_734116595_0_pavement')
    flags=flags[(abs(flags[:,2]-z-.1)<.00002) & (flags[:,0]>95)]
    flags=flags[np.argsort(flags[:,1])]
    assert len(flags)==4
    centre=ring.mean(axis=0)
    edge_station=road.project(Point(centre[:2]))
    inside=substring(road,edge_station-13.,road.length)
    ends=[0.,inside.length,*[inside.project(Point(p)) for p in inside.coords]]
    route=[list(inside.interpolate(s).coords[0]) for s in sorted(set([*ends,*np.arange(0.,inside.length,2.)]))]
    spaced=[]
    for p in route:
        if spaced and np.linalg.norm(np.asarray(p)-spaced[-1])<.20:spaced[-1]=p
        else:spaced.append(p)
    node=ways['734116595']['ids'][-1]
    host=LineString(ways['176034707']['en']); joint=host.project(Point(road.coords[-1]))
    host_section=list(substring(host,max(0,joint-11.),min(host.length,joint+11.)).coords)
    ramp_mesh=vertices('COL_Road_1256840008_0_asphalt')
    lowest=ramp_mesh[abs(ramp_mesh[:,2]-ramp_mesh[:,2].min())<.00005]
    ramp_mid=lowest.mean(axis=0)
    assert len(lowest)==2 and abs(ramp_mid[1]+100)<.002
    return {'map_file':source.relative_to(ROOT).as_posix(),'map_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
        'attribution':'© OpenStreetMap contributors, ODbL 1.0','project_control_way':734116601,
        'old_road_ends_enu':ring.tolist(),'old_footway_edges_enu':flags.tolist(),'old_road_centre_enu':centre.tolist(),
        'way':734116595,'side_footway_shared_node':6875055527,'terminal_shared_node':int(node),'receiving_way':176034707,
        'ways':ways,'source_road_distance_from_core_m':road.length-edge_station,'mapped_outer_path_en':list(substring(road,edge_station,road.length).coords),
        'receiving_way_near_node_en':host_section,'wheel_course_en':spaced,'ramp_old_south_boundary_enu':ramp_mid.tolist()}
if __name__=='__main__':
    output=make_controls()
    (HERE/'controls.json').write_text(json.dumps(output,ensure_ascii=False,indent=1)+'\n')
    print(output['old_road_ends_enu'],output['old_footway_edges_enu'],output['mapped_outer_path_en'],output['ramp_old_south_boundary_enu'])
