"""Build the department store cat in Blender 4.3.2. See cat21/credits.json."""
from pathlib import Path
from math import cos, sin, pi, tau
import hashlib
import json
import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

root = Path(__file__).resolve().parents[1]
credits = json.loads((root / "source/cat21/credits.json").read_text(encoding="utf8"))
donor = root / "source/cat21" / credits["original"]
assert hashlib.sha256(donor.read_bytes()).hexdigest() == credits["original_sha256"]
bpy.ops.wm.open_mainfile(filepath=str(donor), load_ui=False, use_scripts=False)
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
scene.render.fps = 60
rig = bpy.data.objects["Armature.001"]
coat = bpy.data.objects["sculpt.001"]
eyes = bpy.data.objects["Eye1"]
rig.name, coat.name, eyes.name = "ShopCatRig", "TabbyCoat", "Eyes"

# Offline hair particles and refractive corneas do not travel well to a game.
# The photographed coat and iris keep the author's UVs and actual short hairs.
bpy.context.view_layer.objects.active = coat
while coat.particle_systems:
    bpy.ops.object.particle_system_remove()
for obj in (coat, eyes):
    for mod in list(obj.modifiers):
        if mod.type != "ARMATURE":
            obj.modifiers.remove(mod)
    obj.animation_data_clear()
bm = bmesh.new()
bm.from_mesh(eyes.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == 1], context='FACES')
bm.to_mesh(eyes.data)
bm.free()
eyes.data.materials.pop(index=1)

