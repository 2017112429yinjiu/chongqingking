"""Read the actual world-space GLB vertices and measure them against the existing game parcel."""
from argparse import ArgumentParser
import hashlib
import json
from pathlib import Path
import struct
import numpy as np
from shapely.geometry import LineString, MultiPoint, Point, Polygon
from shapely.ops import unary_union
from site_plan import BOUNDARY, COURT_WALK, FIELD_LENGTH, FIELD_WIDTH, GALLERY_WALK, HOMES, LINK

def read_surfaces(path):
    data=path.read_bytes()
    magic,version,total=struct.unpack_from('<4sII',data)
    assert magic==b'glTF' and version==2 and total==len(data)
    length=struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+length]);start=20+length+8
    surfaces={}
    runoff_polygons=[]
    for node in doc['nodes']:
        if 'mesh' not in node:continue
        assert not {'matrix','translation','rotation','scale'}.intersection(node),node['name']
        for prim in doc['meshes'][node['mesh']]['primitives']:
            acc=doc['accessors'][prim['attributes']['POSITION']]
            assert acc['componentType']==5126 and acc['type']=='VEC3'
            view=doc['bufferViews'][acc['bufferView']]
            offset=start+view.get('byteOffset',0)+acc.get('byteOffset',0)
            v=np.ndarray((acc['count'],3),dtype='<f4',buffer=data,offset=offset,strides=(view.get('byteStride',12),4))
            enu=np.column_stack([v[:,0],-v[:,2],v[:,1]])
            material=doc['materials'][prim['material']]['name']
            surfaces.setdefault((node['name'],material),[]).append(enu)
            if node['name']=='CourtSurfaces' and material=='Runoff':
                face=doc['accessors'][prim['indices']];iv=doc['bufferViews'][face['bufferView']]
                offset=start+iv.get('byteOffset',0)+face.get('byteOffset',0)
                dtype={5121:'u1',5123:'<u2',5125:'<u4'}[face['componentType']]
                indices=np.frombuffer(data,dtype=dtype,count=face['count'],offset=offset).reshape(-1,3)
                for triangle in enu[indices]:
                    footprint=Polygon(triangle[:,:2])
                    if footprint.area>1.e-7:runoff_polygons.append(footprint)
    return {k:np.vstack(v) for k,v in surfaces.items()},unary_union(runoff_polygons)

def measure(file):
    s,runoff=read_surfaces(file)
    def hull(vertices):return MultiPoint(vertices[:,:2]).convex_hull
    roof_and_walls=np.vstack([v for (node,_),v in s.items() if node=='ClassroomWing'])
    wing=hull(roof_and_walls);field=hull(s[('CourtSurfaces','Court')]);yard=Polygon(BOUNDARY)
    route=LineString([p[:2] for p in LINK]+COURT_WALK+GALLERY_WALK)
    homes={}
    for i,((e,n),ca,sa,dx,dy,_) in enumerate(HOMES,41):
        house=Polygon([(e+ca*x-sa*y,n+sa*x+ca*y) for x,y in ((-dx,-dy),(dx,-dy),(dx,dy),(-dx,dy))])
        homes[i]={'old_frame_plan_m2':house.area,'overlap_by_yard_m2':yard.intersection(house).area,'overlap_by_wing_m2':wing.intersection(house).area,'overlap_by_field_m2':field.intersection(house).area}
    result={'export_sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'ground_source':'exported Court material vertices. Building uses the conservative hull of its complete exported envelope.',
        'yard_area_m2':yard.area,'playing_field_m2':field.area,'field_width_length_m':[FIELD_WIDTH,FIELD_LENGTH],
        'field_with_sport_apron_m2':runoff.area,'runoff_outside_yard_m2':runoff.difference(yard).area,
        'runoff_overlap_building_m2':runoff.intersection(wing).area,'east_turn_inside_runoff':runoff.covers(Point(COURT_WALK[-1])),
        'playing_surface_up_m':float(s['CourtSurfaces','Court'][:,2].max()),
        'wing_envelope_height_m':float(np.ptp(roof_and_walls[:,2])),'wing_hull_outside_yard_m2':wing.difference(yard).area,
        'playing_surface_outside_yard_m2':field.difference(yard).area,'building_field_overlap_m2':wing.intersection(field).area,
        'clearance_of_field_to_building_m':wing.distance(field),'route_outside_yard_m':route.difference(yard).length,'homes':homes,
        'gallery_landing_inside_hull':wing.covers(Point(GALLERY_WALK[-1]))}
    assert max(result[k] for k in ('wing_hull_outside_yard_m2','playing_surface_outside_yard_m2','building_field_overlap_m2','route_outside_yard_m'))<.0001
    assert abs(field.area-FIELD_WIDTH*FIELD_LENGTH)<.002
    assert result['gallery_landing_inside_hull'] and result['east_turn_inside_runoff']
    assert result['runoff_outside_yard_m2']<.001 and result['runoff_overlap_building_m2']<.001,result
    return result

if __name__=='__main__':
    parser=ArgumentParser(description=__doc__);parser.add_argument('glb',type=Path);parser.add_argument('output',type=Path)
    args=parser.parse_args();args.output.write_text(json.dumps(measure(args.glb),indent=1)+'\n')
