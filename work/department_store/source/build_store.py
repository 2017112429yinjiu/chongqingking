"""Build the editable store and its matching Godot geometry in metres.

Design coordinates are (east, height, south), matching Godot. Each named
fixture is independently editable; the stairs have separate walk surfaces.
Run with Blender 4.3.2 --background --factory-startup --python this_file.
"""
import json
import hashlib
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT / "source"))
from build_traces import furnish
from large_fixtures import build as build_large_fixtures
from tea_service import build as build_tea_service
from paired_layout import new_pool, register
from floor_stock import build as build_floor_stock
from disguise_stock import build as build_disguises, shelf_bay
from upper_market import furnish as build_market
from shop_rooms import furnish as build_rooms
from store_surfaces import tiled_surface,tile_tone,prints,PITCH,cooler,folded_carton
from counter_goods import folded_paper,bench

GAME = ROOT / "game"
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
parts, materials, collisions = {}, {}, []
layout_pools = {}
floor_stock = new_pool()
hide_bays = []
group = label = ""


def vector(point):
    x, height, z = point
    return (x, -z, height)


TEXTURES = ROOT / "source/finishes"
# Metres per repeat. World-aligned face UVs keep the finish continuous
# where separately editable floor slabs and window bays meet.
REPEAT = {"floor":.83, "plaster":2.8, "stone":1.65, "street":2.8,
          "wood":1.25, "dado":.9, "ivory_tile":.9, "bank":3.1, "weave":.135}


def finish(name, color, rough=.65, metal=0, alpha=1.0, relief=.4):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (*color, alpha)
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Alpha"].default_value = alpha
    for channel, socket in (("color","Base Color"),("rough","Roughness"),("normal","Normal")):
        prefix = "dado" if name=="ivory_tile" and channel!="color" else name
        path = TEXTURES / f"{prefix}_{channel}.jpg"
        if not path.is_file():
            if name in REPEAT or (name in ("biscuit","tea_tin") and channel=="color"):
                raise FileNotFoundError(path)
            continue
        image = bpy.data.images.load(str(path),check_existing=True)
        image.colorspace_settings.name = "sRGB" if channel=="color" else "Non-Color"
        tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image = image
        tex.location = (-570,{"color":290,"rough":0,"normal":-280}[channel])
        output = tex.outputs["Color"]
        if channel=="normal":
            normal = mat.node_tree.nodes.new("ShaderNodeNormalMap")
            normal.inputs["Strength"].default_value = relief
            normal.location = (-275,-235)
            mat.node_tree.links.new(output,normal.inputs["Color"])
            output = normal.outputs["Normal"]
        mat.node_tree.links.new(output,shader.inputs[socket])
    if name=="light":
        shader.inputs["Emission Color"].default_value=(.92,.975,1,1)
        shader.inputs["Emission Strength"].default_value=3.4
    materials[name] = mat


for name,rgb,rough,metal in (
        ("plaster",(.63,.55,.40),.84,0), ("stone",(.34,.32,.27),.71,0),
        ("floor",(.38,.34,.28),.36,0), ("dado",(.17,.25,.17),.26,0),
        ("ivory_tile",(.63,.60,.48),.26,0), ("wood",(.18,.067,.025),.34,0),
        ("frame",(.052,.106,.077),.36,.28), ("wares",(.83,.78,.65),.23,.09),
        ("crate",(.031,.128,.34),.42,0), ("carton",(.38,.245,.135),.86,0),
        ("roof",(.19,.21,.20),.88,0), ("street",(.21,.21,.21),.83,0),
        ("bank",(.14,.15,.10),.92,0), ("weave",(.44,.26,.12),.60,0),
        ("light",(.94,.96,1),.22,.05), ("tinplate",(.57,.61,.59),.24,.85),
        ("flask_red",(.43,.039,.025),.24,.32), ("ink_blue",(.019,.075,.15),.28,.22),
        ("tape",(.46,.32,.16),.44,0), ("brass",(.48,.28,.075),.32,.71),
        ("biscuit",(.47,.12,.046),.34,.27), ("tea_tin",(.05,.19,.09),.35,.26)):
    finish(name,rgb,rough,metal,relief={"floor":.19,"wood":.24,"plaster":.29,"dado":.62,"ivory_tile":.62}.get(name,.46))
finish("glass", (.79,.88,.85),rough=.11,alpha=.075)
for name in ("worn_tile","rubbed_edge","soap","match","cake"):
    finish(name,(.54,.37,.21),rough=.43 if name=="rubbed_edge" else .70,relief=.62)
finish("leaf",(.12,.23,.105),rough=.68)
finish("terracotta",(.34,.115,.051),rough=.77)
for name in ("bolt_indigo","bolt_madder","bolt_jade","bolt_ochre"):
    if not (TEXTURES/f"{name}_color.jpg").exists():
        raise FileNotFoundError("Generate the cloth bolt finishes before building")
    finish(name,(.45,.39,.29),rough=.93)
    REPEAT[name]=.42
finish("radio trim",(.36,.27,.15),rough=.44)
finish("radio bezel",(.023,.024,.021),rough=.43)
finish("tube glass",(.12,.185,.159),rough=.19,metal=.22)
finish("stove glaze",(.16,.26,.23),rough=.43)
finish("book_jackets",(.82,.75,.58),rough=.86)
finish("market_print",(.82,.75,.58),rough=.83)
finish("shop_prints",(.82,.75,.58),rough=.87)
finish("tile joint",(.23,.218,.184),rough=.90)
finish("wall scuffs",(.34,.30,.24),rough=.90)
scuff=materials["wall scuffs"]
scuff.surface_render_method="BLENDED"
scuff_tex=scuff.node_tree.nodes.new("ShaderNodeTexImage")
scuff_tex.image=bpy.data.images.load(str(TEXTURES/"wall_scuffs.png"),check_existing=True)
for out,sock in [("Color","Base Color"),("Alpha","Alpha")]:
    scuff.node_tree.links.new(scuff_tex.outputs[out],scuff.node_tree.nodes.get("Principled BSDF").inputs[sock])
tile=materials["floor"].copy()
tile.name="terrazzo"
materials["terrazzo"]=tile
tree=tile.node_tree
shader=tree.nodes.get("Principled BSDF")
grain=shader.inputs["Base Color"].links[0].from_socket
attribute=tree.nodes.new("ShaderNodeVertexColor")
attribute.layer_name="KilnTone"
mix=tree.nodes.new("ShaderNodeMixRGB")
mix.blend_type="MULTIPLY"
mix.inputs[0].default_value=1
tree.links.new(grain,mix.inputs[1])
tree.links.new(attribute.outputs["Color"],mix.inputs[2])
tree.links.new(mix.outputs[0],shader.inputs["Base Color"])
finish("public_signs",(.80,.74,.59),rough=.82)
finish("kettle copper",(.50,.234,.083),rough=.31,metal=.70)
finish("bamboo",(.43,.285,.125),rough=.57)
finish("pastry",(.67,.40,.17),rough=.88)
finish("counter_print",(.82,.76,.65),rough=.9)
finish("tea_paper_plain",(.77,.69,.52),rough=.95)
for name,tone in [("honey crust",(.55,.243,.054)),("toasted rim",(.39,.133,.029)),
                  ("sesame",(.88,.70,.40)),("mung cake",(.47,.51,.235)),("mung crest",(.35,.41,.154)),
                  ("locker sage",(.247,.337,.261)),("locker teal",(.106,.219,.192))]:
    finish(name,tone,rough=.76 if not name.startswith("locker") else .51)
for name in ("tea_paper_red","tea_paper_green"):
    if not (TEXTURES/f"{name}_color.jpg").is_file():
        raise FileNotFoundError(TEXTURES/f"{name}_color.jpg")
    finish(name,(.77,.67,.49),rough=.87)
