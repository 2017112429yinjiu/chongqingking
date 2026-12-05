"""Build the editable store and its matching Godot geometry in metres.

Design coordinates are (east, height, south), matching Godot. Each named
fixture is independently editable; the stairs have separate walk surfaces.
Run with Blender 4.3.2 --background --factory-startup --python this_file.
"""
import json
import math
from pathlib import Path

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / "game"
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
parts, materials, collisions = {}, {}, []
group = label = ""


def vector(point):
    x, height, z = point
    return (x, -z, height)


def finish(name, color, alpha=1.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (*color, alpha)
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = .76
    shader.inputs["Alpha"].default_value = alpha
    materials[name] = mat


for name, rgb in {
    "plaster": (.81, .79, .72), "stone": (.58, .58, .54),
    "floor": (.43, .45, .44), "dado": (.34, .44, .39),
    "frame": (.115, .16, .145), "wood": (.33, .27, .21),
    "wares": (.77, .76, .69), "crate": (.39, .49, .51),
    "carton": (.57, .51, .43), "roof": (.40, .42, .41),
    "street": (.41, .43, .43), "light": (.98, .98, .91),
}.items():
    finish(name, rgb)
finish("glass", (.67, .77, .75), .13)


def section(name):
    global group
    group = name
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)


def item(name):
    global label
    label = name


def mesh(points, faces, mat):
    chunk = parts.setdefault((group, label), ([], [], []))
    offset = len(chunk[0])
    chunk[0].extend(vector(p) for p in points)
    chunk[1].extend(tuple(i + offset for i in face) for face in faces)
    chunk[2].extend([mat] * len(faces))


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


def turned(x, y, z, rings, mat, segments=20):
    pts = [(x+r*math.cos(i*math.tau/segments), y+h, z+r*math.sin(i*math.tau/segments))
           for h, r in rings for i in range(segments)]
    faces = [tuple(range(segments))]
    for j in range(len(rings)-1):
        for i in range(segments):
            a = j*segments+i
            b = j*segments+(i+1)%segments
            faces.append((b, a, a+segments, b+segments))
    faces.append(tuple(reversed(range(len(pts)-segments, len(pts)))))
    mesh(pts, faces, mat)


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
    box((x0+x1)/2,top-thick,(z0+z1)/2,x1-x0,thick,z1-z0,mat,True)


def cut_wall_x(x, spans, y=0, top=3.94):
    for za,zb in spans:
        box(x,y,(za+zb)/2,.22,top,(zb-za),"plaster",True)
        box(x,y,(za+zb)/2,.232,1.06,zb-za,"dado")


def stairs(cx, name):
    item(name)
    # Twelve 175 mm risers per flight, split by a full-width return landing.
    w = 2.25
    for lane,start_z,sign,base in ((cx-w/2,-3,-1,0),(cx+w/2,-7.2,1,2.1)):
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
    slab(cx-w,cx+w,-8.8,-7.2,2.1,.22,"stone")
    rail((cx-w,2.1,-8.72),(cx+w,2.1,-8.72))
    for edge in (cx-w,cx+w):
        rail((edge,4.2,-8.8),(edge,4.2,-3))
        rail((edge,2.1,-8.7),(edge,2.1,-7.2))
    rail((cx-w,4.2,-8.8),(cx+w,4.2,-8.8))
    rail((cx-w,4.2,-3),(cx,4.2,-3))


section("01 Structure and stairs")
item("Ground floor")
slab(-32,32,-12,12,0,.32,"floor")
item("Upper slab with atrium and stair wells")
cuts = [(-27.25,-22.75,-8.8,-3),(21.75,26.25,-8.8,-3),(-20,10,2,12)]
xs = sorted({-32,32,*[n for c in cuts for n in c[:2]]})
zs = sorted({-12,12,*[n for c in cuts for n in c[2:]]})
for x0,x1 in zip(xs,xs[1:]):
    for z0,z1 in zip(zs,zs[1:]):
        if not any(a < (x0+x1)/2 < b and c < (z0+z1)/2 < d for a,b,c,d in cuts):
            slab(x0,x1,z0,z1,4.2,.26,"floor")
stairs(-25,"Main return stair")
stairs(24,"Service return stair")
item("Gallery balustrade")
rail((-20,4.2,2),(10,4.2,2))
rail((-20,4.2,2),(-20,4.2,11.83))
rail((10,4.2,2),(10,4.2,11.83))
item("Column grid and gallery beams")
for x in (-16,-8,0,8):
    for z in (1.78,-9.7):
        box(x,0,z,.50,8.4,.50,"plaster",True)
        box(x,0,z,.515,1.05,.515,"dado")
        box(x,4.2,z,.515,1.05,.515,"dado")
