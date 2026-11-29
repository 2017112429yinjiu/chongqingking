"""Read the full OSM way against the existing 734116601 registration and the original 100 m cut."""
from pathlib import Path
from hashlib import sha256
from xml.etree import ElementTree
import json,sys
import numpy as np
from shapely.geometry import Polygon,LineString,box
here=Path(__file__).resolve().parent
f=json.loads((here.parents[1]/'street_groups/north_edges/field.json').read_text())['transform']
raw=Path(sys.argv[1]).read_bytes();doc=ElementTree.fromstring(raw)
nodes={n.get('id'):[float(n.get('lon')),float(n.get('lat'))] for n in doc.findall('node')}
way=doc.find('way');assert way.get('id')=='809889604'
geo=np.array([nodes[n.get('ref')] for n in way.findall('nd')]);xy=np.c_[geo-f['wgs_origin'],np.ones(len(geo))]@f['matrix']
footprint=Polygon(xy);north=footprint.intersection(box(-250,100,250,250))
cross=[]
registered=json.loads((here.parents[1]/'street_groups/run/plot-registration.json').read_text())['ways']
for wid,row in registered.items():
    path=row['east_north']
    if 'highway' not in row.get('tags',{}) or len(path)<2:continue
    inside=LineString(path).intersection(north).length
    if inside>.01:cross.append([wid,inside])
owners=[]
if len(sys.argv)>2:
    for name,visible,_,mesh,scene,center,sz,*rest in json.loads(Path(sys.argv[2]).read_text())['nodes']:
        if not visible or mesh!='ArrayMesh' or max(sz[0],sz[2])>65 or sz[1]<1.6:continue
        e,h,z=center;w,d=sz[0]*.5,sz[2]*.5
        overlap=box(e-w,-z-d,e+w,-z+d).intersection(north).area
        if overlap>4.:owners.append([name,round(overlap,3)])
record={'source':'https://api.openstreetmap.org/api/0.6/way/809889604/full','way':809889604,
        'version':way.get('version'),'timestamp':way.get('timestamp'),'input_sha256':sha256(raw).hexdigest(),
        'attribution':'© OpenStreetMap contributors, ODbL 1.0','way_tags':{v.get('k'):v.get('v') for v in way.findall('tag')},
        'original_en':xy.round(6).tolist(),'clip_north_m':100.,'remaining_ring':np.array(north.exterior.coords).round(6).tolist()[:-1],
        'whole_area_m2':footprint.area,'outside_old_model_m2':north.area,'registered_road_intersections':cross,
        'visible_parent_bounds_overlaps_m2':owners}
if len(sys.argv)>3:
    neighbor=Path(sys.argv[3]).read_bytes(); tree=ElementTree.fromstring(neighbor)
    sibling=tree.find('way');assert sibling.get('id')=='809889603'
    coords={n.get('id'):[float(n.get('lon')),float(n.get('lat'))] for n in tree.findall('node')}
    raw_ring=np.array([coords[n.get('ref')] for n in sibling.findall('nd')])
    ring=np.c_[raw_ring-f['wgs_origin'],np.ones(len(raw_ring))]@f['matrix']
    other=Polygon(ring)
    merged=north.boundary.intersection(other.boundary)
    partylines=list(merged.geoms) if hasattr(merged,'geoms') else [merged]
    record['neighbour']={'way':809889603,'sha256':sha256(neighbor).hexdigest(),'source':'https://api.openstreetmap.org/api/0.6/way/809889603/full',
          'overlap_area_m2':other.intersection(north).area,'common_length_m':merged.length,
          'shared_segments':[list(ln.coords) for ln in partylines if ln.geom_type=='LineString'],'original_en':ring.tolist()}
(here/'footprint.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
print('area',footprint.area,north.area,'known roads',cross,'old bounds',owners[:21])
