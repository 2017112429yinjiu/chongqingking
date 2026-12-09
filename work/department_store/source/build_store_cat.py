"""Import Guillaume Bolis's Fripouille and author the shop cat's eight actions.
Run with Blender 4.3.2 in background mode. Provenance is in cat22/credits.json.
"""
import hashlib
import json
import struct
import sys
from math import cos, pi, sin, tau
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "source"))
from cat_eyelids import EYE_X, EYE_Y, EYE_Z, build_lids

credits = json.loads((root / "source/cat22/credits.json").read_text(encoding="utf-8-sig"))
donor = root / "source/cat22" / credits["original"]
raw = donor.read_bytes()
assert hashlib.sha256(raw).hexdigest() == credits["original_sha256"]
length = struct.unpack_from("<I", raw, 12)[0]
gltf = json.loads(raw[20:20+length])
data = raw[28+length:]

def read_accessor(index):
    entry = gltf["accessors"][index]
    view = gltf["bufferViews"][entry["bufferView"]]
    dtype = np.dtype({5121:"u1", 5123:"<u2", 5125:"<u4", 5126:"<f4"}[entry["componentType"]])
    width = {"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}[entry["type"]]
    return np.ndarray((entry["count"],width), dtype=dtype, buffer=data,
                      offset=view.get("byteOffset",0)+entry.get("byteOffset",0),
                      strides=(view.get("byteStride",width*dtype.itemsize),dtype.itemsize))

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
# Import the author's packed PBR material graphs unchanged.
bpy.ops.import_scene.gltf(filepath=str(donor))
materials = [bpy.data.materials[m["name"]] for m in gltf["materials"]]
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
for image, label in zip(("Image_0","Image_1","Image_2","Image_3"),
                        ("FripouilleEyes","FripouilleCoat","FripouilleSurface","FripouilleNormal")):
    bpy.data.images[image].name = label
    bpy.data.images[label].filepath_raw = "//" + label + ".png"

scene = bpy.context.scene
scene.render.fps = 60
front = np.array([.901335,0,.433122])
front /= np.linalg.norm(front)
up = np.array([0.,1.,0.])
axes = np.stack((np.cross(up,front), -front, up))
metres = .106
origin = np.array([-.254, -.35, -.134])
def in_store(point):
    return Vector((axes @ point - origin) * metres)

skin = gltf["skins"][0]
rests = [np.linalg.inv(x.reshape(4,4).T) for x in read_accessor(skin["inverseBindMatrices"])]
bones = {1:"pelvis",2:"Spine",3:"Chest",4:"Neck",5:"Head",
         7:"Shoulder_L",8:"UpperArm_L",9:"Forearm_L",10:"paw3_L",
         12:"Shoulder_R",13:"UpperArm_R",14:"Forearm_R",15:"paw3_R",
         17:"tail1",18:"tail2",19:"tail3",20:"tail4",21:"tail5",22:"tail6",
         24:"Thigh_L",25:"Shin_L",26:"Hock_L",27:"feet_L",
         29:"Thigh_R",30:"Shin_R",31:"Hock_R",32:"feet_R"}
chains = [[1,2,3,4,5],[3,7,8,9,10],[3,12,13,14,15],
          [1,17,18,19,20,21,22],[1,24,25,26,27],[1,29,30,31,32]]
arm = bpy.data.armatures.new("Fripouille")
rig = bpy.data.objects.new("ShopCatRig",arm)
scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
ctrl = arm.edit_bones.new("CONTROLLER")
ctrl.head=(0,0,.30)
ctrl.tail=(0,-.10,.30)
ctrl.use_deform=False
for i,name in bones.items():
    b=arm.edit_bones.new(name)
    b.head=in_store(rests[i][:3,3])
    if i in (10,15,27,32):
        b.tail=b.head + Vector((0,-.057,-.001))
    elif i==5:
        b.tail=b.head+Vector((0,-.115,.005))
    elif i==22:
        b.tail=b.head+Vector((0,.055,-.025))
    else:
        chain=next(c for c in chains if i in c[:-1])
        b.tail=in_store(rests[chain[chain.index(i)+1]][:3,3])
    parent=next((c[c.index(i)-1] for c in chains if i in c[1:]),None)
    b.parent=arm.edit_bones[bones[parent]] if parent else ctrl
for foot,target in (("paw3_L","paw_control_L"),("paw3_R","paw_control_R"),
                    ("feet_L","leg3_control_L"),("feet_R","leg3_control_R")):
    ankle=arm.edit_bones[foot]
    handle=arm.edit_bones.new(target)
    handle.head,handle.tail=ankle.head.copy(),ankle.tail.copy()
    handle.roll=ankle.roll
    handle.use_deform=False
for side,label in ((-1,"L"),(1,"R")):
    for name,head,tail in (
        ("Eye", (side*EYE_X,EYE_Y,EYE_Z),(side*EYE_X,EYE_Y-.021,EYE_Z)),
        ("Ear", (side*.057,-.349,.502),(side*.080,-.376,.567))):
        bone=arm.edit_bones.new(name+"_"+label)
        bone.head, bone.tail = head, tail
        bone.parent=arm.edit_bones["Head"]
bpy.ops.object.mode_set(mode='OBJECT')
for foot,target in (("paw3_L","paw_control_L"),("paw3_R","paw_control_R"),
                    ("feet_L","leg3_control_L"),("feet_R","leg3_control_R")):
    ankle=rig.pose.bones[foot]
    ik=ankle.parent.constraints.new("IK")
    ik.target,ik.subtarget,ik.chain_count=rig,target,3
    ik.use_stretch=False
    orient=ankle.constraints.new("COPY_ROTATION")
    orient.target,orient.subtarget=rig,target

# The distributed FBX conversion put coat, eyes and whiskers into three
# different binding spaces while sharing one inverse-bind table. Restore the
# neutral mesh transforms before binding; keep the original UVs and weights.
coat_offset = np.array([0.,0.,.035])
whisker_center = np.array([.891,15.27,-13.43])
def part_position(i, p):
    if i==1:
        return in_store(-p/90 + axes.T@coat_offset)
    if i==2:
        local=axes@p
        # Roots sit on the two cheek pads a little behind the nose.
        centre=np.array([-.254,-4.39,3.83])
        return Vector((centre - (local-whisker_center)*.36 - origin)*metres)
    return in_store(p)

pieces=[]
for i,source in enumerate(gltf["meshes"]):
    prim=source["primitives"][0]
    attrs=prim["attributes"]
    pos=read_accessor(attrs["POSITION"])
    faces=read_accessor(prim["indices"]).reshape(-1,3)
    mesh=bpy.data.meshes.new(("Eyes","Coat","Whiskers")[i])
    mesh.from_pydata([part_position(i,p) for p in pos],[],faces.tolist())
    mesh.update()
    obj=bpy.data.objects.new(mesh.name,mesh)
    scene.collection.objects.link(obj)
    obj.parent=rig
    mesh.materials.append(materials[prim["material"]])
    for poly in mesh.polygons: poly.use_smooth=True
    normals=read_accessor(attrs["NORMAL"])@axes.T * (1 if i==0 else -1)
    mesh.normals_split_custom_set_from_vertices(normals.tolist())
    uv=read_accessor(attrs["TEXCOORD_0"]).copy()
    uv[:,1]=1-uv[:,1]
    layer=mesh.uv_layers.new(name="Artist UV")
    layer.data.foreach_set("uv",uv[faces.flatten()].ravel())
    groups={j:obj.vertex_groups.new(name=name) for j,name in bones.items()}
    joints,weights=read_accessor(attrs["JOINTS_0"]),read_accessor(attrs["WEIGHTS_0"])
    for v,(indices,ws) in enumerate(zip(joints,weights)):
        for j,w in zip(indices,ws):
            if w: groups[j].add([v],float(w),'REPLACE')
    obj.modifiers.new("Original skin weights","ARMATURE").object=rig
    pieces.append(obj)
# Preserve all donor weights except the parts newly articulated at the skull.
for obj in pieces[:2]:
    eye = obj==pieces[0]
    controls = [obj.vertex_groups.new(name=("Eye_" if eye else "Ear_")+side) for side in ("L","R")]
    for vert in obj.data.vertices:
        x,y,z=vert.co
        if eye:
            weight=1.0
        else:
            tip=max(0,min(1,(z-.500)/.035))
            outer=max(0,min(1,(abs(x)-.021)/.032))
            rear=max(0,min(1,(y+.403)/.023))*max(0,min(1,(-.283-y)/.023))
            weight=tip*tip*(3-2*tip)*outer*rear
        if weight<=0: continue
        for group_index, value in [(g.group,g.weight) for g in vert.groups]:
            obj.vertex_groups[group_index].add([vert.index],value*(1-weight),'REPLACE')
        controls[int(x>0)].add([vert.index],weight,'REPLACE')
pieces.append(build_lids(rig,pieces[1]))

def local_basis(bone):
    return (rig.matrix_world @ bone.bone.matrix_local).to_quaternion()

def move(name, y, z, frame, x=0):
    b = rig.pose.bones[name]
    b.location = local_basis(b).inverted() @ Vector((x,y,z))
    b.keyframe_insert("location", frame=frame, group=name)

def turn(name, pitch, yaw, frame, roll=0):
    b = rig.pose.bones[name]
    axis = local_basis(b)
    rot = Quaternion((0,0,1),yaw) @ Quaternion((0,1,0),roll) @ Quaternion((1,0,0),pitch)
    b.rotation_mode = 'QUATERNION'
    b.rotation_quaternion = axis.inverted() @ rot @ axis
    b.keyframe_insert("rotation_quaternion", frame=frame, group=name)

def stance_track(phase, plant, step, lift):
    # The stance portion travels backwards linearly. The return arc lifts
    # the paw and brings it forward before the next contact.
    if phase < plant:
        return step*(phase/plant-.5), 0.0
    u = (phase-plant)/(1-plant)
    return .5*step*cos(pi*u), lift*sin(pi*u)**1.35

# Air clips do not translate the root. The authoritative character body
# supplies the ballistic path; these values describe its changing silhouette.
air_poses = {
    "Launch": [(-.035,.04,-.020,.012,-.015,.015),(-.005,-.23,-.057,.095,.082,.004),
               (-.016,-.18,-.075,.115,.115,.045)],
    "Flight": [(-.016,-.18,-.075,.115,.115,.045),(-.035,-.07,-.033,.130,-.035,.125),
               (-.026,.03,-.065,.085,-.089,.114)],
    "Reach": [(-.026,.03,-.065,.085,-.089,.114),(-.014,.16,-.104,.025,-.065,.088),
              (-.015,.12,-.086,.001,-.049,.063)],
    "Land": [(-.015,.12,-.086,.001,-.049,.063),(-.070,.16,-.060,0,-.047,.023),
             (-.019,.015,-.008,0,.009,0)]
}

# One cycle in model-space metres. Frequencies derive from stance distance,
# contact fraction and the runtime scale. A gallop has separate leading feet.
gaits = {
    "Walk": ((.23,.73,0,.50),.58,.263,.053),
    "Trot": ((0,.50,.52,.02),.20,.360,.095),
    "Run":  ((.36,.51,.86,.99),.18,.401,.126)
}

def action(name, frames):
    for bone in rig.pose.bones: bone.matrix_basis = Matrix.Identity(4)
    clip=bpy.data.actions.new(name)
    clip.use_fake_user=True
    rig.animation_data_create().action=clip
    for f in range(frames+1):
        t=f/frames
        wave=sin(tau*t)
        gallop=name=="Run"
        z,pitch,roll,bend,spine=-.022,0,0,0,0
        if name=="Idle":
            z+=.0028*wave
            roll=.010*cos(tau*t)
            spine=.016*wave
        elif name in gaits:
            beat=cos(tau*t if gallop else 2*tau*t)
            z+=(.022 if gallop else .008)*beat
            pitch=(.19 if gallop else .034)*wave
            spine=(.265 if gallop else .048)*sin(tau*t-.22)
            roll=(.022 if gallop else .048)*wave
            bend=(.024 if gallop else .05)*cos(tau*t)
            if gallop: z-=.022
        else:
            keys=air_poses[name]
            k=min(int(t*2),1)
            u=t*2-k
            u=u*u*(3-2*u)
            z,pitch,fy,fz,hy,hz=(a+(b-a)*u for a,b in zip(keys[k],keys[k+1]))
            spine=.09*sin(pi*t) if name in ("Flight","Land") else -.05*sin(pi*t)
        move("CONTROLLER",0,z,f,.005*sin(tau*t) if name in gaits else .002*wave)
        turn("pelvis",pitch,bend,f,roll)
        turn("Spine",-spine,-bend*.75,f,-roll*.28)
        turn("Chest",-.32*spine,-bend*.48,f,-roll*.45)
        turn("Neck",.092-.56*pitch+.70*spine,0,f)
        turn("Head",-.08-.24*pitch+.39*spine,.026*wave if name=="Idle" else 0,f)
        for i in range(1,7):
            base=(.21 if i<=3 else -.19) if name=="Idle" else (.025 if i<=3 else -.045)
            trail=sin(tau*t-i*.48)
            turn("tail"+str(i),base+(.062 if gallop else .034)*trail-.23*pitch,
                 (.086 if name=="Idle" else .048)*sin(tau*t-i*.64),f)
        for fore in (True,False):
            for left in (True,False):
                index=(0 if fore else 2)+(0 if left else 1)
                side="L" if left else "R"
                if name in gaits:
                    offsets,plant,step,lift=gaits[name]
                    phase=(t+offsets[index])%1
                    dy,dz=stance_track(phase,plant,step,lift)
                    toe=(.50 if fore else .62)*sin(tau*(phase-plant)/(1-plant)) if phase>plant else 0
                elif name=="Idle":
                    dy=(-.014 if left else .016) if fore else (.016 if left else -.011)
                    dz,toe=0,0
                else:
                    dy,dz=(fy,fz) if fore else (hy,hz)
                    dy+=.013*(1 if left else -1)
                    toe=dz*(4.2 if fore else 3.2)
                if fore:
                    move("Shoulder_"+side,dy*(.25 if gallop else .16),dz*.11,f)
                    turn("Shoulder_"+side,dy*.38,0,f)
                ctrl=("paw_control_" if fore else "leg3_control_")+side
                move(ctrl,dy,dz,f)
                turn(ctrl,toe,0,f)
    for fc in clip.fcurves:
        for key in fc.keyframe_points: key.interpolation='LINEAR'
    return clip

clips=[action(n,length) for n,length in
       (("Idle",210),("Walk",52),("Trot",34),("Run",28),("Launch",10),("Flight",20),("Reach",22),("Land",16))]
rig.animation_data.action = clips[0]
scene.frame_start,scene.frame_end = 0,210
scene.frame_set(0)
# Pack the editable, textured rig. Remove the unused imported scene.
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(root/"source/store_cat.blend"), compress=True)
for o in scene.objects: o.select_set(False)
for o in pieces+[rig]: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(root/"game/store_cat.glb"), export_format="GLB",
    use_selection=True, export_animation_mode='ACTIONS', export_anim_single_armature=True,
    export_force_sampling=True, export_optimize_animation_size=False,
    export_image_format='AUTO', export_yup=True)