finish("locker paint",(.18,.31,.25),rough=.53,metal=.25)
finish("rack enamel",(.50,.19,.075),rough=.50,metal=.26)
finish("dishcloth",(.53,.46,.30),rough=.98)
finish("cloth stripe",(.27,.085,.063),rough=.93)
# The opaque pages and leaves and the translucent floor marks share one atlas.
trace_atlas=bpy.data.images.load(str(TEXTURES/"use_traces.png"),check_existing=True)
for name,rough,transparent in [("ground traces",.91,True),("spilled water",.29,True),("printed scraps",.86,False)]:
    finish(name,(.5,.5,.5),rough)
    mat=materials[name]
    tree=mat.node_tree
    shader=tree.nodes.get("Principled BSDF")
    tex=tree.nodes.new("ShaderNodeTexImage")
    tex.image=trace_atlas
    tree.links.new(tex.outputs["Color"],shader.inputs["Base Color"])
    if transparent:
        tree.links.new(tex.outputs["Alpha"],shader.inputs["Alpha"])
        mat.surface_render_method="BLENDED"
        if name=="ground traces":
            # glTF supports a base alpha factor multiplied by the texture alpha.
            for variant,strength in [("fading tread",.67),("last tread",.35)]:
                faded=mat.copy()
                faded.name=variant
                nodes=faded.node_tree.nodes
                mult=nodes.new("ShaderNodeMath")
                mult.operation="MULTIPLY"
                mult.inputs[1].default_value=strength
                faded.node_tree.links.new(nodes[tex.name].outputs["Alpha"],mult.inputs[0])
                faded.node_tree.links.new(mult.outputs[0],nodes[shader.name].inputs["Alpha"])
                materials[variant]=faded


def section(name):
    global group
    group = name
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)


def item(name):
    global label
    label = name


def movable(pool, x, y, z, alt_slots=(), half_turn=False):
    group_data = layout_pools.setdefault(pool,{"members":[],"slots":[],"half_turn":half_turn})
    group_data["members"].append({"name":label,"home":[x,y,z]})
    group_data["slots"].append([x,y,z])
    group_data["slots"].extend(alt_slots)


def mesh(points, faces, mat, uvs=None):
    chunk = parts.setdefault((group, label), ([], [], [], []))
    offset = len(chunk[0])
    chunk[0].extend(vector(p) for p in points)
    chunk[1].extend(tuple(i + offset for i in face) for face in faces)
    chunk[2].extend([mat] * len(faces))
    chunk[3].extend(uvs if uvs else [None]*len(faces))


CUBE = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1),
        (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]


def hit(x, y, z, w, h, d, rot=0):
    collisions.append([label, *[round(v, 5) for v in (x, y, z, w, h, d, rot)]])


def box(x, y, z, w, h, d, mat="plaster", solid=False):
    # y is the bottom, so floors, fixtures and props share a support datum.
    corners = [(x + i*w/2, y + j*h, z + k*d/2)
               for j in (0, 1) for i, k in ((-1,-1),(1,-1),(1,1),(-1,1))]
    mesh(corners, CUBE, mat)
    if solid:
        hit(x, y+h/2, z, w, h, d)


def turned(x, y, z, rings, mat, segments=20, caps=True):
    pts = [(x+r*math.cos(i*math.tau/segments), y+h, z+r*math.sin(i*math.tau/segments))
           for h, r in rings for i in range(segments)]
    faces = [tuple(range(segments))] if caps else []
    for j in range(len(rings)-1):
        for i in range(segments):
            a = j*segments+i
            b = j*segments+(i+1)%segments
            faces.append((b, a, a+segments, b+segments))
    if caps:
        faces.append(tuple(reversed(range(len(pts)-segments, len(pts)))))
    wrapper = None
    if mat in ("biscuit","tea_tin"):
        heights=[p[0] for p in rings]
        height=max(heights)-min(heights)
        wrapper=[[(0,.02)]*segments]
        for lo,hi in zip(heights,heights[1:]):
            v0,v1=(lo-min(heights))/height,(hi-min(heights))/height
            for i in range(segments):
                u0,u1=1-i/segments,1-(i+1)/segments
                wrapper.append([(u1,v0),(u0,v0),(u0,v1),(u1,v1)])
        wrapper.append([(0,.98)]*segments)
    mesh(pts, faces, mat, wrapper)


def rod(a, b, radius, mat, segments=8):
    a, b = Vector(a), Vector(b)
    axis = (b-a).normalized()
    u = axis.cross(Vector((1,0,0)) if abs(axis.x)<.8 else Vector((0,1,0))).normalized()
    v = axis.cross(u)
    pts = [p+radius*(u*math.cos(i*math.tau/segments)+v*math.sin(i*math.tau/segments))
           for p in (a,b) for i in range(segments)]
    faces = [(i,(i+1)%segments,(i+1)%segments+segments,i+segments) for i in range(segments)]
    faces.extend([tuple(reversed(range(segments))), tuple(range(segments,2*segments))])
    mesh(pts, faces, mat)


def rail(a, b, guard=True):
    x1,y1,z1 = a
    x2,y2,z2 = b
    length = math.hypot(x2-x1,z2-z1)
    count = math.ceil(length/.28)
    for i in range(count+1):
        t = i/count
        x,y,z = x1+(x2-x1)*t,y1+(y2-y1)*t,z1+(z2-z1)*t
        rod((x,y,z),(x,y+1.01,z),.022 if i%5 else .04,"frame")
    for h,r,mat in ((.16,.025,"frame"),(1.03,.057,"wood")):
        rod((x1,y1+h,z1),(x2,y2+h,z2),r,mat)
    if guard and y1==y2:
        hit((x1+x2)/2,y1+.52,(z1+z2)/2,max(.10,abs(x2-x1)),1.04,max(.10,abs(z2-z1)))


def slab(x0,x1,z0,z1,top,thick,mat):
    if mat=="floor":
        corners=[(xx,yy,zz) for yy in (top-thick,top) for xx,zz in [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]]
        mesh(corners,[f for i,f in enumerate(CUBE) if i!=1],mat)
        tiled_surface(mesh,x0,x1,z0,z1,top)
        hit((x0+x1)/2,top-thick/2,(z0+z1)/2,x1-x0,thick,z1-z0)
        return
    box((x0+x1)/2,top-thick,(z0+z1)/2,x1-x0,thick,z1-z0,mat,True)


def cut_wall_x(x, spans, y=0, top=3.94):
    for za,zb in spans:
        z=(za+zb)/2
        box(x,y+1.06,z,.22,top-1.06,zb-za,"plaster")
        box(x,y,z,.232,1.06,zb-za,"worn_tile")
        hit(x,y+top/2,z,.22,top,zb-za)


def stairs(cx, name, floor=0):
    item(name)
    # Twelve 175 mm risers per flight, split by a full-width return landing.
    w = 2.25
    for lane,start_z,sign,base in ((cx-w/2,-3,-1,floor),(cx+w/2,-7.2,1,floor+2.1)):
        for i in range(12):
            top = base+(i+1)*.175
            z = start_z+sign*(i+.5)*.35
            box(lane,top-.33,z,w,.33,.35,"stone")
            box(lane,top-.024,z-sign*.147,w,.025,.035,"frame")
        # The ramp surface follows the pitch line; the foot and landing meet
        # flush. A rotated thin box gives the physics body a continuous tread.
        dy,dz = 2.1,sign*4.2
        angle = -math.atan(dy/dz)
        thick = .23
        hit(lane,base+dy/2-thick/2*math.cos(angle),
            start_z+dz/2-thick/2*math.sin(angle),w,thick,math.hypot(dy,dz),angle)
        for side in (-1,1):
            edge = lane+side*(w/2-.045)
            rail((edge,base,start_z),(edge,base+dy,start_z+dz),False)
            hit(edge,base+dy/2+.48,start_z+dz/2,.10,.94*math.cos(angle),
                math.hypot(dy,dz),angle)
    landing=floor+2.1
    top=floor+4.2
    slab(cx-w,cx+w,-8.8,-7.2,landing,.22,"stone")
    rail((cx-w,landing,-8.72),(cx+w,landing,-8.72))
    for edge in (cx-w,cx+w):
        rail((edge,top,-8.8),(edge,top,-3))
        rail((edge,landing,-8.7),(edge,landing,-7.2))
    rail((cx-w,top,-8.8),(cx+w,top,-8.8))
    if floor: rail((cx-w,top,-3),(cx,top,-3))


