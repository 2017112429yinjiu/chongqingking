"""Regrade original editable game meshes in place and keep their source seams and UVs."""
from pathlib import Path
import bpy, bmesh, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from site_plan import PLAYER, SCENE, HOMES, grade, smooth, slope_height

def donor(path,name):
    with bpy.data.libraries.load(str(path)) as (src,dst):
        if name not in src.objects:raise ValueError(f"{name} missing from {path}")
        dst.objects=[name]
    obj=dst.objects[0]
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.update()
    return obj

def align_public_footings(bm, world):
    """Insert actual house-edge and toe lines before evaluating the sharply changing ground height."""
    inverse=world.inverted()
    for (east,north),ca,sa,half_w,half_d,_ in HOMES:
        u=Vector((ca,sa,0));v=Vector((-sa,ca,0));center=Vector((east,north,0))
        side=u if east<60 else -u
        lines=[(center+side*half_w,v,half_d+1.5,side)]
        if east<60:
            lines.append((center+u*((3.3+half_w)/2)-v*half_d,u,(half_w-3.3)/2+1.75,-v))
        for start,along,half,normal in lines:
            for width in (0.,.145,.88):
                plane=start+normal*width
                faces=[]
                for face in bm.faces:
                    points=[world@vert.co-plane for vert in face.verts]
                    ds=[p.dot(normal) for p in points]
                    if min(ds)>-.00001 or max(ds)<.00001:continue
                    ts=[p.dot(along) for p in points]
                    if min(ts)>half or max(ts)<-half:continue
                    faces.append(face)
                if faces:
                    edges={edge for face in faces for edge in face.edges}
                    verts={vert for face in faces for vert in face.verts}
                    bmesh.ops.bisect_plane(bm,geom=list(verts)+list(edges)+faces,
                        plane_co=inverse@plane,plane_no=world.to_3x3().transposed()@normal,dist=.000005)

