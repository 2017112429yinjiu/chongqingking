"""Subtract the shop clearance from vertical faces only, interpolating the parent's own UVs."""
import bmesh
import numpy as np
from mathutils import Vector
from pathlib import Path

def split(points,axis,value,direction):
    inside,outside=[],[]
    previous=points[-1];old=direction*(previous[0][axis]-value)
    for current in points:
        distance=direction*(current[0][axis]-value)
        if (old>0)!=(distance>0):
            f=old/(old-distance)
            cut=[a+(b-a)*f for a,b in zip(previous,current)]
            inside.append(cut);outside.append(cut)
        (inside if distance>=0 else outside).append(current)
        previous,old=current,distance
    return inside,outside

def area(points):
    if len(points)<3:return 0.
    a=points[0][1]
    return sum((points[i][1]-a).cross(points[i+1][1]-a).length*.5 for i in range(1,len(points)-1))

def subtract_faces(part, edge, low, high, vertical_only=True):
    mesh=bmesh.new();mesh.from_mesh(part.data)
    layer=mesh.loops.layers.uv.verify()
    matrix=part.matrix_world
    changed=[]
    for face in list(mesh.faces):
        if vertical_only and abs(face.normal.z)>.10:continue
        orig=[]
        for loop in face.loops:
            co=loop.vert.co.copy()
            world=matrix@co
            local=Vector((*edge.local(world.x,world.y),world.z-edge.height))
            orig.append([local,co,loop[layer].uv.copy()])
        bbox=np.array([p[0] for p in orig])
        if np.any(bbox.max(axis=0)<low) or np.any(bbox.min(axis=0)>high):continue
        inside=orig
        keep=[]
        for axis in range(3):
            for limit,sign in [(low[axis],1),(high[axis],-1)]:
                if not inside:break
                inside,outside=split(inside,axis,limit,sign)
                if area(outside)>.000005:keep.append(outside)
        if area(inside)<.00002:continue
        material=face.material_index
        changed.append({'parent_face':face.index,'area_removed_m2':round(area(inside),5)})
        mesh.faces.remove(face)
        for polygon in keep:
            corners=[]
            for p in polygon:
                if not corners or (p[1]-corners[-1][1]).length>.000001:corners.append(p)
            if len(corners)>2 and (corners[-1][1]-corners[0][1]).length<.000001:corners.pop()
            if len(corners)<3:continue
            new=mesh.faces.new([mesh.verts.new(row[1]) for row in corners])
            new.material_index=material
            for loop,row in zip(new.loops,corners):loop[layer].uv=row[2]
    mesh.to_mesh(part.data);mesh.free();part.data.update()
    return changed

def carve(scope, store, room_source, north_source, room_plan, ground):
    import bpy,re
    records={}
    for name, donor,low,high in [
        ('COL_Outer500_Building_envelopes',room_source,[-.12,-1.15,-.08],[3.73,1.37,2.445]),
        ('COL_Liangtingzi_RearStair_43',north_source,[.05,-1.67,-.07],[3.64,1.34,2.445])]:
        part=scope.donor(donor,name)
        bpy.context.view_layer.update()
        tops=[tuple(tuple(round(float(v),5) for v in part.data.vertices[i].co) for i in p.vertices)
              for p in part.data.polygons if p.normal.z>.70]
        if name=='COL_Liangtingzi_RearStair_43':
            from store_structure import waist
            from build_rooms import G,read
            records[name]=waist(scope,part,store,read(G/'matix_streets.json')['rear_stair'],ground)
            scope.borrowed[name]={m.name:re.sub(r'\.\d{3}$','',m.name) for m in part.data.materials}
            continue
        changed=subtract_faces(part,store,np.array(low),np.array(high))
        later=[tuple(tuple(round(float(v),5) for v in part.data.vertices[i].co) for i in p.vertices)
               for p in part.data.polygons if p.normal.z>.70]
        assert tops==later,(name,'tread or floor changed')
        assert changed,(name,'no vertical surfaces cut')
        records[name]={'cut_vertical_faces':changed,'unchanged_top_faces':len(tops),'clearance_local_bounds':[low,high]}
        if name in room_plan['borrowed_materials']:
            scope.borrowed[name]=room_plan['borrowed_materials'][name]
        else:
            scope.borrowed[name]={m.name:re.sub(r'\.\d{3}$','',m.name) for m in part.data.materials}
    return records