for x in range(-28,32,8):
    box(x,7.96,0,.28,.44,23.85)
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
        piece(0,0,3.58,3.55,.22,"plaster")
        piece(0,0,3.58,1.05,.24,"dado")
    elif door=="shutter":
        piece(0,0,3.59,3.55,.12,"stone")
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


for level in (0,4.2):
    for z,face in ((12,"Low street"),(-12,"High street")):
        item(face + (" ground" if not level else " upper"))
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
item("Low street canopy and entrance letters")
box(-22,3.46,13.12,9,.22,2.55,"stone")
for x in (-25.6,-18.4):
    rod((x,3.61,14.27),(x,4.49,12.05),.045,"frame")
box(-17,6.74,12.23,18,1.45,.23,"stone")
for end in (-26.1,-7.9):
    box(end,6.66,12.26,.26,1.6,.37,"frame")
item("High street porch and loading lintel")
box(-26,7.33,-12.85,6.2,.18,1.8,"stone")
for xx in (-28.3,-23.7):
    rod((xx,7.44,-13.55),(xx,8.18,-12.05),.04,"frame")
box(26,3.6,12.35,4.75,.23,.75,"stone")
for xx in (-31.9,31.9):
    box(xx,0,12.06,.53,8.48,.47,"stone")
box(0,8.18,12.10,64.12,.25,.42,"plaster")

section("03 Roof exterior only")
item("Flat roof and parapets")
slab(-32.14,32.14,-12.14,12.14,8.62,.22,"roof")
for z in (-12,12):
    box(0,8.62,z,64,.51,.22,"plaster")
for x in (-32,32):
    box(x,8.62,0,.22,.51,24,"plaster")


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
        rod((x,y,5.31),(x,y+.11,5.31),.025,"wares")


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


def counter(x,z,index):
    item("Display counter %02d" % index)
    box(x,0,z,4.05,.23,1.15,"wood",True)
    box(x,.23,z,4.00,.64,1.10,"glass")
    hit(x,.55,z,4,.65,1.1)
    for dx in (-1.94,0,1.94):
        for dz in (-.53,.53):
            box(x+dx,.22,z+dz,.065,.67,.065,"wood")
    box(x,.86,z,4.04,.08,1.13,"wood")
    for n in range(3):
        item("Display %02d stock %02d" % (index,n))
        xx=x-1.25+n*1.2
        if index%3==0:
            basket(xx,.94,z)
        elif index%3==1:
            turned(xx,.94,z,[(0,.20),(.18,.32),(.20,.33),(.18,.29),(.05,.18)],"wares")
        else:
            turned(xx,.94,z,[(0,.22),(.26,.22),(.27,.23),(.30,.23)],"carton")


for i,(x,z) in enumerate([(x,z) for z in (4.4,8.5) for x in (-15,-8,-1,6)]):
    counter(x,z,i)
for x in (-14,-5,4):
    item("Wall shelves "+str(x))
    for h in (.18,.83,1.47,2.12):
        box(x,h,-10.95,5.8,.10,.7,"wood")
    for dx in (-2.82,2.82):
        box(x+dx,0,-10.95,.12,2.36,.72,"wood")
    hit(x,1.14,-10.95,5.8,2.28,.72)
    for dx in (-2,-1,0,1,2):
        for h in (.28,.93,1.57):
            box(x+dx,h,-10.94,.44,.35,.46,"wares" if dx%2 else "carton")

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
for i,(x,z) in enumerate(((15,2.7),(16,2.75),(15,3.63),(18.7,10.4),(19.7,10.4))):
    item("Receiving carton stack %02d" % i)
    for layer in range(1+i%3):
        box(x,layer*.56,z,.89,.555,.72,"carton",True)
        box(x,layer*.56+.551,z,.11,.008,.72,"wares")
item("Receiving platform trolley")
box(20,.18,2.35,1,.15,1.55,"wood",True)
for dx in (-.38,.38):
    for dz in (-.56,.56):
        rod((20+dx-.065,.14,2.35+dz),(20+dx+.065,.14,2.35+dz),.14,"frame")
    rod((20+dx,.30,2.96),(20+dx,1.1,2.96),.034,"frame")
rod((19.62,1.1,2.96),(20.38,1.1,2.96),.034,"frame")