section("01 Structure and stairs")
item("Ground floor")
slab(-32,32,-12,12,0,.32,"floor")
cuts = [(-27.25,-22.75,-8.8,-3),(21.75,26.25,-8.8,-3),(-20,10,2,12)]
xs = sorted({-32,32,*[n for c in cuts for n in c[:2]]})
zs = sorted({-12,12,*[n for c in cuts for n in c[2:]]})
for name,level,holes in [("Upper slab with atrium and stair wells",4.2,cuts),("Third floor with stair wells",8.4,cuts[:2])]:
    item(name)
    for x0,x1 in zip(xs,xs[1:]):
        for z0,z1 in zip(zs,zs[1:]):
            if not any(a < (x0+x1)/2 < b and c < (z0+z1)/2 < d for a,b,c,d in holes):
                slab(x0,x1,z0,z1,level,.26,"floor")
stairs(-25,"Main return stair")
stairs(24,"Service return stair")
stairs(-25,"Main stair to third floor",4.2)
stairs(24,"Service stair to third floor",4.2)
item("Gallery balustrade")
rail((-20,4.2,2),(10,4.2,2))
rail((-20,4.2,2),(-20,4.2,11.96))
rail((10,4.2,2),(10,4.2,11.96))
item("Column grid and gallery beams")
for x in (-16,-8,0,8):
    for z in (1.78,-9.7):
        box(x,0,z,.50,12.6,.50,"plaster",True)
        box(x,0,z,.515,1.05,.515,"dado")
        box(x,4.2,z,.515,1.05,.515,"dado")
        box(x,8.4,z,.515,1.05,.515,"dado")
for x in range(-28,32,8):
    box(x,7.96,0,.28,.19,23.85)
    box(x,12.16,0,.28,.44,23.85)
box(-5,3.59,1.78,30,.36,.46)


section("02 Facades and closed street doors")


def facade_bay(x,z,h,axis,door=None,blind=False):
    def piece(offset,y,w,height,thick,mat):
        if axis=="x":
            box(x+offset,h+y,z,w,height,thick,mat)
        else:
            box(x,h+y,z+offset,thick,height,w,mat)
    # Full-height collision also covers glass, the shutter and both door leaves.
    hit(x,h+2.1,z,4 if axis=="x" else .24,4.2,.24 if axis=="x" else 4)
    piece(0,3.55,4,.65,.31,"plaster")
    piece(-1.89,0,.22,3.55,.31,"plaster")
    piece(1.89,0,.22,3.55,.31,"plaster")
    if blind:
        piece(0,1.05,3.58,2.50,.22,"plaster")
        piece(0,0,3.58,1.05,.24,"worn_tile")
    elif door=="shutter":
        piece(0,0,3.59,3.55,.12,"roof")
        for i in range(17):
            piece(0,.12+i*.2,3.58,.032,.17,"frame")
        piece(0,.07,3.57,.12,.2,"frame")
    else:
        sill = .68 if door else .92
        piece(0,0,3.58,sill,.19,"dado" if not door else "frame")
        piece(0,sill,3.58,3.55-sill,.042,"glass")
        for off in (-1.77,0,1.77) if door else (-1.77,-.6,.6,1.77):
            piece(off,sill,.064,3.55-sill,.13,"frame")
        for y in (sill,2.73,3.49):
            piece(0,y,3.56,.056,.14,"frame")
        if door:
            for off in (-.16,.16):
                piece(off,1.08,.04,.38,.25,"wood")


for level in (0,4.2,8.4):
    for z,face in ((12,"Low street"),(-12,"High street")):
        item(face + {0:" ground",4.2:" upper",8.4:" third"}[level])
        for x in range(-30,32,4):
            door = "shutter" if (level,z,x)==(0,12,-22) else None
            if (level,z,x) in ((0,12,26),(4.2,-12,-26)):
                door="double"
            blind = (z==-12 and not level and x%12!=2) or (
                z==12 and ((level and x in (-18,-6,-2,18,30)) or
                           (not level and x in (-30,14,18,30))))
            facade_bay(x,z,level,"x",door,blind=blind)
    for x in (-32,32):
        item(("West" if x<0 else "East")+" end "+str(level))
        for z in range(-10,12,4):
            facade_bay(x,z,level,"z",blind=(x==32 and z in (-6,2)))
item("Low street upper")
# The east gallery terminates mid-pane. Seat its rail in a full height
# mullion between the concrete sill and lintel.
box(10,5.12,12,.10,2.63,.18,"frame")
item("Low street canopy and entrance letters")
box(-22,3.46,13.12,9,.22,2.55,"stone")
for x in (-25.6,-18.4):
    rod((x,3.61,14.27),(x,4.49,12.05),.045,"frame")
box(-17,6.74,12.23,18,1.45,.23,"frame")
for y in (6.80,8.09):
    box(-17,y,12.353,17.88,.028,.023,"brass")
for end in (-26.1,-7.9):
    box(end,6.66,12.26,.26,1.6,.37,"frame")
item("High street porch and loading lintel")
box(-26,7.33,-12.85,6.2,.18,1.8,"stone")
for xx in (-28.3,-23.7):
    rod((xx,7.44,-13.55),(xx,8.18,-12.05),.04,"frame")
box(26,3.6,12.35,4.75,.23,.75,"stone")
for xx in (-31.9,31.9):
    box(xx,0,12.06,.53,12.67,.47,"stone")
box(0,8.18,12.10,64.12,.25,.42,"plaster")

section("03 Roof exterior only")
item("Flat roof and parapets")
slab(-32.14,32.14,-12.14,12.14,12.82,.22,"roof")
for z in (-12,12):
    box(0,12.82,z,64,.51,.22,"plaster")
for x in (-32,32):
    box(x,12.82,0,.22,.51,24,"plaster")


section("04 Day goods and duty window")
item("Duty booth walls and observation window")
# Both facade centre lines are shared endpoints. The passage between the
# window runs stays 0.90 m wide; fixed jambs close the ends at the walls.
booth_x = -24.8
return_x = booth_x + .09
return_face = 5.1 + .09
street_wall = 12.0
head = 2.7
soffit = 4.2 - .26
box((-32 + return_x)/2,0,5.1,return_x+32,soffit,.18,"plaster",True)
for za,zb in ((return_face,5.37),(11.73,street_wall)):
    box(booth_x,0,(za+zb)/2,.18,.98,zb-za,"dado",True)
    box(booth_x,.98,(za+zb)/2,.18,head-.98,zb-za,"plaster",True)
for za,zb in ((5.37,7.825),(8.725,11.73)):
    z = (za + zb)/2
    span = zb - za
    box(booth_x,0,z,.18,.98,span,"dado",True)
    box(booth_x,.98,z,.055,head-.98,span,"glass",True)
    for y in (.96,head-.065):
        box(booth_x,y,z,.13,.065,span,"frame")
    for jamb in (za+.035,zb-.035):
        box(booth_x,.98,jamb,.13,head-.98,.07,"frame")
box(booth_x,head,(return_face+street_wall)/2,.18,soffit-head,street_wall-return_face,"plaster",True)
item("Duty desk and key board")
box(-28,0,6.35,2.45,.79,1.04,"wood",True)
box(-28,1.05,5.24,1.45,.88,.09,"wood")
for x in (-28.50,-28.25,-28,-27.75,-27.5):
    for y in (1.27,1.57):
        rod((x,y,5.31),(x,y+.11,5.31),.025,"brass")


def table(x,y,z,w,d,h,mat="wood"):
    box(x,y+h-.10,z,w,.10,d,mat)
    for dx in (-1,1):
        for dz in (-1,1):
            box(x+dx*(w/2-.09),y,z+dz*(d/2-.09),.11,h-.10,.11,mat)
    hit(x,y+h/2,z,w,h,d)