def coat_material(obj, image, name, roughness, size, ginger=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    surface = tree.nodes.get("Principled BSDF")
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = image
    image.scale(size, size)
    if ginger:
        # Keep the photographed hair, mackerel markings and white bib/socks.
        # Map the luminance of the original silver coat to warm guard hairs.
        pixels = np.empty(size*size*4, dtype=np.float32)
        image.pixels.foreach_get(pixels)
        rgb = pixels.reshape(-1,4)[:,:3]
        light = np.sqrt(rgb @ np.array([.213,.715,.072],dtype=np.float32))
        levels = [0,.08,.20,.34,.47,.60,.76,1]
        colors = np.array([[.06,.045,.033],[.23,.16,.108],[.44,.32,.22],
                           [.65,.49,.34],[.79,.65,.48],[.86,.76,.64],
                           [.94,.90,.83],[.99,.97,.93]])
        for ch in range(3):
            rgb[:,ch] = np.interp(light,levels,colors[:,ch])**2.2
        image.pixels.foreach_set(pixels)
        image.update()
        image.name = "Shop tabby ginger"
    else:
        # The original bright green iris reads as a luminous dot under shop
        # lights. Keep the photographed pupil and fibres in a hazel-green iris.
        pixels = np.empty(size*size*4,dtype=np.float32)
        image.pixels.foreach_get(pixels)
        rgb = pixels.reshape(-1,4)[:,:3]
        green = (rgb[:,1]>rgb[:,0]*1.15) & (rgb[:,1]>rgb[:,2]*1.12)
        luminance = rgb[green] @ np.array([.213,.715,.072])
        rgb[green] = luminance[:,None]*np.array([.96,.87,.49])
        image.pixels.foreach_set(pixels)
        image.update()
    image.file_format = "JPEG"
    image.pack()
    tree.links.new(tex.outputs["Color"], surface.inputs["Base Color"])
    surface.inputs["Roughness"].default_value = roughness
    obj.data.materials.clear()
    obj.data.materials.append(mat)

coat_material(coat, bpy.data.images["CAT_TEX_C.002"], "Mackerel tabby short coat", .88, 2048, ginger=True)
coat_material(eyes, bpy.data.images["EyeV2_C"], "Iris under moist cornea", .22, 512)
# Shape the lid opening and globe together within the orbital rim.
for obj in (coat, eyes):
    inverse = obj.matrix_world.inverted()
    for v in obj.data.vertices:
        w = obj.matrix_world @ v.co
        distance = ((abs(w.x)-.0143)/.015)**2 + ((w.y+.235)/.017)**2 + ((w.z-.2476)/.014)**2
        if distance<1.8:
            influence = max(0,1-distance/1.8)
            w.z += influence*(-.22*(w.z-.2476)+.085*(abs(w.x)-.0143))
            v.co = inverse @ w
rig.animation_data_clear()
for a in list(bpy.data.actions):
    bpy.data.actions.remove(a)
for bone in rig.pose.bones:
    bone.matrix_basis = Matrix.Identity(4)
    # Keep the four functioning IK chains and their knee/elbow pole targets.
    for constraint in list(bone.constraints):
        if constraint.type == "IK" and not constraint.target:
            bone.constraints.remove(constraint)

# Tapered whiskers follow actual muzzle roots and the same weighted head bone.
verts, faces = [], []
for side in (-1, 1):
    for i in range(5):
        start = Vector((side*(.010+i*.0019), -.251+i*.0012, .224+i*.0017))
        for j in range(8):
            t = j/7
            p = start+Vector((side*(.035+.002*i)*t, .013*t*t-.008*t,
                              (.006+.001*i)*sin(pi*t)+(.003*i-.008)*t*t))
            rad = .00049*(1-t*.93)
            for k in range(4):
                verts.append(p+Vector((0,rad*cos(k*pi/2),rad*sin(k*pi/2))))
            if j:
                base = len(verts)-8
                for k in range(4):
                    faces.append((base+k,base+(k+1)%4,base+4+(k+1)%4,base+4+k))
mesh = bpy.data.meshes.new("Whiskers")
mesh.from_pydata(verts, [], faces)
whiskers = bpy.data.objects.new("Whiskers", mesh)
scene.collection.objects.link(whiskers)
mat = bpy.data.materials.new("Pale whisker")
mat.diffuse_color = (.56,.48,.38,1)
mesh.materials.append(mat)
whiskers.parent = rig
whiskers.matrix_world = Matrix.Identity(4)
whiskers.vertex_groups.new(name="Bone.004").add(list(range(len(verts))), 1, 'REPLACE')
whiskers.modifiers.new("Follow muzzle", "ARMATURE").object = rig

# Fit a small leathery nose to the actual front surface of the muzzle.
# Narrow lower rows form the philtrum and the broad upper wings carry the nares.
surface = BVHTree.FromPolygons([coat.matrix_world@v.co for v in coat.data.vertices],
                              [list(f.vertices) for f in coat.data.polygons])
rows = [(.2308,.0011),(.2321,.0031),(.2340,.0057),(.2359,.0076),
        (.2374,.0078),(.2383,.0061),(.2386,.0027)]
points, quads, pigment = [], [], []
for j,(z,width) in enumerate(rows):
    for i in range(17):
        s = (i-8)/8
        x = s*width
        height = z+(.00055*s*s)
        p = surface.ray_cast(Vector((x,-.31,height)),Vector((0,1,0)))[0]
        p.y -= .00035+.0017*(1-s*s)*sin(pi*j/(len(rows)-1))
        points.append(p)
        if j and i:
            v = j*17+i
            quads.append((v-18,v-17,v,v-1))
            pigment.append(int(j in (3,4) and 4<=abs(i-8.5)<=6.5))
nose_mesh = bpy.data.meshes.new("Nose leather")
nose_mesh.from_pydata(points,[],quads)
nose = bpy.data.objects.new("Nose leather",nose_mesh)
scene.collection.objects.link(nose)
for name,color in (("Rose umber",(.24,.075,.055,1)), ("Nostril",(.034,.015,.011,1))):
    leather=bpy.data.materials.new(name)
    leather.diffuse_color=color
    leather.roughness=.60
    nose_mesh.materials.append(leather)
for face,index in zip(nose_mesh.polygons,pigment):
    face.material_index=index
    face.use_smooth=True
nose.parent=rig
nose.matrix_world=Matrix.Identity(4)
nose.vertex_groups.new(name="Bone.004").add(list(range(len(points))),1,'REPLACE')
nose.modifiers.new("Follow muzzle","ARMATURE").object=rig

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
             (-.018,0,0,0,0,0)]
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
        y, z, pitch = 0, -.018, 0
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
        turn("Bone.001",-flex,0,f)
        turn("Bone.002",.13-.60*pitch+flex*.55,0,f)
        turn("Bone.004",-.11-.18*pitch, .035*wave if name=="Idle" else 0,f)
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
                        "Walk": ((.23,.73,0,.5),.50,.150,.025),
                        "Trot": ((0,.5,.52,.02),.22,.165,.039),
                        "Run": ((.39,.51,.88,0),.19,.158,.061)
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
# Pack the editable, textured rig. Remove unreferenced donor particle caches.
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(root/"source/store_cat.blend"), compress=True)
for o in scene.objects: o.select_set(False)
for o in (coat, eyes, whiskers, nose, rig): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(root/"game/store_cat.glb"), export_format="GLB",
    use_selection=True, export_animation_mode='ACTIONS', export_anim_single_armature=True,
    export_force_sampling=True, export_optimize_animation_size=False,
    export_image_format='JPEG', export_jpeg_quality=92, export_yup=True)
