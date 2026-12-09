"""Import Guillaume Bolis's Fripouille and author the shop cat's eight actions.
Run with Blender 4.3.2 in background mode. Provenance is in cat22/credits.json.
"""
import hashlib
import json
import struct
from math import cos, pi, sin, tau
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

root = Path(__file__).resolve().parents[1]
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
def local_basis(bone):
    return (rig.matrix_world @ bone.bone.matrix_local).to_quaternion()

def move(name, y, z, frame):
    b = rig.pose.bones[name]
    b.location = local_basis(b).inverted() @ Vector((0,y,z))
    b.keyframe_insert("location", frame=frame, group=name)

def turn(name, pitch, yaw, frame):
    b = rig.pose.bones[name]
    axis = local_basis(b)
    rot = Quaternion((0,0,1),yaw) @ Quaternion((1,0,0),pitch)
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
    # chest height, body pitch, front paw Y/Z offsets, hind paw Y/Z offsets
    "Launch": [(-.028,.06,-.015,0,.015,0),(-.009,-.20,-.038,.049,.046,.002),
               (-.023,-.11,-.045,.067,.043,.026)],
    "Flight": [(-.023,-.11,-.045,.067,.043,.026),(-.027,-.055,-.025,.065,-.033,.080),
               (-.026,.025,-.048,.041,-.038,.068)],
    "Reach": [(-.026,.025,-.048,.041,-.038,.068),(-.023,.13,-.065,.014,-.030,.047),
              (-.020,.10,-.045,.002,-.015,.032)],
    "Land": [(-.020,.10,-.045,.002,-.015,.032),(-.052,.13,-.028,0,-.025,.008),
             (-.015,0,0,0,0,0)]
}

def action(name, frames):
    pose = rig.pose.bones
    for b in pose:
        b.matrix_basis = Matrix.Identity(4)
    clip = bpy.data.actions.new(name)
    clip.use_fake_user = True
    rig.animation_data_create().action = clip
    for f in range(frames+1):
        t = f/frames
        wave = sin(tau*t)
        y, z, pitch = 0, -.015, 0
        if name == "Idle":
            z += .0014*wave
        elif name in ("Walk","Trot","Run"):
            running = name == "Run"
            z += (.009 if running else .0035)*cos((tau if running else 2*tau)*t)
            pitch = (.14 if running else .020)*wave
            if running: z -= .014
        else:
            keys = air_poses[name]
            k = min(int(t*2),1)
            u = (t*2-k)
            u = u*u*(3-2*u)
            z,pitch,fy,fz,hy,hz = (a+(b-a)*u for a,b in zip(keys[k], keys[k+1]))
        move("CONTROLLER",y,z,f)
        turn("pelvis",pitch,0,f)
        flex = .11*wave if name=="Run" else 0
        turn("Spine",-flex,0,f)
        turn("Neck",.13-.60*pitch+flex*.55,0,f)
        turn("Head",-.11-.18*pitch, .035*wave if name=="Idle" else 0,f)
        for i in range(1,6):
            bend = (.14 if i<=3 else -.12) if name=="Idle" else (.022 if i<=3 else .035)
            turn("tail"+str(i),bend+.026*sin(tau*t-i*.46),.045*sin(tau*t-i*.6),f)
        for fore in (True,False):
            for left in (True,False):
                index = (0 if fore else 2)+(0 if left else 1)
                if name == "Idle":
                    dy,dz = 0,0
                elif name in ("Walk","Trot","Run"):
                    offsets,plant,step,lift = {
                        "Walk": ((.23,.73,0,.5),.50,.275,.048),
                        "Trot": ((0,.5,.52,.02),.22,.306,.074),
                        "Run": ((.39,.51,.88,0),.19,.293,.108)
                    }[name]
                    dy,dz = stance_track((t+offsets[index])%1,plant,step,lift)
                else:
                    dy,dz = (fy,fz) if fore else (hy,hz)
                ctrl = ("paw_control_" if fore else "leg3_control_")+("L" if left else "R")
                move(ctrl,dy,dz,f)
                turn(ctrl, min(.23,dz*2.8) if fore else -dz*2.6,0,f)
    for fc in clip.fcurves:
        for key in fc.keyframe_points: key.interpolation='LINEAR'
    return clip

clips = [action(n, 2*length) for n,length in
         (("Idle",90),("Walk",25),("Trot",16),("Run",11),("Launch",4),("Flight",7),("Reach",7),("Land",6))]
rig.animation_data.action = clips[0]
scene.frame_start,scene.frame_end = 0,180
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
