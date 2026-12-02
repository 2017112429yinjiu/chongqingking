"""Build an original game courtyard in a local coordinate system, facing +Y."""
import math
import random
import sys
from pathlib import Path
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from mesh import Batch,load_finishes


def group(name):
    o=bpy.data.objects.new(name,None)
    bpy.context.collection.objects.link(o)
    return o


def gate(root):
    b=Batch("GateMasonry",root)
    for left,right in [(-2.94,-1.54),(1.54,2.30)]:
        b.box(left,right,-.20,.20,-.82,1.76,"Sage")
        b.box(left,right,-.225,.225,-.20,.45,"Stone")
        b.box(left-.035,right+.035,-.26,.26,1.76,1.86,"Cap")
    for x in (-1.81,1.81):
        b.box(x-.28,x+.28,-.33,.33,-.83,3.26,"Render")
        b.box(x-.32,x+.32,-.36,.36,-.23,.44,"Stone")
        for ht in (.45,2.84,3.17):
            b.box(x-.31,x+.31,-.36,.36,ht,ht+.07,"Cap")
    b.box(-2.12,2.12,-.32,.32,2.99,3.37,"Render")
    b.box(-2.22,2.22,-.42,.42,3.34,3.47,"Sage")
    b.sign(0,-.34,3.16,1.10,.28,"Gate")
    b.build()
    b=Batch("OpenedDoubleGate",root)
    for direction in (-1,1):
        hinge=direction*1.48
        def leaf(t,z):
            return (hinge-direction*t*.24,.20+t*.97,z)
        for z in (.23,1.10,1.93):
            b.tube(leaf(0,z),leaf(1.35,z),.035,"Iron",8)
        for j in range(10):
            t=.04+j*1.26/9
            b.tube(leaf(t,.23),leaf(t,1.96),.020 if j not in (0,9) else .035,"Iron")
        for j in range(5):
            t=.23+j*.20
            b.tube(leaf(t,.31),leaf(t+.14,.51),.014,"Rail",8)
        for z in (.39,1.64):
            b.tube((hinge,.10,z),(hinge,.10,z+.13),.064,"Rail")
        a=leaf(1.17,1.0)
        b.tube((a[0]+direction*.055,a[1],.90),(a[0]+direction*.055,a[1],1.13),.024,"Rail")
    b.build()


def field(root):
    b=Batch("CourtSurfaces",root)
    b.box(-14,14,-1.4,32,-.42,-.014,"Flags")
    b.box(-11.4,11.4,3.9,22.3,-.014,-.003,"Runoff")
    b.box(-9.6,9.6,5.60,20.60,-.003,0,"Court")
    def line(a,d,width=.07):
        x,y=a
        u,v=d
        L=math.hypot(u-x,v-y)
        dx=(v-y)*width/2/L
        dy=(x-u)*width/2/L
        b.face([(x+dx,y+dy,.009),(u+dx,v+dy,.009),(u-dx,v-dy,.009),(x-dx,y-dy,.009)],"Paint")
    def arc(x,y,r,a,end,n):
        point=lambda angle:(x+r*math.cos(angle),y+r*math.sin(angle))
        for i in range(n):
            line(point(a+(end-a)*i/n),point(a+(end-a)*(i+1)/n))
    for y in (5.68,20.52):
        line((-9.51,y),(9.51,y))
    for x in (-9.51,0.,9.51):
        line((x,5.68),(x,20.52))
    cy=13.1
    arc(0,cy,1.68,0,math.tau,72)
    for k in (-1,1):
        base=k*9.51
        inner=k*5.46
        for y in (cy-1.64,cy+1.64):
            line((base,y),(inner,y))
        line((inner,cy-1.64),(inner,cy+1.64))
        a=math.pi/2 if k==1 else -math.pi/2
        arc(inner,cy,1.64,a,a+math.pi,36)
        arc(base,cy,5.64,a,a+math.pi,52)
    for x in (-12.5,12.5):
        for y in range(2,23,2):
            b.box(x-.14,x+.14,y,y+1.94,-.012,.004,"Iron")
            for j in range(10):
                b.box(x-.12,x+.12,y+j*.19,y+j*.19+.07,.004,.009,"Rail")
    b.build()