def build(out):
    entries={}
    def group(p,names,kind):
        for n in names:entries[n]=(p,kind)
    group(PLAYER/'public-fronts.blend',['COL_Outer500_Surface_06_08'],'tile')
    group(SCENE/'district_500/outer_district.blend',['COL_Outer500_Surface_06_09'],'tile')
    group(PLAYER/'ridge-footway.blend',['COL_Player04_ContinuousPublicFootway','Player04_MasonryReturnsAndJoints'],'ridge')
    group(PLAYER/'north-public-yards.blend',['COL_Player03_BackfilledRetainingTerrace','Player03_ReturnsDripAndCap'],'wall')
    group(PLAYER.parent/'street_groups/north_edges/north-38-40-41.blend',
          ['COL_North41_PublicRetaining','North41_CoursesAndWeathering','North41_WallCoping','North41_HistoricDisplayWall','COL_North41_Street','COL_North41_Footway','North41_StoneJointsAndKerb','North41_StoneFlagJoint'],'north')
    group(PLAYER.parent/'acceptance/acceptance-north.blend',['Review41_CopingAndGroundedWallDetails','North41_CoursesAndWeathering'],'wall')
    replacements=[]; stats={};borrow={};original_ground=[]
    def ground_height(x,y):
        for tree in original_ground:
            hit=tree.ray_cast(Vector((x,y,100)),Vector((0,0,-1)),110)[0]
            if hit is not None:return hit.z
        raise ValueError((x,y))
    for name,(lib,kind) in entries.items():
        obj=donor(lib,name);mat=obj.matrix_world.copy();inv=mat.inverted()
        moved=0; max_change=0.
        cut=(kind=='wall' or name in ('COL_North41_PublicRetaining','North41_CoursesAndWeathering','North41_WallCoping'))
        if cut:
            bm=bmesh.new();bm.from_mesh(obj.data)
            bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00005)
            result=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                plane_co=inv@Vector((60.86,173,40)),plane_no=mat.to_3x3().transposed()@Vector((1,0,0)),clear_outer=True,dist=.00001)
            rim=[e for e in result['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_valid and e.is_boundary]
            if rim:bmesh.ops.holes_fill(bm,edges=rim)
            bm.to_mesh(obj.data);bm.free();obj.data.update()
        if kind=='ridge':
            bm=bmesh.new();bm.from_mesh(obj.data)
            bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00005)
            cut_result=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                plane_co=inv@Vector((78.44,188.8,42)),plane_no=mat.to_3x3().transposed()@Vector((1,0,0)),clear_inner=True,dist=.00001)
            rim=[e for e in cut_result['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_valid and e.is_boundary]
            if rim:bmesh.ops.holes_fill(bm,edges=rim)
            bm.to_mesh(obj.data);bm.free();obj.data.update()
        if kind=='tile':
            original_ground.append(BVHTree.FromPolygons([mat@v.co for v in obj.data.vertices],[p.vertices[:] for p in obj.data.polygons]))
        if kind=='tile':
            # Resolve the curved cut on both sides of the N200 tile seam. Existing UVs interpolate per face.
            bm=bmesh.new();bm.from_mesh(obj.data)
            for level in range(6):
                long_edges=[]
                for e in bm.edges:
                    a,b=(mat@v.co for v in e.verts)
                    if max(a.x,b.x)<51 or min(a.x,b.x)>86 or max(a.y,b.y)<170 or min(a.y,b.y)>224:continue
                    tight=(min(a.x,b.x)<64.0 and max(a.x,b.x)>54.0 and min(a.y,b.y)<192.5 and max(a.y,b.y)>178.4) or (min(a.x,b.x)<76.5 and max(a.x,b.x)>71.5 and min(a.y,b.y)<194. and max(a.y,b.y)>188.0)
                    target=.31 if tight else 1.06
                    if (Vector((a.x,a.y))-Vector((b.x,b.y))).length>target:long_edges.append(e)
                if not long_edges:break
                bmesh.ops.subdivide_edges(bm,edges=long_edges,cuts=1,use_grid_fill=True)
            if name=='COL_Outer500_Surface_06_08':align_public_footings(bm,mat)
            bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
            bm.to_mesh(obj.data);bm.free();obj.data.update()
        for v in obj.data.vertices:
            pt=mat@v.co;x,y,z=pt
            if kind=='tile':
                z=grade(x,y,z)
            elif kind=='ridge':
                # Fold the western tip to the common public southern shoulder, keeping the 42 front stair.
                f=smooth((78.72-x)/7.8)
                y-=f*6.05
                if f>0:
                    surveyed=ground_height(x,y)
                    target=grade(x,y,surveyed)+.023
                    z+=(target+.05*(z-42.26)-z)*f
                # The old broad stair skirt crossed the new indoor-side footpath at E76.32.
                # Bury only its overlapping shoulder; the existing 42 doorway approach stays to the north.
                if x<83.8 and 185.05<y<190.22:
                    weight=smooth((190.22-y)/.65)*smooth((y-185.05)/.64)*smooth((83.8-x)/1.20)
                    z-=weight*max(0.,z-(slope_height(x,y)-.48))
            elif name=='North41_HistoricDisplayWall':
                # Move the complete dated display to the fully retained west end of its own supporting wall.
                x-=9.55
                y+=.78
                z+=.10
            elif name in ['COL_North41_Street','COL_North41_Footway','North41_StoneJointsAndKerb','North41_StoneFlagJoint']:
                z=grade(x,y,z)
            elif cut:
                pass
            q=Vector((x,y,z)); delta=(q-pt).length
            if delta>1.e-5:
                moved+=1; max_change=max(max_change,delta);v.co=inv@q
        if not moved and not cut and kind!='ridge':raise RuntimeError('No grading vertices in '+name)
        if name in ('COL_North41_Street','COL_North41_Footway','COL_Player03_BackfilledRetainingTerrace'):
            bm=bmesh.new();bm.from_mesh(obj.data)
            bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3],quad_method='BEAUTY',ngon_method='BEAUTY')
            bm.to_mesh(obj.data);bm.free()
        obj.data.update()
        # The active district supplies the exact albedo/normal/roughness materials
        # for each non-terrain donor. Stand-ins keep the transport file compact.
        slots={}
        for i,slot in enumerate(obj.material_slots):
            src=slot.material
            old_name=src.name.split('.00')[0] if src else ''
            placeholder=bpy.data.materials.new('EarthSlot'+str(len(replacements)).zfill(2)+'_'+str(i).zfill(2))
            placeholder.diffuse_color=(.43,.43,.39,1)
            slot.material=placeholder
            if name=='Player03_ReturnsDripAndCap':old_name='North-Public-Yards review brushed flag with mineral inclusions'
            if kind!='tile':slots[placeholder.name]=old_name
        if slots:borrow[name]=slots
        replacements.append(name)
        stats[name]={'source':str(lib.relative_to(SCENE)),'moved_vertices':moved,'max_displacement_m':max_change,'closed_cut_at_e':60.86 if cut else None}
    return replacements,stats,borrow,ground_height,lambda x,y: grade(x,y,ground_height(x,y))