def basket(x,y,z):
    box(x,y,z,.70,.07,.45,"crate")
    for off in (-.21,.21):
        for h in (.06,.19,.31):
            box(x,y+h,z+off,.70,.045,.045,"crate")
        for i in range(6):
            box(x-.32+i*.128,y+.05,z+off,.032,.28,.042,"crate")
    for off in (-.33,.33):
        box(x+off,y+.05,z,.045,.27,.42,"crate")


def enamel_basin(x,y,z):
    turned(x,y,z,[(0,.19),(.045,.20),(.17,.32),(.193,.33),(.188,.306),(.045,.164)],"wares",32)
    turned(x,y+.181,z,[(0,.323),(.009,.335),(.016,.332),(.014,.307)],"ink_blue",32,caps=False)


def canister(x,y,z,kind):
    turned(x,y,z,[(0,.215),(.022,.22)],"tinplate",32)
    turned(x,y+.02,z,[(0,.216),(.248,.216)],kind,32)
    turned(x,y+.265,z,[(0,.223),(.024,.225),(.034,.214)],"brass",32)


def printed_pack(x,y,z,w,h,d,kind):
    points=[(x+i*w/2,y+j*h,z+k*d/2) for j in (0,1)
            for i,k in ((-1,-1),(1,-1),(1,1),(-1,1))]
    for i,face in enumerate(CUBE):
        printed=i in (1,2,4)
        mapping=[(1,0),(1,1),(0,1),(0,0)] if i!=1 else [(0,1),(0,0),(1,0),(1,1)]
        mesh([points[v] for v in face],[(0,1,2,3)],kind if printed else "tape",
             [mapping] if printed else None)


def enamel_mug(x,y,z):
    turned(x,y,z,[(0,.084),(.022,.091),(.175,.099),(.186,.101),(.185,.087),(.035,.069)],"wares",20)
    turned(x,y+.177,z,[(0,.10),(.009,.103),(.012,.091)],"ink_blue",20,caps=False)
    path=[(x+.088,y+.14,z),(x+.147,y+.143,z),(x+.158,y+.105,z),
          (x+.145,y+.059,z),(x+.088,y+.061,z)]
    for a,b in zip(path,path[1:]):
        rod(a,b,.012,"wares",10)


def cabinet_lot(x,z,kind):
    y=.325
    if kind in (0,4,6):
        for dx in (-.32,0,.32):
            for dz in (-.22,.20):
                for level in range(2+int(dx==0 or kind==6)):
                    printed_pack(x+dx,y+level*.135,z+dz,.294,.135,.32,
                                 {0:"soap",4:"cake",6:"match"}[kind])
    elif kind in (1,5):
        for dx in (-.28,.28):
            for dz in (-.23,.23):
                canister(x+dx,y,z+dz,"biscuit" if kind==1 else "tea_tin")
    elif kind==2:
        for dx in (-.31,.02,.33):
            for dz in (-.23,.09,.34):
                enamel_mug(x+dx,y,z+dz)
    else:
        for dx in (-.29,.29):
            for level in range(5):
                turned(x+dx,y+.037*level,z,[(0,.12),(.035,.17),(.075,.245),(.084,.24),
                       (.08,.225),(.032,.112)],"wares",24)
                turned(x+dx,y+.037*level+.075,z,[(0,.245),(.007,.246),(.009,.229)],"ink_blue",24,caps=False)
            # A small five-petal underglaze motif in the well of the top dish.
            for petal in range(5):
                angle=math.tau*petal/5
                turned(x+dx+.032*math.cos(angle),y+.181,z+.032*math.sin(angle),
                       [(0,.014),(.0015,.017)],"flask_red",12)


def counter(x,z,index):
    item("Display counter %02d" % index)
    box(x,0,z,4.05,.23,1.15,"wood",True)
    corners=[(x+dx*2,h,z+dz*.55) for h in (.23,.94)
             for dx,dz in ((-1,-1),(1,-1),(1,1),(-1,1))]
    mesh(corners,CUBE[1:],"glass")
    hit(x,.55,z,4,.65,1.1)
    hit(x,.914,z,4.04,.052,1.10)
    for dx in (-1.94,0,1.94):
        for dz in (-.53,.53):
            box(x+dx,.22,z+dz,.065,.67,.065,"wood")
    for dz in (-.54,.54):
        box(x,.86,z+dz,4.04,.08,.065,"rubbed_edge")
    for dx in (-1.98,1.98):
        box(x+dx,.86,z,.07,.08,1.05,"rubbed_edge")
        for dz in (-.54,.54):
            box(x+dx,.865,z+dz,.083,.07,.074,"brass")
    box(x,.28,z,3.9,.045,1.03,"wood")
    for n in range(4):
        item("Display %02d stock %02d" % (index,n))
        xx=x-1.41+n*.94
        movable("counter_tops_%02d"%index,xx,.94,z,half_turn=True)
        if index%3==0:
            basket(xx,.94,z)
            if n==1:
                basket(xx,1.275,z)
        elif index%3==1:
            enamel_basin(xx,.94,z)
        else:
            canister(xx,.94,z,"biscuit" if n!=1 else "tea_tin")
        if n==3: continue
        item("Cabinet tray %02d %02d" % (index,n))
        xx=x-1.25+n*1.2
        movable("inside_counters",xx,.325,z,half_turn=True)
        cabinet_lot(xx,z,(index*3+n)%7)


for i,(x,z) in enumerate([(x,z) for z in (4.4,8.5) for x in (-15,-8,-1,6)]):
    counter(x,z,i)
for x,form in [(-14,"crate"),(-5,"tin"),(4,"basin")]:
    item("Wall shelves "+str(x))
    for h in (.18,.83,1.47,2.12):
        box(x,h,-10.95,5.8,.10,.80,"wood",True)
    for dx in (-2.82,2.82):
        box(x+dx,0,-10.95,.12,2.36,.80,"wood",True)
    hide_bays.append(shelf_bay("Wall "+str(x),form,0,.28,-10.95,[x-1.15,x-.20,x+.86],1))
    for dx in (-2,-1,0,1,2):
        for h in (.28,.93,1.57):
            if (h==.28 and dx<2) or (h==.93 and dx in (0,1)) or (h==1.57 and dx==-1):
                continue
            if dx%2:
                canister(x+dx,h,-10.94,"tea_tin" if h==.93 else "biscuit")
                hit(x+dx,h+.15,-10.94,.45,.30,.45)
            else:
                folded_carton(mesh,box,x+dx,h,-10.94,.44,.35,.46)
                hit(x+dx,h+.175,-10.94,.44,.35,.46)

section("05 Receiving room and passage")
item("Receiving partitions with interior openings")
cut_wall_x(13,[(-12,-3.0),(.65,5.5),(8.9,12)])
cut_wall_x(22,[(.65,4.15),(8.2,12)])
item("Weighing bench and dial scale")
table(17.4,0,9.8,3.0,1.02,.88)
box(17.6,.88,9.8,.8,.12,.6,"frame")
box(17.6,1,9.8,.16,.5,.18,"frame")
rod((17.6,1.57,9.72),(17.6,1.57,9.87),.30,"wares",32)
rod((17.6,1.56,9.70),(17.47,1.71,9.70),.018,"frame")
for i in range(15):
    angle=(i-7)*.20
    rod((17.6+.215*math.sin(angle),1.57+.215*math.cos(angle),9.71),
        (17.6+.255*math.sin(angle),1.57+.255*math.cos(angle),9.71),.008,"ink_blue")
carton_poses = [((18.09,-3.69,0),(15.38,-3.65,180)), ((19.10,-3.69,0),(17.87,-2.47,90)),
                ((29.03,-5.94,0),(19.98,-3.51,180)), ((30.03,-5.94,0),(29.38,-5.96,0)),
                ((31.03,-5.94,0),(30.38,-5.96,90))]
