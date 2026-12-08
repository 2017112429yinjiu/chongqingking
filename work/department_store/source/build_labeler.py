"""Handheld shop label dispenser. Blender units are metres, +Y points forward."""
import math
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0


def enamel(name, rgb, metallic=0, rough=.38):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*rgb, 1)
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*rgb, 1)
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Metallic"].default_value = metallic
    return material


red = enamel("Vermilion baked enamel", (.48,.046,.022), .28)
jade = enamel("Bottle-green moulding", (.021,.067,.053))
gold = enamel("Brushed brass", (.59,.34,.10), .65)
ink = enamel("Ink pad rubber", (.027,.031,.027), rough=.82)
paper = enamel("Warm ticket stock", (.93,.81,.57), rough=.78)


def finish(obj, name, material, radius):
    obj.name = name
    obj.data.materials.append(material)
    mod = obj.modifiers.new("Rolled edge", "BEVEL")
    mod.width = radius
    mod.segments = 3
    obj.modifiers.new("Face normals", "WEIGHTED_NORMAL")


def profile(name, points, width, material, radius=.003, x=0):
    n = len(points)
    vertices = [(x+s*width/2,y,z) for s in (-1,1) for y,z in points]
    faces = [tuple(reversed(range(n))),tuple(range(n,n*2))]
    faces += [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices,[],faces)
    mesh.update()
    obj = bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    finish(obj,name,material,radius)


def wheel(name, x, y, z, radius, width, material):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=radius,depth=width,
        location=(x,y,z),rotation=(0,math.pi/2,0))
    finish(bpy.context.object,name,material,.0012)


profile("Cast dispenser chassis",[(-.14,-.028),(.103,-.033),(.176,-.018),(.184,.008),
    (.157,.045),(.09,.064),(-.067,.058),(-.12,.035),(-.15,.005)],.094,jade,.009)
profile("Curved upper shell",[(-.134,.004),(-.104,-.010),(.119,.005),(.17,.023),
    (.159,.042),(.091,.071),(.024,.080),(-.068,.068),(-.119,.049)],.104,red,.007)
profile("Hand grip",[(-.114,-.018),(-.071,-.024),(-.036,-.117),(-.048,-.15),
    (-.083,-.152),(-.104,-.128),(-.123,-.054)],.059,jade,.009)
profile("Squeeze lever",[(-.040,-.03),(.019,-.03),(.026,-.049),(-.025,-.12),
    (-.049,-.127),(-.054,-.113),(-.021,-.054)],.041,gold,.005)
wheel("Paper roll",0,-.065,.070,.073,.089,paper)
for sign in (-1,1):
    wheel("Reel flange",sign*.047,-.065,.070,.067,.006,jade)
    wheel("Spool label",sign*.051,-.065,.070,.051,.003,paper)
    wheel("Brass retaining nut",sign*.054,-.065,.070,.014,.006,gold)
    for j in range(5):
        angle = j*math.tau/5
        wheel("Reel window",sign*.053,-.065+.035*math.cos(angle),.070+.035*math.sin(angle),.008,.003,jade)
    profile("Enamel side inlay",[(.012,.037),(.113,.028),(.136,.034),(.090,.048),(.019,.053)],
        .002,gold,.001,sign*.053)
wheel("Feed roller",0,.160,.004,.019,.102,ink)
profile("Emerging price ticket",[(.145,.018),(.181,.013),(.213,.004),(.231,-.012),
    (.231,-.014),(.211,.002),(.181,.011),(.145,.016)],.065,paper,.0004)
for j in range(4):
    y=.185+j*.005
    z=.013-(y-.181)*.28
    profile("Printed ticket bars",[(y,z),(y+.0017,z-.00045),(y+.0017,z+.0003),(y,z+.00075)],
        .042,ink,.0001)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/"source/labeler.blend"),compress=True)
bpy.ops.export_scene.gltf(filepath=str(ROOT/"game/labeler.glb"),export_apply=True)
