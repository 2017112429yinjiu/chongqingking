"""Original shop mannequin and inspector uniform; metres, facing Godot -Z."""
import bpy
import math
from pathlib import Path

root=Path(__file__).resolve().parents[1]
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
bpy.context.preferences.filepaths.save_version=0
palette={}
for name,color,rough in [("Ivory porcelain",(.89,.85,.72),.43),("Bottle green",(.048,.215,.16),.65),
                         ("Canvas collar",(.59,.49,.29),.76),("Red enamel",(.58,.105,.06),.41),
                         ("Shoe rubber",(.072,.091,.079),.69),("Uniform brass",(.62,.42,.16),.32)]:
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    node=mat.node_tree.nodes.get("Principled BSDF")
    node.inputs["Base Color"].default_value=(*color,1)
    node.inputs["Roughness"].default_value=rough
    palette[name]=mat

parts={}


def profile(name,rows,mat,n=32):
    """Rows are y, centre x/z, elliptical radius x/z, from sole to crown."""
    verts,faces,mats=parts.setdefault(name,([],[],[]))
    base=len(verts)
    for y,x,z,rx,rz in rows:
        verts.extend([(x+rx*math.cos(i*math.tau/n),-(z+rz*math.sin(i*math.tau/n)),y) for i in range(n)])
    for j in range(len(rows)-1):
        for i in range(n):
            a,b=base+j*n+i,base+j*n+(i+1)%n
            faces.append((a,a+n,b+n,b))
            mats.append(mat)
    faces.extend([tuple(range(base,base+n)),tuple(reversed(range(len(verts)-n,len(verts))))])
    mats.extend([mat,mat])


def egg(name,x,y,z,rx,ry,rz,mat):
    rows=[]
    for j in range(19):
        a=-math.pi/2+math.pi*j/18
        r=max(.001,math.cos(a))
        rows.append((y+ry*math.sin(a),x,z,r*rx,r*rz))
    profile(name,rows,mat)


skin="Ivory porcelain"
body="PorcelainBody"
gear="InspectorUniform"
profile(body,[(.61,0,.012,.09,.084),(.65,0,.016,.145,.10),(.72,0,.018,.171,.123),
              (.81,0,.012,.156,.117),(.91,0,.008,.137,.102),(1.02,0,0,.155,.109),
              (1.10,0,-.006,.174,.113),(1.16,0,0,.142,.091),(1.20,0,0,.082,.067)],skin)
egg(body,0,1.206,-.01,.071,.091,.068,skin)
profile(body,[(1.21,0,-.034,.045,.056),(1.23,0,-.034,.090,.086),
              (1.27,0,-.031,.137,.125),(1.34,0,-.028,.192,.164),
              (1.43,0,-.023,.227,.187),(1.52,0,-.015,.228,.19),
              (1.60,0,-.008,.209,.179),(1.666,0,-.008,.164,.147),
              (1.705,0,-.009,.096,.086),(1.72,0,-.009,.009,.009)],skin,48)
for s in (-1,1):
    side="Left" if s<0 else "Right"
    profile("Leg"+side,[(.045,s*.09,.01,.048,.045),(.09,s*.092,.014,.056,.052),
                  (.22,s*.092,.022,.059,.058),(.335,s*.090,.008,.064,.068),
                  (.398,s*.094,-.008,.061,.063),(.49,s*.087,.014,.073,.075),
                  (.626,s*.086,.018,.085,.086),(.717,s*.085,.012,.071,.075)],skin)
    egg("Leg"+side,s*.092,.064,-.041,.073,.064,.119,skin)
    profile("Arm"+side,[(.631,s*.214,-.080,.025,.024),(.67,s*.222,-.082,.043,.046),
                  (.735,s*.224,-.073,.044,.042),(.80,s*.228,-.051,.049,.048),
                  (.90,s*.229,.007,.056,.054),(.964,s*.214,.017,.055,.054),
                  (1.06,s*.194,.009,.064,.066),(1.119,s*.166,-.002,.067,.065),
                  (1.138,s*.149,0,.030,.038)],skin)
    egg("Arm"+side,s*.216,.653,-.087,.050,.078,.053,skin)
    egg("Arm"+side,s*.188,.664,-.119,.025,.044,.025,skin)
    egg("Shoe"+side,s*.092,.064,-.045,.076,.064,.124,"Shoe rubber")
profile(gear,[(.688,0,.013,.175,.132),(.709,0,.014,.180,.136),(.825,0,.005,.161,.126),
              (.94,0,0,.15,.112),(1.056,0,-.004,.17,.120),(1.129,0,0,.17,.116),
              (1.16,0,-.002,.13,.095),(1.173,0,-.003,.085,.08)],"Bottle green")
profile(gear,[(1.145,0,-.003,.124,.098),(1.17,0,-.006,.104,.09),(1.187,0,-.003,.076,.073)],"Canvas collar")
profile(gear,[(1.550,0,-.011,.243,.214),(1.574,0,-.011,.245,.215),
              (1.622,0,-.006,.232,.204),(1.680,0,-.002,.181,.161),
              (1.713,0,0,.098,.087),(1.728,0,0,.012,.012)],"Bottle green")
profile(gear,[(.602,0,.015,.118,.096),(.65,0,.016,.160,.122),
              (.72,0,.012,.161,.118),(.755,0,.012,.141,.103)],"Shoe rubber")
for side in (-1,1):
    egg(gear,side*.087,1.447,-.197,.029,.034,.014,"Shoe rubber")
    egg(gear,side*.091-.005,1.458,-.210,.007,.009,.004,"Ivory porcelain")
    egg(gear,side*.089,1.503,-.189,.044,.012,.015,"Bottle green")
    egg(gear,side*.217,1.40,-.008,.029,.043,.032,skin)
egg(gear,0,1.389,-.201,.032,.036,.028,skin)
egg(gear,0,1.312,-.181,.042,.008,.009,"Canvas collar")
egg(gear,0,1.562,-.17,.183,.016,.105,"Canvas collar")
egg(gear,.088,1.052,-.109,.041,.020,.008,"Uniform brass")
egg(gear,0,.804,-.121,.018,.018,.009,"Red enamel")

for name,(verts,faces,mats) in parts.items():
    side=-1 if name.endswith("Left") else 1
    origin=(side*.149,0,1.12) if name.startswith("Arm") else (side*.085,-.012,.69) if name.startswith(("Leg","Shoe")) else (0,0,0)
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(a-b for a,b in zip(v,origin)) for v in verts],[],faces)
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    obj.location=origin
    slots=list(dict.fromkeys(mats))
    for m in slots: mesh.materials.append(palette[m])
    uv=mesh.uv_layers.new(name="BodyWrap")
    for poly,mat in zip(mesh.polygons,mats):
        poly.material_index=slots.index(mat)
        poly.use_smooth=True
        coords=[verts[i] for i in poly.vertices]
        us=[.5+math.atan2(x,by)/math.tau for x,by,y in coords]
        if max(us)-min(us)>.5: us=[u+1 if u<.5 else u for u in us]
        for loop,u,(_,_,y) in zip(poly.loop_indices,us,coords):
            uv.data[loop].uv=(u,y/1.72)
bpy.ops.wm.save_as_mainfile(filepath=str(root/"source/shop_staff.blend"),compress=True)
bpy.ops.export_scene.gltf(filepath=str(root/"game/shop_staff.glb"),export_format="GLB",export_yup=True)
