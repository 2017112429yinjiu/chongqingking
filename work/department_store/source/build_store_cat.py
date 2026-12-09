"""Sculpted ginger shop cat, in metres. Blender +Y faces Godot -Z."""
from pathlib import Path
import math
import bpy
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0

def material(name, rgb, roughness):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1)
    mat.use_nodes = True
    p = mat.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Roughness"].default_value = roughness
    return mat

fur = material("Burnished ginger", (.60,.252,.075), .82)
stripe = material("Cinnamon stripes", (.245,.079,.024), .85)
cream = material("Porcelain cream", (.94,.805,.57), .78)
rose = material("Warm shell", (.58,.246,.18), .78)
ink = material("Lacquer ink", (.021,.025,.020), .36)
jade = material("Celadon iris", (.39,.63,.38), .31)
green = material("Bottle green cotton", (.041,.168,.112), .78)
brass = material("Stamped brass", (.70,.45,.13), .38)
groups = {}

def mesh(group, points, faces, mats, indices=None):
    data = bpy.data.meshes.new(group)
    data.from_pydata(points, [], faces)
    for mat in mats: data.materials.append(mat)
    data.update()
    for p in data.polygons:
        p.use_smooth=True
        if indices: p.material_index=indices[p.index]
    obj=bpy.data.objects.new(group,data)
    bpy.context.collection.objects.link(obj)
    groups.setdefault(group,[]).append(obj)

def egg(group, center, scale, mat, tilt=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=center)
    obj=bpy.context.object
    obj.scale=scale
    obj.rotation_euler.y=tilt
    obj.data.materials.append(mat)
    for p in obj.data.polygons: p.use_smooth=True
    groups.setdefault(group,[]).append(obj)

def rings(group, rows, mats, colour=lambda j,i:0, n=40):
    # (height, x, y, width radius, depth radius)
    pts=[(x+w*math.cos(i*math.tau/n),y+d*math.sin(i*math.tau/n),z)
         for z,x,y,w,d in rows for i in range(n)]
    faces=[]; ids=[]
    for j in range(len(rows)-1):
        for i in range(n):
            k=j*n+i; l=j*n+(i+1)%n
            faces.append((k,l,l+n,k+n)); ids.append(colour(j,i))
    faces.extend((tuple(reversed(range(n))),tuple(range(len(pts)-n,len(pts)))))
    mesh(group,pts,faces,mats,ids+[0,0])

def cord(group, path, radii, paints, band=lambda t:0, n=12):
    pts=[]; faces=[]; ids=[]
    for j,point in enumerate(path):
        axis=(Vector(path[min(j+1,len(path)-1)])-Vector(path[max(0,j-1)])).normalized()
        ref=Vector((1,0,0)) if abs(axis.x)<.9 else Vector((0,1,0))
        u=axis.cross(ref).normalized(); v=axis.cross(u)
        for i in range(n):
            a=i*math.tau/n
            pts.append(Vector(point)+radii[j]*(math.cos(a)*u+math.sin(a)*v))
        if j:
            for i in range(n):
                k=(j-1)*n+i; l=(j-1)*n+(i+1)%n
                faces.append((k,l,l+n,k+n)); ids.append(band(j))
    faces.extend((tuple(reversed(range(n))),tuple(range(len(pts)-n,len(pts)))))
    mesh(group,pts,faces,paints,ids+[0,band(len(path)-1)])

body="CatCoat"
rings(body,[(.152,0,-.045,.060,.12),(.170,0,-.04,.111,.193),(.21,0,-.03,.139,.245),
    (.29,0,-.035,.153,.267),(.36,0,-.053,.149,.244),(.401,0,-.088,.127,.20),
    (.432,0,-.108,.083,.14),(.439,0,-.117,.028,.05)],[fur,cream],
    lambda j,i:int(j<3 and 6<=i<=14))
