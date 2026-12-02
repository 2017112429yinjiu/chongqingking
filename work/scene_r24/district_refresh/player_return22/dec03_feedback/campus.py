"""Join the public forecourt to an original school terrace laid beyond both occupied houses."""
from pathlib import Path
import json, math
import bpy, bmesh
import numpy as np

def build(s):
    path=np.asarray(s.site["link_enu"],dtype=float)
    tangent=np.diff(path[:,:2],axis=0);tangent/=np.linalg.norm(tangent,axis=1)[:,None]
    normals=np.stack((-tangent[:,1],tangent[:,0]),axis=1)
    miter=np.vstack((normals[0],normals[1:]+normals[:-1],normals[-1]))
    miter/=np.linalg.norm(miter,axis=1)[:,None]
    miter/=np.sum(miter*np.vstack((normals,normals[-1])),axis=1)[:,None]
    flags=s.part("COL_Dec03_SchoolLinkFlags");bank=s.part("COL_Dec03_SchoolTerraceMasonry")
    rail=s.part("Dec03_SchoolWalkRailsAndWeeps")
    half=s.site["path_width_m"]/2
    def p(i,across):
        x,y=path[i,:2]+across*miter[i]
        return np.array((x,y,path[i,2]))
    for i in range(len(path)-1):
        for near,far,material in [(-half,-half+.14,"cap"),(-half+.14,half-.14,"flags"),(half-.14,half,"cap")]:
            top=[p(i,near),p(i+1,near),p(i+1,far),p(i,far)]
            ring=[pt[:2] for pt in top]
            s.prism(flags,ring,[min(pt[2]-.08,s.h(pt)-.13) for pt in top],[pt[2] for pt in top],material)
        # Rail the raised part of the new climb while leaving the intersection with the original footway open.
        if i<8 or i>=16:continue
        for side in (-1,1):
            a,b=p(i,side*(half-.045)),p(i+1,side*(half-.045))
            for level in (.51,.94):rail.tube(a+[0,0,level],b+[0,0,level],.035,"steel",10)
            spans=math.ceil(np.linalg.norm(b-a)/1.65)
            for k in range(spans+int(i==15)):
                q=a+(b-a)*k/spans
                rail.tube(q,q+[0,0,.94],.032,"steel")
    e,n,h=s.site["court_origin_enu"]
    # Perimeter foundation is inside the playing terrace. Each strip samples the exterior hillside at its toes.
    edges=[((e-14,n-1.4),(e-1.15,n-1.4)),((e+1.15,n-1.4),(e+14,n-1.4)),
           ((e+14,n-1.4),(e+14,n+32)),((e+14,n+32),(e-14,n+32)),((e-14,n+32),(e-14,n-1.4))]
    feet=[]
    for aa,bb in edges:
        a,b=np.array(aa),np.array(bb)
        axis=(b-a)/np.linalg.norm(b-a);inner=np.array([-axis[1],axis[0]])
        count=math.ceil(np.linalg.norm(b-a)/1.7)
        for k in range(count):
            x=a+(b-a)*k/count;y=a+(b-a)*(k+1)/count
            ring=[x,y,y+inner*.38,x+inner*.38]
            levels=[min(h-.62,s.h(pt)-.26) for pt in ring]
            s.prism(bank,ring,levels,[h-.38]*4,"stone");feet.extend(levels)
            if k%3==1 and max(levels)<h-1.75:
                q=(x+y)/2
                rail.tube((*q,h-1.42),(*(q-inner*.09),h-1.45),.062,"steel",10)
    s.sections["terrace"]={"court_origin_enu":[e,n,h],"foot_height_range":[min(feet),max(feet)],"foot_embed_m":.26,
            "width_m":28,"depth_m":33.4,"path_width_m":2*half,"crossing_existing_public_footway_enu":path[4:6].tolist(),
            "retained_house_frames":[41,42],"new_space":"original game design"}
    # Three existing trees fall inside the new rear terrace. Reuse them immediately outside the new building.
    for name,pt in {"Outer500_Plant_135":(78.6,223.6),"Outer500_Plant_143":(79.9,235.5),"Outer500_Plant_187":(45.0,231.5)}.items():
        z=s.h(pt)-.045
        s.tree_levels[name]={"mesh_enu":[*pt,z],"soil_up":z}
    # The old line is a single vertical membrane. Release the crossing and rebuild the remaining free edge in stone.
    src=Path(__file__).resolve().parent.parent/"school_sidewalk"
    wallname="COL_Outer500_Retaining_and_boundaries"
    with bpy.data.libraries.load(str(src/"school-sidewalk.blend")) as (_,lib):lib.objects=[wallname]
    old=lib.objects[0];bpy.context.collection.objects.link(old)
    bm=bmesh.new();bm.from_mesh(old.data);old_faces=len(bm.faces)
    edges={}
    patches=[]
    for face in bm.faces:
        if "ParentSlot017" not in old.material_slots[face.material_index].name:continue
        xyz=[np.array(old.matrix_world@v.co) for v in face.verts]
        mid=np.mean(xyz,axis=0)
        if not (16<mid[0]<83 and 160<mid[1]<191):continue
        key=sorted(set(tuple(np.round(v[:2],3)) for v in xyz))
        if len(key)!=2:continue
        pair=tuple(key)
        endpoints=edges.setdefault(pair,[[],[]])
        for v in xyz:endpoints[key.index(tuple(np.round(v[:2],3)))].append(float(v[2]))
        patches.append(face)
    if len(patches)!=35:raise ValueError(f"Expected the north street web; found {len(patches)} faces")
    bmesh.ops.delete(bm,geom=patches,context="FACES");bm.to_mesh(old.data);bm.free();old.data.update()
    s.replaced.append(old)
    project=src.parents[3]/"project/chongqing_godot_v05/assets/district_500"
    s.borrowed[wallname]=json.loads((project/"school-sidewalk.json").read_bytes())["borrowed_materials"][wallname]
    body=s.part("COL_Dec03_NorthFootwayStoneEdge")
    lengths=[]
    for (aa,bb),ends in sorted(edges.items()):
        a,b=np.array(aa),np.array(bb)
        # The upper route already has full-depth masonry and multiple active doorway/stair connections.
        if (a[0]+b[0])*.5>49.0:continue
        length=np.linalg.norm(b-a);direction=(b-a)/length;inward=np.array([-direction[1],direction[0]])
        x=a;y=b
        ring=[x,y,y+inward*.32,x+inward*.32]
        base=[s.h(p)-.20 for p in ring];top=[s.h(p)+.27 for p in ring]
        s.prism(body,ring,base,top,"stone")
        a1=x-inward*.025;b1=y-inward*.025;cap=[a1,b1,y+inward*.345,x+inward*.345]
        s.prism(body,cap,[z-.012 for z in top],[z+.067 for z in top],"cap")
        lengths.append(length)
    s.sections["wall04"]={"parent_faces":old_faces,"removed_vertical_faces":len(patches),"stone_run_m":sum(lengths),
                           "body_width_m":.32,"cap_width_m":.37,"grade_clearance_m":.337,
                           "open_ends":"Existing 41 and 42 public stair, original footway, crossing to game court"}