section("06 Tea room and hot water")
item("Tea room and wash room partitions")
cut_wall_x(13,[(3.8,7.0),(9.5,12)],4.2,4.2)
box(17.7,4.2,3.8,9.6,4.2,.18,"plaster",True)
cut_wall_x(22.4,[(3.8,12)],4.2,4.2)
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
    item("Tea table %02d" % i)
    table(x,4.2,z,1.65,1.14,.77)
    for side in (-1,1):
        item("Tea stool %02d %s" % (i,"A" if side<0 else "B"))
        table(x+side*1.16,4.2,z,.53,.51,.45)
    item("Tea tableware %02d" % i)
    if i%2:
        turned(x,4.97,z,[(0,.12),(.32,.14),(.42,.085),(.48,.085)],"wares")
    else:
        turned(x,4.97,z,[(0,.19),(.18,.22),(.20,.23),(.24,.16)],"carton")
item("Tea cabinet and window bench")
box(-11,4.2,-11.36,3.25,.86,.67,"wood",True)
for y in (5.12,5.56,6.03):
    box(-11,y,-11.4,3.25,.055,.48,"wood")
    for dx in (-1.2,-.7,-.2,.3,.8,1.3):
        turned(-11+dx,y+.055,-11.4,[(0,.065),(.13,.083)],"wares",12)
table(4,4.2,.04,2.7,.48,.48)
item("Wash trough, taps, tea urn and drain rack")
table(18,4.2,10.68,4.15,.97,.78,"stone")
for xx in (16.8,18):
    for dz in (-.27,.27):
        box(xx,4.98,10.68+dz,.94,.18,.065,"wares")
    for dx in (-.44,.44):
        box(xx+dx,4.98,10.68,.07,.18,.55,"wares")
    rod((xx,5.45,11.62),(xx,5.45,10.86),.035,"frame")
turned(19.5,4.98,10.7,[(0,.29),(.06,.35),(.82,.35),(.88,.28)],"frame")
for h in (4.45,5.18,5.9):
    box(21.23,h,8.1,1.55,.06,.65,"frame")
for xx in (20.5,21.96):
    box(xx,4.2,8.1,.06,1.9,.65,"frame")
hit(21.23,5.15,8.1,1.55,1.9,.65)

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
for level in (0,4.2):
    item("Strip lights "+str(level))
    for x in range(-28,32,8):
        for z in (-.65,6.0):
            if not level and -20<x<10 and z>2:
                continue
            y=level+3.63
            box(x,y,z,1.85,.09,.24,"frame")
            box(x,y-.028,z,1.69,.034,.17,"light")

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


def write_meshes():
    for (collection,name),(verts,faces,slots) in parts.items():
        bounds = list(zip(*verts))
        origin = Vector([(max(axis)+min(axis))/2 for axis in bounds])
        data=bpy.data.meshes.new(name)
        data.from_pydata([Vector(v)-origin for v in verts],[],faces)
        palette=list(dict.fromkeys(slots))
        for mat in palette:
            data.materials.append(materials[mat])
        for poly,mat in zip(data.polygons,slots):
            poly.material_index=palette.index(mat)
        data.update()
        obj=bpy.data.objects.new(name,data)
        obj.location=origin
        bpy.data.collections[collection].objects.link(obj)


write_meshes()
font=bpy.data.fonts.load(str(ROOT.parent / "assets_incoming/r20_noto/NotoSansCJKsc-Bold.otf"))
for name,at,size,facing in [
    ("山城百货",(-17,6.92,12.375),3.12,0),("日杂",(-10,1.98,-10.51),.78,0),
    ("收货验货",(17.5,2.54,11.74),.91,math.pi),("茶座",(-11,6.3,-11.58),.82,0),
    ("开水间",(17.5,6.64,3.69),.84,math.pi)]:
    curve=bpy.data.curves.new(name,"FONT")
    curve.body=name
    curve.font=font
    curve.size=size
    curve.align_x="CENTER"
    curve.extrude=.012
    obj=bpy.data.objects.new(name,curve)
    bpy.data.collections["02 Facades and closed street doors"].objects.link(obj)
    obj.location=vector(at)
    obj.rotation_euler=(math.pi/2,0,facing)
    curve.materials.append(materials["frame"])
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    obj.select_set(False)

bpy.data.orphans_purge(do_recursive=True)
for area in bpy.context.screen.areas:
    if area.type=="VIEW_3D":
        space=area.spaces.active
        space.shading.color_type="MATERIAL"
        space.region_3d.view_distance=72
        space.region_3d.view_location=(0,0,3.8)
        space.region_3d.view_rotation=Vector((41,65,-30)).to_track_quat("-Z","Y")
GAME.mkdir(exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/"source/store.blend"),compress=True)
bpy.ops.export_scene.gltf(filepath=str(GAME/"store.glb"),export_format="GLB",
                          export_yup=True,export_cameras=False,export_lights=False)
(GAME/"collision.json").write_text(json.dumps(collisions,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
print("Wrote %s editable fixtures and %s collision boxes" % (len(parts),len(collisions)))