head="CatHead"
rings(head,[(.314,0,.196,.061,.062),(.34,0,.207,.115,.103),(.385,0,.205,.157,.128),
    (.438,0,.196,.175,.141),(.49,0,.18,.158,.130),(.536,0,.167,.115,.10),
    (.554,0,.16,.062,.065),(.557,0,.16,.014,.022)],[fur,cream],
    lambda j,i:int(j<=1 and 5<=i<=15))
for side in (-1,1):
    x=side*.11
    rings(head,[(.472,x,.160,.060,.055),(.51,x,.161,.059,.050),
        (.563,side*.126,.158,.041,.031),(.606,side*.144,.151,.018,.015),
        (.624,side*.146,.147,.003,.004)],[fur])
    mesh(head,[(side*.092,.205,.52),(side*.151,.189,.521),(side*.145,.162,.598)],
        [(0,1,2),(2,1,0)],[rose])
    egg(head,(side*.072,.309,.447),(.051,.023,.044),ink,side*-.18)
    egg(head,(side*.072,.325,.448),(.041,.013,.034),jade,side*-.18)
    egg(head,(side*.070,.338,.447),(.013,.006,.028),ink)
    egg(head,(side*.077,.343,.460),(.007,.003,.006),cream)
    egg(head,(side*.033,.319,.390),(.047,.028,.033),cream)
    for j in range(2):
        cord(head,[(side*.05,.337,.393-j*.010),(side*.111,.355,.398-j*.014),
            (side*.177,.351,.409-j*.022)],[.0026,.0018,.0006],[cream],n=6)
    for j in range(2):
        cord(head,[(side*(.023+j*.032),.281-j*.011,.511),
            (side*(.030+j*.034),.302-j*.012,.492),(side*(.036+j*.036),.312-j*.014,.477)],
            [.005,.008,.002],[stripe])
egg(head,(0,.342,.405),(.020,.011,.013),rose)
rings(body,[(.320,0,.18,.107,.079),(.329,0,.18,.114,.090),(.350,0,.18,.112,.091),
    (.355,0,.18,.105,.081)],[green])
egg(body,(0,.275,.314),(.021,.006,.023),brass)
egg(body,(0,.282,.317),(.007,.002,.007),green)
pivots={head:(0,.17,.355)}
for s in (-1,1):
    for front in (False,True):
        y=.127 if front else -.195
        x=s*(.09 if front else .104)
        part=("Fore" if front else "Hind")+("Left" if s<0 else "Right")
        pivots[part]=(x,y,.276)
        rings(part,[(.024,x,y+.012,.043,.049),(.052,x,y+.002,.040,.049),
            (.099,x,y-.009,.030,.036),(.154,x,y-.014,.036,.040),
            (.208,x,y+(.006 if front else -.026),.051,.061),
            (.269,x,y,.061,.073),(.305,x,y+.012,.047,.053)],[fur,cream,stripe],
            lambda j,i:1 if j<2 else 2 if j==3 else 0)
        egg(part,(x,y+.027,.030),(.047,.061,.030),cream)
path=[]; radii=[]
for i in range(35):
    t=i/34
    path.append((-.048*math.sin(t*math.pi*1.35),-.247-.126*math.sin(t*math.pi*.98),
        .32+.24*t+.051*math.sin(t*math.pi)))
    radii.append(.040*(1-.28*t)*min(1,(1-t)*12+.07))
cord("RingTail",path,radii,[fur,stripe,cream],lambda j:2 if j>=32 else int(j%9<4),18)
pivots["RingTail"]=path[0]
for name,objs in groups.items():
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objs: obj.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
    if len(objs)>1: bpy.ops.object.join()
    obj=bpy.context.object
    obj.name=name
    bpy.context.scene.cursor.location=pivots.get(name,(0,0,0))
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
bpy.ops.wm.save_as_mainfile(filepath=str(root/"source/store_cat.blend"),compress=True)
bpy.ops.export_scene.gltf(filepath=str(root/"game/store_cat.glb"),export_format="GLB",export_yup=True)