def ball_goals(root):
    b=Batch("BasketballHoopsAndNets",root)
    cy=13.1
    for k in (-1,1):
        base=k*10.60
        board=k*8.98
        rim=k*8.65
        b.box(base-.24,base+.24,cy-.39,cy+.39,0,.16,"Cap")
        b.tube((base,cy,.16),(base,cy,2.80),.115,"Iron",12)
        b.tube((base,cy,2.19),(board,cy,3.04),.085,"Sage")
        b.tube((base,cy,2.72),(board,cy,3.38),.065,"Iron")
        b.box(board-.04,board+.04,cy-.88,cy+.88,2.87,3.90,"Paint")
        for z in (3.06,3.45):
            b.box(board-k*.066-.012,board-k*.066+.012,cy-.31,cy+.31,z,z+.04,"Rim")
        for y in (cy-.31,cy+.31):
            b.box(board-k*.067-.012,board-k*.067+.012,y,y+.04,3.06,3.48,"Rim")
        for j in range(24):
            a=math.tau*j/24
            az=math.tau*(j+1)/24
            p=(rim+.235*math.cos(a),cy+.235*math.sin(a),3.05)
            end=(rim+.235*math.cos(az),cy+.235*math.sin(az),3.05)
            b.tube(p,end,.018,"Rim",8)
            if j%2==0:
                for d in (-1,1):
                    angle=a+d*.29
                    b.tube(p,(rim+.126*math.cos(angle),cy+.126*math.sin(angle),2.68),.009,"Paint",6)
    b.build()


def school(root):
    b=Batch("ClassroomWing",root)
    b.box(-12.7,12.7,26.0,31.50,-.2,10.05,"Render")
    for x0,x1 in ((-12.72,-10.74),(10.72,12.72)):
        b.box(x0,x1,23.90,26.05,-.2,10.00,"Brick")
    for k in range(3):
        floor=3.22*k
        b.box(-12.84,12.84,23.76,26.3,floor-.11,floor+.12,"Cap")
        if k:
            b.box(-10.77,10.77,23.85,24.00,floor+.14,floor+.61,"Sage")
            for x in [i*.57 for i in range(-18,19)]:
                b.tube((x,23.94,floor+.6),(x,23.94,floor+1.13),.018,"Iron",6)
            b.tube((-10.78,23.94,floor+1.14),(10.78,23.94,floor+1.14),.030,"Iron")
        for col in range(6):
            x=-9.27+col*3.64
            b.box(x-1.32,x+1.32,25.83,26.01,floor+.66,floor+2.72,"Recess")
            for j in range(3):
                left=x-1.23+j*.82
                b.box(left,left+.77,25.80,25.85,floor+.76,floor+2.55,"Glass")
                b.box(left,left+.77,25.77,25.80,floor+1.99,floor+2.025,"Rail")
            b.box(x-1.38,x+1.38,25.70,26.03,floor+.61,floor+.70,"Cap")
        for x in (-10.74,-7.18,-3.56,0,3.65,7.22,10.74):
            b.box(x-.13,x+.13,23.82,24.10,floor,floor+3.22,"Render")
        b.box(-12.83,12.83,23.70,26.10,floor+2.99,floor+3.19,"Sage")
    b.box(-12.96,12.96,23.62,31.72,9.67,10.16,"Cap")
    b.box(-12.87,12.87,23.75,31.63,10.15,10.45,"Sage")
    # The wing shares world space with the neighbouring street. Give all three public-facing
    # elevations their own brick returns, recessed-looking sash, drip and window reveals.
    for level in range(3):
        z = 3.22*level
        for x in (-9.9,-6.6,-3.3,0.0,3.3,6.6,9.9):
            b.box(x-.98,x+.98,31.48,31.57,z+.91,z+2.44,"Recess")
            for offset in (-.43,.43):
                b.box(x+offset-.39,x+offset+.39,31.565,31.61,z+1.00,z+2.32,"Glass")
            b.box(x-1.06,x+1.06,31.48,31.71,z+.84,z+.95,"Cap")
        for side in (-1,1):
            def side_box(near,far,left,right,bottom,top,material):
                x0,x1=sorted((side*near,side*far))
                b.box(x0,x1,left,right,bottom,top,material)
            for y in (27.3,29.95):
                side_box(12.67,12.77,y-.74,y+.74,z+.95,z+2.4,"Recess")
                side_box(12.76,12.79,y-.66,y+.66,z+1.04,z+2.29,"Glass")
                side_box(12.77,12.82,y-.025,y+.025,z+1.04,z+2.29,"Rail")
                side_box(12.66,12.94,y-.82,y+.82,z+.85,z+.96,"Cap")
    for x in (-12.46,12.46):
        b.tube((x,31.57,.04),(x,31.57,9.75),.072,"Rail",10)
    b.sign(0,23.64,6.42,3.30,.82,"Building")
    b.sign(-11.74,23.84,1.82,1.63,.41,"Yard")
    b.build()


