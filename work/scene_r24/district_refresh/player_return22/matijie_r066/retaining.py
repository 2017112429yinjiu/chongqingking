"""Open the one surveyed obsolete wall crossing the R066 street and the adjoining footway."""
from pathlib import Path
from math import isclose
import json,struct,sys
import bmesh,bpy
from mathutils import Vector
from roadbed import coords

NAME='COL_Outer500_Retaining_and_boundaries'
HIT=(-63.05547,173.20790,46.66606)
AXIS=Vector((1.,-.270826)).normalized()
NORMAL=Vector((-AXIS.y,AXIS.x))
def wall_point(distance):
    return Vector(HIT[:2])+AXIS*distance
def end_offset(east):
    # End inside the backed wall on either side. Original masonry beyond both ends stays in place.
    a,b=(-2.,8.) if east else (-10.,0.)
    for _ in range(36):
        t=(a+b)/2
        en=wall_point(t);centre,left,right=coords(en.y)
        target=centre+right+1.36 if east else centre-left-.80
        if en.x<target:a=t
        else:b=t
    return (a+b)/2
def build_cut(here,assets,ground):
    source=here.parents[1]/'street_groups/zhongxing_arcade10/zhongxing-arcade10.blend'
    parent=json.loads((assets/'district_500/zhongxing-arcade10.json').read_bytes())
    with bpy.data.libraries.load(str(source),link=False) as (_,items):items.objects=[NAME]
    wall=items.objects[0];bpy.context.collection.objects.link(wall)
    bm=bmesh.new();bm.from_mesh(wall.data);bm.normal_update()
    tag=bm.faces.layers.int.new('r066_crossing')
    start,end=end_offset(False),end_offset(True)
    selected=[]
    for face in bm.faces:
        points=[v.co.copy() for v in face.verts]
        if not all(169.0<p.y<177.0 for p in points):continue
        if abs(face.normal.z)>.003 or any(abs((p.xy-Vector(HIT[:2])).dot(NORMAL))>.012 for p in points):continue
        s=[(p.xy-Vector(HIT[:2])).dot(AXIS) for p in points]
        if max(s)<=start or min(s)>=end:continue
        assert wall.data.materials[face.material_index].name.startswith('CQEastParentSlot017')
        face[tag]=1
        selected.append([list(v) for v in points])
    assert selected, 'No original masonry at the reproduced impact'
    faces_before=len(bm.faces)
    for distance in (start,end):
        active=[f for f in bm.faces if f[tag]]
        geom={elem for f in active for elem in [f,*f.edges,*f.verts]}
        point=wall_point(distance)
        bmesh.ops.bisect_plane(bm,geom=list(geom),dist=1.e-6,plane_co=(*point,0.),plane_no=(*AXIS,0.))
    removed=[f for f in bm.faces if f[tag] and start<(f.calc_center_median().xy-Vector(HIT[:2])).dot(AXIS)<end]
    cut_count=len(removed);assert cut_count>=5
    bmesh.ops.delete(bm,geom=removed,context='FACES')
    bm.faces.layers.int.remove(tag)
    bm.to_mesh(wall.data);bm.free();wall.data.update()
    end_points=[list(wall_point(i)) for i in (start,end)]
    record={'owner':NAME,'first_uphill_collision_enu':HIT,'matched_parent_faces':selected,'material':'Coursed retaining masonry.002',
            'faces_before':faces_before,'faces_after':len(wall.data.polygons),'cut_faces':cut_count,
            'endpoints_en':end_points,'opening_length_m':end-start,'observed_original_crown_above_ground_m':
              [min(max(p[2]-ground.h(*p[:2]) for p in f) for f in selected),max(max(p[2]-ground.h(*p[:2]) for p in f) for f in selected)]}
    return wall,parent['borrowed_materials'][NAME],record

def remove_lane_lamp(here,assets):
    name='Outer500_Street_furniture'
    source=here.parent/'house-rooms.blend'
    parent=json.loads((assets/'district_500/return22-rooms.json').read_bytes())
    with bpy.data.libraries.load(str(source),link=False) as (_,rows):rows.objects=[name]
    lamp=rows.objects[0];bpy.context.collection.objects.link(lamp)
    bm=bmesh.new();bm.from_mesh(lamp.data);count=len(bm.faces)
    parts=[f for f in bm.faces if all(-64.49<v.co.x<-63.98 and 174.09<v.co.y<174.94 and 46.17<v.co.z<51.07 for v in f.verts)]
    assert len(parts)==18 and all(lamp.data.materials[f.material_index].name.split('.')[0] in ('CQEastParentSlot039','CQEastParentSlot040') for f in parts)
    labels=[f.index for f in parts]
    bmesh.ops.delete(bm,geom=parts,context='FACES')
    bm.to_mesh(lamp.data);bm.free();lamp.data.update()
    # House rooms is the last layer to edit street furniture. Bind only its exported surfaces.
    with (assets/'district_500/return22-rooms.glb').open('rb') as stream:
        stream.seek(12)
        length,kind=struct.unpack('<II',stream.read(8))
        assert kind==0x4E4F534A
        gltf=json.loads(stream.read(length))
    node=next(o for o in gltf['nodes'] if o.get('name')==name)
    primitives=gltf['meshes'][node['mesh']]['primitives']
    labels_in_glb=[gltf['materials'][p['material']]['name'] for p in primitives]
    slots={key:parent['borrowed_materials'][name][key] for key in labels_in_glb}
    assert len(slots)==len(primitives)
    return lamp,slots,{'owner':name,'parent_blend':'../house-rooms.blend','prior_faces':count,'removed_pole_and_head_faces':labels,
        'bounds_enu':[[-64.485,174.096,46.178],[-63.991,174.927,51.058]],'old_axis_enu':[-64.257,174.517,46.178]}