for i,(first,second) in enumerate(carton_poses):
    x,z,_=first
    item("Receiving carton stack %02d" % i)
    register(floor_stock,label,0,first,second)
    for layer in range(1+i%3):
        folded_carton(mesh,box,x,layer*.56,z,.89,.555,.72)
        hit(x,layer*.56+.2775,z,.89,.555,.72)
item("Receiving platform trolley")
movable("trolley",20,0,2.35,[(15.1,0,9.65),(19.8,0,4.7)],True)
box(20,.18,2.35,1,.15,1.55,"wood",True)
for dx in (-.38,.38):
    for dz in (-.56,.56):
        rod((20+dx-.065,.14,2.35+dz),(20+dx+.065,.14,2.35+dz),.14,"frame")
    rod((20+dx,.30,2.96),(20+dx,1.1,2.96),.034,"frame")
rod((19.62,1.1,2.96),(20.38,1.1,2.96),.034,"frame")
hit(20,.64,2.96,.84,.96,.10)

section("06 Tea room and hot water")
item("Tea room and wash room partitions")
cut_wall_x(13,[(3.8,7.0),(9.5,12)],4.2,3.95)
box(17.7,4.2,3.8,9.6,3.95,.18,"plaster",True)
cut_wall_x(22.4,[(3.8,12)],4.2,3.95)
item("Tea room glazed screen along gallery")
for xa,xb in ((-18.5,-6.45),(-1.75,4.85),(8.0,10.1)):
    w=xb-xa
    x=(xa+xb)/2
    box(x,4.2,-2.40,w,.91,.17,"dado",True)
    box(x,5.11,-2.40,w,1.50,.05,"glass",True)
    for h in (5.09,6.58):
        box(x,h,-2.4,w,.075,.16,"frame")
    count=math.ceil(w/1.75)
    for j in range(count+1):
        box(xa+j*w/count,5.13,-2.40,.065,1.48,.13,"frame")
for i,(x,z) in enumerate([(x,z) for x in (-15,-7,1,8) for z in (-9,-4.8)]):
    if x==8 and z==-9:
        z=-8.66
    item("Tea table %02d" % i)
    table(x,4.2,z,1.65,1.14,.77)
    for side in (-1,1):
        item("Tea stool %02d %s" % (i,"A" if side<0 else "B"))
        spare_z=z+.97 if x==8 and z==-8.66 else z-.97
        movable("tea_stools",x+side*1.16,4.2,z,[(x,4.2,spare_z)] if side==-1 else [],True)
        table(x+side*1.16,4.2,z,.53,.51,.45)
    item("Tea tableware %02d" % i)
    movable("tea_tableware",x,4.97,z,half_turn=True)
    if i%2:
        turned(x,4.97,z,[(0,.113),(.035,.132),(.32,.132),(.37,.108)],"flask_red",28)
        turned(x,5.34,z,[(0,.108),(.052,.073),(.115,.073)],"tinplate",28)
        for h in (5.014,5.246):
            turned(x,h,z,[(0,.134),(.009,.134)],"brass",28)
        # Small printed plum blossoms on the face of the enamel flask.
        for px,py in ((-.035,5.16),(.024,5.19),(.057,5.145)):
            for k in range(5):
                dx=.012*math.sin(k*math.tau/5)
                dy=.012*math.cos(k*math.tau/5)
                zz=z+math.sqrt(.132**2-(px+dx)**2)
                rod((x+px+dx,py+dy,zz-.002),(x+px+dx,py+dy,zz+.001),.0085,"wares",10)
        for h in (5.07,5.25):
            rod((x+.115,h,z),(x+.185,h,z),.015,"tinplate")
        rod((x+.185,5.07,z),(x+.185,5.25,z),.017,"frame")
    else:
        turned(x,4.97,z,[(0,.19),(.18,.22),(.20,.23),(.24,.16)],"weave",32)
        turned(x,5.145,z,[(0,.222),(.014,.229),(.022,.221)],"wood",32)
    turned(x+.49,4.97,z-.18,[(0,.074),(.102,.082),(.108,.085),(.108,.073),(.018,.065)],"wares")
item("Tea cabinet and window bench")
box(-11,4.2,-11.36,3.25,.86,.67,"wood",True)
for y in (5.12,5.56,6.03):
    box(-11,y,-11.4,3.25,.055,.48,"wood")
    for dx in (-1.2,-.7,-.2,.3,.8,1.3):
        turned(-11+dx,y+.055,-11.4,[(0,.065),(.13,.083)],"wares",12)
table(4,4.2,.04,2.7,.48,.48)
item("Gallery enamel notice stand")
movable("gallery_wall",3.30,4.2,-1.97,[(8.95,4.2,-1.97)],True)
for dx in (-.23,.23):
    for d in (-1,1):
        rod((3.30+dx,4.2,-1.97+d*.22),(3.30+dx,5.15,-1.97),.022,"wood")
box(3.30,4.45,-1.97,.53,.65,.06,"frame")
for h,w in ((4.93,.32),(4.85,.24),(4.76,.29)):
    box(3.30,h,-1.97,w,.014,.067,"wares")
hit(3.30,4.68,-1.97,.54,.96,.46)
item("Gallery potted aspidistra")
movable("gallery_wall",-9,4.2,-1.97,half_turn=True)
turned(-9,4.2,-1.97,[(0,.16),(.04,.19),(.34,.23),(.37,.25),(.40,.23)],"terracotta",24)
turned(-9,4.58,-1.97,[(0,.217),(.014,.215)],"bank")
for i in range(15):
    a=i*2.4
    dx,dz=math.cos(a),math.sin(a)
    r=.19+.13*(i%3)/2
    h=.38+.22*((i*3)%7)/6
    root=(-9+.04*dx,4.59,-1.97+.04*dz)
    knee=(-9+r*.62*dx,4.59+h*.75,-1.97+r*.62*dz)
    tip=(-9+r*dx,4.59+h,-1.97+r*dz)
    mid=(knee[0],knee[1]+.045,knee[2])
    points=[root,(knee[0]-.058*dz,knee[1],knee[2]+.058*dx),tip,
            (knee[0]+.058*dz,knee[1],knee[2]-.058*dx),mid]
    mesh(points,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],"leaf")
hit(-9,4.42,-1.97,.47,.44,.47)
item("Wash trough, taps, tea urn and drain rack")
box(18.05,4.2,11.91,4.85,1.55,.13,"ivory_tile",True)
table(18,4.2,10.68,4.15,.97,.78,"stone")
for xx in (16.8,18):
    for dz in (-.27,.27):
        box(xx,4.98,10.68+dz,.94,.18,.065,"wares")
    for dx in (-.44,.44):
        box(xx+dx,4.98,10.68,.07,.18,.55,"wares")
    rod((xx,5.45,11.94),(xx,5.45,10.86),.035,"tinplate")
    rod((xx,5.45,10.86),(xx,5.37,10.86),.035,"tinplate")
    rod((xx-.086,5.51,11.18),(xx+.086,5.51,11.18),.025,"frame")
turned(19.5,4.98,10.7,[(0,.29),(.06,.35),(.82,.35),(.88,.28)],"tinplate",36)
turned(19.5,5.86,10.7,[(0,.30),(.018,.36),(.046,.32),(.056,.12)],"tinplate",36)
rod((19.5,5.16,10.38),(19.5,5.16,10.22),.035,"brass")
for h in (4.45,5.18,5.9):
    box(21.23,h,8.1,1.55,.04,.65,"tinplate")
    for xx in (20.68,20.96,21.24,21.52,21.8):
        turned(xx,h+.04,8.09,[(0,.075),(.13,.085),(.138,.084),(.138,.077),(.025,.067)],"wares")
for xx in (20.5,21.96):
    for zz in (7.81,8.39):
        rod((xx,4.2,zz),(xx,6.03,zz),.024,"tinplate")
hit(21.23,5.15,8.1,1.55,1.9,.65)