def edges(root):
    b=Batch("CourtyardEnclosure",root)
    for x in (-13.65,13.65):
        b.box(x-.17,x+.17,.1,30,-.36,2.22,"Render")
        b.box(x-.23,x+.23,.1,30,2.22,2.34,"Cap")
        for y in (1,5,9,13,17,21,25,29):
            b.box(x-.24,x+.24,y-.17,y+.17,-.30,2.45,"Brick")
    for lo,hi in ((-13.74,-5.4),(4.1,13.74)):
        b.box(lo,hi,-.17,.17,-.36,1.76,"Sage")
        b.box(lo,hi,-.22,.22,1.76,1.86,"Cap")
    rng=random.Random(2417)
    for x,y in ((-11.9,3.0),(11.9,3.0),(-11.95,20.9),(11.95,20.9)):
        b.box(x-.77,x+.77,y-.80,y+.80,0,.37,"Brick")
        b.box(x-.81,x+.81,y-.84,y+.84,.37,.46,"Cap")
        b.box(x-.61,x+.61,y-.64,y+.64,.46,.48,"Timber")
        b.tube((x,y,.47),(x-.11,y,2.56),.11,"Timber",12,.068)
        for j in range(10):
            a=rng.uniform(0,math.tau)
            xx=x+math.cos(a)*rng.uniform(.32,.92)
            yy=y+math.sin(a)*rng.uniform(.32,.92)
            z=rng.uniform(2.65,3.47)
            b.tube((x-.08,y,1.95),(xx,yy,z),.041,"Timber",7,.023)
            for l in range(8):
                ang=l*math.tau/8+a
                side=Vector((math.cos(ang),math.sin(ang),0))
                tang=Vector((-side.y,side.x,0))
                p=Vector((xx,yy,z))
                mid=p+side*.32+Vector((0,0,.20))
                tip=p+side*.65+Vector((0,0,-.03))
                b.face((p,mid-tang*.22,tip,mid+tang*.22),"Leaves")
                b.face((mid+tang*.22,tip,mid-tang*.22,p),"Leaves")
    for x in (-8.2,8.2):
        for side in (-1,1):
            xx=x+side*.84
            b.box(xx-.11,xx+.11,21.95,22.4,0,.43,"Stone")
        for j in range(4):
            b.box(x-1.17,x+1.17,21.93+j*.13,22.04+j*.13,.43,.51,"Timber")
    b.build()


def build(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    load_finishes(out/"textures")
    gateway=group("Gateway")
    campus=group("Campus")
    gate(gateway)
    field(campus)
    ball_goals(campus)
    school(campus)
    edges(campus)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                view=area.spaces.active.region_3d
                eye=Vector((4,-8,5))
                target=Vector((0,16,2))
                view.view_location=target
                view.view_rotation=(target-eye).to_track_quat("-Z","Y")
                view.view_distance=(target-eye).length
                area.spaces.active.shading.color_type="TEXTURE"
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(out/"school-court.blend"),compress=True)
    bpy.ops.export_scene.gltf(filepath=str(out/"school-court.glb"),export_format="GLB",
                              export_yup=True,export_tangents=True,export_animations=False,
                              export_cameras=False,export_lights=False)


if __name__=="__main__":
    build(Path(sys.argv[-1]).resolve())