section("09 Department stock by aisle")
# Count complete articles when placed, not mesh parts, labels, shelves or doors.
inventory = {}


def stock_rack(name,x,base,z,rows,assortment,form,bays=9):
    item(name)
    width=bays*.50+.20
    split=(bays//2+1-bays/2)*.50
    wing_top=.65
    for dx in (-width/2+.05,split,width/2-.05):
        for dz in (-.49,.49):
            box(x+dx,base,z+dz,.075,wing_top if dx<split else rows*.49+.16,.075,"frame",True)
    lo=x-width/2+.48
    hi=x+split-.45
    slots=[lo,hi] if hi-lo<1.55 else [lo,(lo+hi)/2,hi]
    hide_bays.append(shelf_bay(name,form,base,wing_top,z,slots,1))
    count=0
    for row in range(rows):
        shelf=base+.16+row*.49
        start=split if row>1 else -width/2
        length=width/2-start
        cx=x+start+length/2
        box(cx,shelf-.07,z,length,.07,1.07,"wood",True)
        for dz in (-.52,.52):
            box(cx,shelf-.055,z+dz,length,.052,.022,"brass")
        for bay in range(bays):
            xx=x+(bay-(bays-1)/2)*.50
            if (row>=1 and xx<x+split) or (row+bay*2)%7==2:
                continue
            kind=assortment[(row+bay//3)%len(assortment)]
            for side in (-1,1):
                zz=z+side*.25
                if kind in ("tea_tin","biscuit"):
                    canister(xx,shelf,zz,kind)
                    count+=1
                elif kind=="cup":
                    enamel_mug(xx-.10,shelf,zz)
                    enamel_mug(xx+.12,shelf,zz+.055)
                    count+=2
                elif kind=="linen":
                    for n in range(3):
                        box(xx,shelf+n*.084,zz,.43,.084,.38,"wares" if n!=1 else "weave")
                        box(xx+.12,shelf+n*.084+.001,zz,.035,.084,.382,"ink_blue")
                    count+=3
                else:
                    for n in range(2):
                        printed_pack(xx,shelf+n*.15,zz,.42,.15,.37,kind)
                    count+=2
                height={"cup":.186,"linen":.252,"biscuit":.30,"tea_tin":.30}.get(kind,.30)
                hit(xx,shelf+height/2,zz,.45,height,.45)
    inventory[name]=count


stock_rack("Soap and household paper aisle",-13,0,-5.5,3,("soap","match","linen"),"basin")
stock_rack("Tea and bakery aisle",-5,0,-5.5,3,("tea_tin","cake","biscuit"),"tin")
stock_rack("Enamel and sundries aisle",4,0,-5.5,3,("cup","linen","soap"),"basket")
stock_rack("Receiving sorted dispatch",28.5,0,3.1,3,("cake","soap","match"),"crate",7)
stock_rack("Upper tea service sideboard",-19.6,4.2,-9.8,3,("cup","tea_tin","biscuit"),"tin",6)
stock_rack("Tea room spare linen",16.9,4.2,4.65,3,("linen","cup","tea_tin"),"flask",7)
stock_rack("High entrance gift counter",-30.65,4.2,4.8,3,("tea_tin","cake","biscuit"),"basket",4)

for x,z,name in [(28.5,9.1,"Incoming parcels"),(16.6,-8.8,"Transit reserves")]:
    item(name)
    for off in (-.85,0,.85):
        box(x+off,0,z,.20,.13,1.75,"wood")
    for dz in (-.73,-.37,0,.37,.73):
        box(x,.13,z+dz,2.5,.075,.29,"wood")
    for i in range(3):
        for j in range(2):
            for layer in range(1+(i+j)%3):
                xx=x+(i-1)*.77
                zz=z+(j-.5)*.77
                yy=.205+.39*layer
                box(xx,yy,zz,.72,.39,.68,"carton")
                box(xx,yy+.385,zz,.075,.009,.68,"tape")
                box(xx+.12,yy+.16,zz+.342,.18,.10,.007,"wares")
    hit(x,.1025,z,2.50,.205,1.75)
    for i in range(3):
        for j in range(2):
            height=.39*(1+(i+j)%3)
            hit(x+(i-1)*.77,.205+height/2,z+(j-.5)*.77,.72,height,.68)
    inventory[name]=12

# Low benches with folded newspapers occupy wall bays outside the stair mouths.
for i,(x,z) in enumerate([(29.0,6.7),(29.9,6.7),(29.0,7.35),(29.9,7.35)]):
    item("Receiving cooler %02d" % i)
    cooler(mesh,box,rod,x,0,z)
    hit(x,.215,z,.68,.43,.49)
    hit(x,.465,z,.70,.07,.51)
    inventory[label]=1

for x,z,base in [(-30.6,.20,0),(-18.5,-11.28,0),(27.9,-10.8,4.2),(27.9,8.8,4.2)]:
    item("Waiting bench %.1f %.1f" % (x,z))
    bench(mesh,rod,hit,x,base,z,2.7,.63,.49)
    for i in range(3):
        xx=x-.94+i*.342
        folded_paper(mesh,xx,base+.49,z+(i%2)*.025,.30,.38,(-.115,.074,-.043)[i],(2,0,1)[i])
    inventory[label]=3

# Floor merchandise makes a plausible neighbour for a player-sized disguise.
# Each row has an extra empty footprint. Keep shelves and walking axes fixed.
for pool,base,centres in [
        ("sales_floor_bins",0,[(-17.3,.05),(-16.48,.05),(-9.15,.22),(-8.33,.22),(-2.9,.15),(-2.08,.15),(6.3,.10),(7.12,.10)]),
        ("tea_floor_baskets",4.2,[(-18.3,-4.15),(-17.48,-4.15),(-11.1,-10.55),(-10.28,-10.55),(3.7,-10.55),(4.52,-10.55)])]:
    for i,(x,z) in enumerate(centres[:-1]):
        item("Loose stock "+pool+" %02d"%i)
        movable(pool,x,base,z,[(centres[-1][0],base,centres[-1][1])] if i==0 else [],True)
        if pool=="sales_floor_bins":
            levels=1+i%3
            for layer in range(levels):
                basket(x,base+layer*.335,z)
            if i%2==0:
                for dx in (-.16,.16):
                    printed_pack(x+dx,base+(levels-1)*.335+.07,z,.265,.24,.29,"soap" if i<3 else "cake")
            hit(x,base+(levels*.335)/2,z,.70,levels*.335,.45)
            inventory[label]=levels+(2 if i%2==0 else 0)
        else:
            turned(x,base,z,[(0,.22),(.08,.26),(.42,.30),(.47,.32),(.48,.295),(.09,.20)],"weave",24)
            turned(x,base+.456,z,[(0,.318),(.018,.328),(.032,.30)],"wood",24,caps=False)
            for dx in (-.13,.10):
                box(x+dx,base+.36,z,.20,.15,.30,"wares")
            hit(x,base+.255,z,.65,.51,.65)
            inventory[label]=3

for name,x,base,z in [("Tea tray service cart",-12.6,4.2,-3.3),("Tea return cart",18.7,4.2,6.4),
                       ("Packing and labels station",29.3,0,-3.5)]:
    item(name)
    for dx in (-.62,.62):
        for dz in (-.32,.32):
            rod((x+dx-.045,base+.095,z+dz),(x+dx+.045,base+.095,z+dz),.095,"frame",12)
            box(x+dx,base+.14,z+dz,.045,.90,.045,"frame")
    for dy in (.22,.83):
        box(x,base+dy,z,1.37,.065,.76,"wood")
        for dz in (-.36,.36):
            box(x,base+dy+.065,z+dz,1.37,.055,.036,"brass")
    if base:
        for dx in (-.42,-.07,.28):
            for dz in (-.16,.13): enamel_mug(x+dx,base+.895,z+dz)
        for dx in (-.34,.34): enamel_basin(x+dx,base+.285,z)
        inventory[name]=8
    else:
        for dx in (-.42,0,.42):
            printed_pack(x+dx,base+.895,z,.36,.18,.41,"match")
            box(x+dx,base+.285,z,.36,.31,.50,"carton")
        inventory[name]=6
    hit(x,base+.49,z,1.38,.98,.78)

for name,x,base,z in [("Low lobby umbrellas",-30.8,0,2.3),("High street umbrellas",-30.9,4.2,-6.6)]:
    item(name)
    box(x,base,z,1.01,.14,.46,"wood")
    for dx in (-.46,.46):
        box(x+dx,base+.14,z,.055,.48,.40,"frame")
    for dz in (-.18,.18):
        box(x,base+.50,z+dz,.97,.04,.035,"brass")
    for i in range(5):
        xx=x-.36+i*.18
        turned(xx,base+.14,z,[(0,.018),(.12,.046),(.43,.072),(.52,.054)],("ink_blue","flask_red","frame")[i%3],12)
        rod((xx,base+.65,z),(xx,base+.91,z),.013,"wood")
        rod((xx,base+.91,z),(xx+.052,base+.91,z),.014,"wood")
        rod((xx+.052,base+.91,z),(xx+.052,base+.86,z),.014,"wood")
    hit(x,base+.45,z,1.02,.90,.47)
    inventory[name]=5

section("07 Clock and light fixtures")
item("Gallery wall clock")
rod((-5,6.4,11.69),(-5,6.4,11.82),.73,"frame",48)
rod((-5,6.4,11.66),(-5,6.4,11.70),.66,"wares",48)
for i in range(12):
    a=i*math.tau/12
    rod((-5+.52*math.sin(a),6.4+.52*math.cos(a),11.64),
        (-5+.60*math.sin(a),6.4+.60*math.cos(a),11.64),.018,"frame")
for dx,dy in ((-.31,.22),(.43,.12)):
    rod((-5,6.4,11.62),(-5+dx,6.4+dy,11.62),.027,"frame")
fixtures = []
for level in (0,4.2,8.4):
    item("Strip lights "+str(level))
    for grid_x in range(-28,32,8):
        for z in (-7.8,-1.78 if level==8.4 else -.65,6.0):
            x={-12:-13.3,12:13.1}.get(grid_x,grid_x) if level==8.4 and z==6.0 else grid_x
            if not level and -20<x<10 and z>2:
                continue
            y=level+3.63
            soffit = level+3.94 if level<8 else 12.6
            for dx in (-.69,.69):
                rod((x+dx,y+.08,z),(x+dx,soffit,z),.012,"tinplate")
            box(x,y,z,1.85,.09,.26,"wares")
            for dz in (-.065,.065):
                rod((x-.84,y-.025,z+dz),(x+.84,y-.025,z+dz),.029,"light",12)
            fixtures.append([x,round(y-.095,3),z])

section("08 Street backdrop - visual only")
item("Low street loading apron and curb")
box(0,-.26,17,72,.18,10,"street")
box(0,-.19,13.1,70,.185,2.15,"stone")
item("High street and retaining edge")
box(0,-.52,-16.4,73,4.55,8.4,"stone")
box(0,4.03,-16.4,73,.13,8.4,"street")
box(0,4.14,-13.1,66,.06,2.0,"stone")
item("West sloping street")
pts=[(x,h,z) for h0 in (-.4,0) for x,z in ((-42,-12),(-32,-12),(-32,12),(-42,12))
     for h in [h0+4.14*(12-z)/24]]
mesh(pts,CUBE,"street")
for k in range(8):
    z=-10.5+k*3
    y=4.14*(12-z)/24
    box(-40,y-.65,z,.42,1.05,3.02,"stone")
item("Street retaining walls and coping")
box(0,-2.38,16.8,72,2.12,10.4,"stone")
box(0,-2.38,-16.4,73,1.86,8.4,"stone")
box(0,4.15,-20.25,71,1.52,.43,"stone")
box(0,5.67,-20.25,71,.12,.52,"plaster")
for xx in range(-34,35,4):
    box(xx,4.16,-20.0,.22,1.57,.16,"dado")
box(0,-.1,21.8,70,.65,.32,"stone")
for xx in range(-33,34,3):
    rod((xx,.51,21.8),(xx,1.33,21.8),.043,"frame")
for h in (.81,1.32):
    rod((-33,h,21.8),(33,h,21.8),.039,"frame")

# Carry the roadside grade into a subdued bank below the near street.
# This mesh is part of the visual-only street collection.
item("Hillside beneath street retaining walls")
rows=[(-140,-7),(-65,3),(-33,6.5),(-20.6,5.1),(-20.0,3.7),(-12,3.72),
      (12,-.48),(22,-.7),(32,-5.7),(58,-16),(105,-35),(165,-60)]
xs=[-175,-110,-70,-43,-32,-16,0,16,32,43,70,110,175]
ground=[]
for z,h in rows:
    for x in xs:
        distance=max(0,abs(x)-45,abs(z)-35)
        relief=min(distance/40,1)*2.1*(math.sin(x*.068+z*.037)+.55*math.cos(z*.065))
        ground.append((x,h+relief,z))
faces=[]
for row in range(len(rows)-1):
    for col in range(len(xs)-1):
        if -32 <= xs[col] and xs[col+1] <= 32 and -12 <= rows[row][0] and rows[row+1][0] <= 12:
            continue
        a=row*len(xs)+col
        faces.extend([(a,a+len(xs),a+len(xs)+1),(a,a+len(xs)+1,a+1)])
mesh(ground,faces,"bank")


def write_meshes():
    small_stock={entry["name"] for name,pool in layout_pools.items()
                 if name.startswith("counter_tops_") or name=="tea_tableware" for entry in pool["members"]}
    for (collection,name),(verts,faces,slots,face_uvs) in parts.items():
        bounds = list(zip(*verts))
        origin = Vector([(max(axis)+min(axis))/2 for axis in bounds])
        if name in small_stock:
            width,depth,height=(max(axis)-min(axis) for axis in bounds)
            collisions.append([name,*[round(v,5) for v in
                               (origin.x,origin.z,-origin.y,width,height,depth,0)]])
        data=bpy.data.meshes.new(name)
        data.from_pydata([Vector(v)-origin for v in verts],[],faces)
        data.update()
        if name.startswith(("Upper slab","Third floor","Flat roof")):
            for poly in data.polygons:
                if poly.normal.z < -.5:
                    slots[poly.index]="plaster"
        palette=list(dict.fromkeys(slots))
        for mat in palette:
            data.materials.append(materials[mat])
        shades=data.color_attributes.new(name="KilnTone",type="BYTE_COLOR",domain="CORNER") if "terrazzo" in palette else None
        uv = data.uv_layers.new(name="MetreUV")
        if shades:
            shades=data.color_attributes["KilnTone"]
            data.color_attributes.active_color=shades
        for poly,mat,explicit in zip(data.polygons,slots,face_uvs):
            poly.material_index=palette.index(mat)
            nx,ny,nz=poly.normal
            if shades:
                color=(1,1,1,1)
                if mat=="terrazzo":
                    cx,cy,cz=poly.center+origin
                    color=tile_tone(math.floor(cx/PITCH),math.floor(-cy/PITCH),round(cz/4.2))
                for loop in poly.loop_indices: shades.data[loop].color=color
            repeat=REPEAT.get(mat,1.0)
            rotate_grain=False
            if mat=="wood":
                coords=[verts[v] for v in poly.vertices]
                spans=[max(axis)-min(axis) for axis in zip(*coords)]
                rotate_grain=spans[1]>spans[0] if abs(nz)>.7 else spans[2]>max(spans[:2])
            for k,loop in enumerate(poly.loop_indices):
                if explicit is not None:
                    uv.data[loop].uv=explicit[k]
                    continue
                x,y,h=verts[data.loops[loop].vertex_index]
                if abs(nz) >= max(abs(nx),abs(ny)):
                    u,v=x,y if nz>0 else -y
                elif abs(nx) >= abs(ny):
                    u,v=y if nx>0 else -y,h
                else:
                    u,v=-x if ny>0 else x,h
                if rotate_grain:
                    u,v=v,-u
                if mat=="worn_tile" and abs(nz)<.5:
                    storey=4.2 if min(verts[j][2] for j in poly.vertices)>=4.19 else 0
                    uv.data[loop].uv=(u/1.8,(h-storey)/1.06)
                elif mat=="rubbed_edge" and abs(nz)<.5:
                    uv.data[loop].uv=(u/1.3,(h-.86)/.08)
                else:
                    uv.data[loop].uv=(u/repeat,v/repeat)
        obj=bpy.data.objects.new(name,data)
        obj.location=origin
        bpy.data.collections[collection].objects.link(obj)
        if name.startswith(("Tea table ", "Tea stool ", "Display counter", "Weighing bench")):
            bevel=obj.modifiers.new("Rounded furniture edges","BEVEL")
            bevel.width=.009
            bevel.segments=2
            bevel.harden_normals=True


furnish(section,item,mesh,box,rod,hit)
furniture_signs=build_large_fixtures(section,item,mesh,box,rod,turned,hit,floor_stock,enamel_mug)
tea_signs,layout_pools["tea_service"]=build_tea_service(section,item,mesh,box,rod,turned,hit)
build_floor_stock(section,item,mesh,box,rod,turned,hit,floor_stock)
layout_pools["ground_stock"]=floor_stock
market_signs=build_market(section,item,mesh,box,rod,turned,table,hit,hide_bays)
room_signs=build_rooms(section,item,mesh,box,rod,turned,table,hit,hide_bays)
disguise_pools,rehearsal=build_disguises(section,item,mesh,box,rod,turned,hit,
    table,basket,enamel_basin,canister,hide_bays)
layout_pools.update(disguise_pools)
for i in range(8):
    pool=layout_pools["counter_tops_%02d"%i]
    pool.update(density="counter",kind=("crate","basin","tin")[i%3])
    rehearsal.append(dict(zone="Glass counter %02d"%i,kind=("crate","basin","tin")[i%3],
        floor=0,rise=.94,approach=[0,1],footboard=True,slots=[[x,z] for x,y,z in pool["slots"]],
        members=[entry["name"] for entry in pool["members"]]))

# Turn the entire west tea concession to greet the public stair. The layout
# poses are relative to each mesh's home, so turn both home and slot together.
def turn_tea_concession():
    prefixes=("Store fitting - Gallery - tea merchant", "Store fitting - Window tea booth - West",
              "Store fitting - Tea cake sample", "Store fitting - Copper kettle", "Window booth tea tray West",
              "Tea service - Counter", "Tea service - West booth", "Tea service - Thermos",
              "High entrance gift counter", "Disguise stock - High entrance gift", "Disguise stock - West tea")
    def turn(x,z):
        return round(-54.30-x,5),round(9.68-z,5)
    for (_,name),(verts,_,_,_) in parts.items():
        if name.startswith(prefixes):
            for i,(x,minus_z,h) in enumerate(verts):
                xx,zz=turn(x,-minus_z)
                verts[i]=(xx,-zz,h)
    for shape in collisions:
        if shape[0].startswith(prefixes): shape[1],shape[3]=turn(shape[1],shape[3])
    for pool in layout_pools.values():
        moved_slots=set()
        for i,member in enumerate(pool["members"]):
            if not member["name"].startswith(prefixes): continue
            home=member["home"]
            home[0],home[2]=turn(home[0],home[2])
            if "arrangements" in pool:
                moved_slots.update(plan[i][0] for plan in pool["arrangements"])
            else: moved_slots.update(range(len(pool["slots"])))
        for i in moved_slots:
            slot=pool["slots"][i]
            slot[0],slot[2]=turn(slot[0],slot[2])
    for bay in rehearsal:
        if bay["members"][0].startswith(prefixes):
            bay["slots"]=[list(turn(x,z)) for x,z in bay["slots"]]
            bay["approach"]=[-v for v in bay["approach"]]
    for signs in (tea_signs,furniture_signs):
        for i,(name,(x,h,z),size,yaw) in enumerate(signs):
            if -32<x<-22 and -1<z<11.5 and 4.2<h<8.4:
                xx,zz=turn(x,z)
                signs[i]=(name,(xx,h,zz),size,yaw+math.pi)

turn_tea_concession()

approaches={bay["members"][0]:bay["approach"] for bay in rehearsal}
for pool in layout_pools.values():
    if "density" in pool:
        pool["approach"]=approaches[pool["members"][0]["name"]]
(ROOT/"qa/disguise_bays.json").write_text(json.dumps(rehearsal,indent=2)+"\n",encoding="utf-8")
prints(section,item,mesh,box)
write_meshes()
font=bpy.data.fonts.load(str(ROOT.parent / "assets_incoming/r20_noto/NotoSansCJKsc-Bold.otf"))
building_signs=[
    ("山城百货",(-17,6.92,12.375),3.12,0),("日杂",(-10,1.98,-10.51),.78,0),
    ("收货验货",(17.5,2.54,11.74),.91,math.pi),("茶座",(-11,6.3,-11.58),.82,0),
    ("开水间",(17.5,6.64,3.69),.84,math.pi)]
for name,at,size,facing in building_signs+furniture_signs+tea_signs+market_signs+room_signs:
    tea_sign=(name,at,size,facing) in tea_signs
    market_sign=(name,at,size,facing) in market_signs
    furniture=tea_sign or market_sign or (name,at,size,facing) in furniture_signs
    curve=bpy.data.curves.new(name,"FONT")
    curve.body=name
    curve.font=font
    curve.size=size
    if name=="山城百货":
        curve.space_character=2.3
    curve.align_x="CENTER"
    curve.extrude=.012
    obj=bpy.data.objects.new(name,curve)
    collection="11 Sales furniture and service bays" if furniture else "02 Facades and closed street doors"
    if tea_sign:
        collection="12 Tea shop and window service"
    if market_sign:
        collection="15 Stationery, travel and clock department"
    if (name,at,size,facing) in room_signs:
        collection="18 Service rooms"
        furniture=True
    bpy.data.collections[collection].objects.link(obj)
    obj.location=vector(at)
    obj.rotation_euler=(math.pi/2,0,facing)
    curve.materials.append(materials["wares" if furniture or name=="山城百货" else "frame"])
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    obj.select_set(False)

bpy.data.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
for area in bpy.context.screen.areas:
    if area.type=="VIEW_3D":
        space=area.spaces.active
        space.shading.color_type="MATERIAL"
        space.region_3d.view_distance=72
        space.region_3d.view_location=(0,0,3.8)
        space.region_3d.view_rotation=Vector((41,65,-30)).to_track_quat("-Z","Y")
GAME.mkdir(exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/"source/store.blend"),compress=True)
bpy.ops.export_scene.gltf(filepath=str(GAME/"store.glb"),export_format="GLB",export_apply=True,
                          export_yup=True,export_cameras=False,export_lights=False,
                          export_vertex_color="ACTIVE",export_all_vertex_colors=False)
(GAME/"collision.json").write_text(json.dumps(collisions,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
(GAME/"fixtures.json").write_text(json.dumps(fixtures,separators=(",",":")),encoding="utf-8")
(GAME/"layout_slots.json").write_text(json.dumps(layout_pools,indent=2)+"\n",encoding="utf-8")
fingerprint=hashlib.sha256()
for asset in ("store.glb","layout_slots.json","collision.json","fixtures.json"):
    fingerprint.update((GAME/asset).read_bytes())
(GAME/"map_id.json").write_text(json.dumps({"sha256":fingerprint.hexdigest()})+"\n",encoding="utf-8")
(ROOT/"source/stock_count.json").write_text(json.dumps(inventory,indent=2)+"\n",encoding="utf-8")
print("Wrote %s editable fixtures and %s collision boxes" % (len(parts),len(collisions)))
