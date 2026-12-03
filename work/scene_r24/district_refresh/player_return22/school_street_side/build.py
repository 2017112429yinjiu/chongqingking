"""Build the two inhabited levels of the fictional school, in real game-world ENU metres."""
from pathlib import Path
import json
import math
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "school_court"))
from mesh import Batch, MATERIALS

SITE = json.loads((HERE / "site.json").read_text())
COURT = SITE["court"]
ANGLE = math.atan2(COURT["longitudinal_axis_enu"][1], COURT["longitudinal_axis_enu"][0])
EX = Vector((math.cos(ANGLE), math.sin(ANGLE), 0.))
EY = Vector((-math.sin(ANGLE), math.cos(ANGLE), 0.))
UP = Vector((0., 0., 1.))


class Placed(Batch):
    def __init__(self, name, origin=(0., 0., 0.), angle=0.):
        super().__init__(name, None)
        self.origin = origin
        self.angle = angle

    def build(self):
        obj = super().build()
        obj.location = self.origin
        obj.rotation_euler.z = self.angle
        return obj


def field():
    origin = tuple(COURT["origin_enu"])
    length, width = COURT["length"], COURT["width"]
    base = Placed("COL_LowerYardSportDeck", origin, ANGLE)
    base.box(0, length, 0, width, -2.63, -.071, "Stone")
    base.box(0, length, 0, width, -.071, -.010, "Runoff")
    base.box(.25, length-.25, .26, width-.26, -.010, 0., "Court")
    base.build()
    ink = Placed("LowerYardCourtLines", origin, ANGLE)

    def line(a, b, thick=.09):
        p, q = Vector((*a,.006)), Vector((*b,.006))
        t = q-p
        across = Vector((-t.y,t.x,0.)).normalized()*thick/2
        ink.face((p-across,q-across,q+across,p+across), "Paint")

    for a,b in [((.45,.45),(length-.45,.45)), ((.45,width-.47),(length-.45,width-.47)),
                ((.45,.45),(.45,width-.47)), ((length-.45,.45),(length-.45,width-.47)),
                ((8.15,.45),(8.15,width-.47))]:
        line(a,b)
    goals = Placed("LowerYardBaskets", origin, ANGLE)
    for centre in (2.24,12.30):
        end = width-.50
        for side in (-1,1):
            line((centre+side*1.36,end),(centre+side*1.36,end-3.55))
        line((centre-1.36,end-3.55),(centre+1.36,end-3.55))
        for radius,cy in [(1.36,end-3.55),(2.07,end-.20)]:
            for k in range(48):
                a=math.pi+math.pi*k/48
                b=math.pi+math.pi*(k+1)/48
                line((centre+radius*math.cos(a),cy+radius*math.sin(a)),
                     (centre+radius*math.cos(b),cy+radius*math.sin(b)),.083)
        post_y = width-.11
        board_y = width-.84
        goals.box(centre-.255,centre+.255,post_y-.23,post_y+.15,.005,.15,"Cap")
        goals.tube((centre,post_y,.15),(centre,post_y,3.40),.101,"Iron",12)
        for h in (2.59,3.03):
            goals.tube((centre,post_y,h),(centre,board_y,h+.34),.051,"Rail",10)
        goals.box(centre-.84,centre+.84,board_y-.055,board_y+.035,2.91,3.87,"Paint")
        for left,right,low,high in [(-.32,.32,3.09,3.134),(-.32,.32,3.46,3.503),
                                   (-.32,-.28,3.09,3.50),(.28,.32,3.09,3.50)]:
            goals.box(centre+left,centre+right,board_y-.068,board_y-.056,low,high,"Rim")
        cy = board_y-.31
        for i in range(32):
            a,b=math.tau*i/32,math.tau*(i+1)/32
            p=(centre+.225*math.cos(a),cy+.225*math.sin(a),3.04)
            q=(centre+.225*math.cos(b),cy+.225*math.sin(b),3.04)
            goals.tube(p,q,.018,"Rim",8)
            if i%2==0:
                for s in (-1,1):
                    goals.tube(p,(centre+.135*math.cos(a+s*.34),cy+.135*math.sin(a+s*.34),2.71),.010,"Paint",6)
    ink.build()
    goals.build()
    edge = Placed("COL_LowerYardRailAndKerb", origin, ANGLE)
    # The street-side threshold stays open. Stone kerbs and socketed steel rails protect the exposed high edges.
    for a,b in [((.10,.10),(length-.12,.10)),((length-.12,.10),(length-.12,width-1.42)),
                ((.10,.10),(.10,2.22))]:
        a,b = Vector((*a,0.)),Vector((*b,0.))
        count=math.ceil((b-a).length/1.48)
        for i in range(count+1):
            q=a.lerp(b,i/count)
            edge.box(q.x-.081,q.x+.081,q.y-.081,q.y+.081,-.016,.075,"Cap")
            edge.tube(q+UP*.065,q+UP*.99,.033,"Iron",10)
        for h,rad in ((.34,.022),(.65,.024),(.99,.039)):
            edge.tube(a+UP*h,b+UP*h,rad,"Iron",10)
        if abs(a.x-b.x)<.02:
            edge.box(a.x-.085,a.x+.085,min(a.y,b.y),max(a.y,b.y),-.024,.095,"Stone")
        else:
            edge.box(min(a.x,b.x),max(a.x,b.x),a.y-.085,a.y+.085,-.024,.095,"Stone")
    edge.build()


def classrooms():
    # The occupied ground arcade straddles the original terrace approach. It stays open at the historic walk's centre.
    origin=SITE["upper_origin_enu"]
    body=Placed("COL_StreetClassroomWing",origin)
    windows=Placed("StreetClassroomWindowBays",origin)
    rails=Placed("StreetClassroomArcadeRails",origin)
    x0,x1=-11.2,10.9
    front,wall,rear=-1.04,1.03,4.20
    levels=6
    storey=3.18
    for x in (-10.97,-7.35,-3.76,3.72,7.10,10.65):
        # The lower portico opens onto the bridge. Its transfer beam carries the window grid above.
        foot_x = 4.78 if x==3.72 else x
        if foot_x != x:
            body.box(foot_x-.145,foot_x+.145,front-.04,front+.24,-.6,storey,"Render")
            body.box(x-.18,foot_x+.18,front-.08,front+.28,storey-.28,storey+.07,"Render")
            body.box(x-.145,x+.145,front-.04,front+.24,storey,storey*levels,"Render")
        else:
            body.box(x-.145,x+.145,front-.04,front+.24,-.6,storey*levels,"Render")
        body.box(foot_x-.20,foot_x+.20,front-.10,front+.30,-.32,.54,"Stone")
    # A return at each end gives the wing depth from the oblique street, and protects the ground arcade.
    for x in (x0,x1-.30):
        body.box(x,x+.30,front,rear,-.42,levels*storey,"Brick")
    for k in range(1,levels):
        h=k*storey
        body.box(x0-.15,x1+.15,front-.24,rear+.05,h-.18,h+.065,"Cap")
        body.box(x0+.30,x1-.30,wall,rear,h+.065,h+storey-.18,"Render")
        body.box(x0+.25,x1-.25,front-.01,front+.12,h+.06,h+.48,"Sage")
        rails.tube((x0+.24,front+.045,h+1.035),(x1-.24,front+.045,h+1.035),.042,"Iron",10)
        rails.tube((x0+.24,front+.045,h+.745),(x1-.24,front+.045,h+.745),.023,"Rail",10)
        for i in range(40):
            x=x0+.42+i*.545
            rails.tube((x,front+.047,h+.48),(x,front+.047,h+1.035),.019,"Rail",6)
        for x in (-8.9,-5.30,-1.7,1.9,5.50,8.8):
            windows.box(x-1.18,x+1.18,wall-.15,wall,h+.73,h+2.66,"Recess")
            for j in range(3):
                xj=x-1.106+j*.74
                windows.box(xj,xj+.674,wall-.183,wall-.148,h+.81,h+2.56,"Glass")
                windows.box(xj,xj+.674,wall-.197,wall-.183,h+1.99,h+2.026,"Rail")
            windows.box(x-1.25,x+1.25,wall-.28,wall+.02,h+.66,h+.74,"Cap")
        for x in (x0-.045,x1+.045):
            for y in (1.04,2.85):
                windows.box(x-.046,x+.046,y-.55,y+.55,h+1.0,h+2.47,"Recess")
                windows.box(x-.051,x+.051,y-.47,y+.47,h+1.08,h+2.38,"Glass")
    top=levels*storey
    body.box(x0-.35,x1+.35,front-.46,rear+.27,top-.18,top+.12,"Cap")
    body.box(x0-.23,x1+.23,front-.35,rear+.18,top+.12,top+.41,"Sage")
    for x in (x0-.07,x1+.07):
        rails.tube((x,rear-.20,.0),(x,rear-.20,top+.05),.075,"Iron",10)
    body.build()
    windows.build()
    rails.build()


def platform(batch,a,b,width,depth,finish="Flags"):
    a,b=Vector(a),Vector(b)
    axis=Vector((b.x-a.x,b.y-a.y,0.)).normalized()
    r=Vector((axis.y,-axis.x,0.))*width/2
    p,q,s,t=a-r,a+r,b+r,b-r
    batch.face((p,q,s,t),finish)
    bottom=[v-UP*depth for v in (p,q,s,t)]
    batch.face(bottom[::-1],"Render")
    for i,v in enumerate((p,q,s,t)):
        j=(i+1)%4
        batch.face((v,bottom[i],bottom[j],(p,q,s,t)[j]),"Cap")


def bridge():
    routes=SITE["sports_link"]
    floor=Placed("COL_LowerYardGalleryWalk")
    trim=Placed("LowerYardCoveredLinkIronwork")
    guard=Placed("COL_LowerYardGalleryRails")
    bearing=Placed("COL_LowerYardLinkBearings")
    # A continuous folded ramp is used for physics. Stair noses on the two flights follow that slope.
    for section in routes["sections"]:
        a,b=Vector(section["a"]),Vector(section["b"])
        width=section.get("width",1.76)
        kind=section["type"]
        platform(floor,a,b,width,.46 if kind=="bridge" else .22)
        along=Vector((b.x-a.x,b.y-a.y,0.)).normalized()
        normal=Vector((-along.y,along.x,0.))
        length=Vector((b.x-a.x,b.y-a.y,0.)).length
        if kind=="stairs":
            num=math.ceil(abs(b.z-a.z)/.153)
            for j in range(num):
                pa=a.lerp(b,j/num)
                pb=a.lerp(b,(j+1)/num)
                pa.z=pb.z=max(pa.z,pb.z)+.009
                platform(trim,pa,pb,width-.04,.041,"Flags")
                lip=pa if b.z>a.z else pb
                trim.tube(lip-normal*(width/2-.03),lip+normal*(width/2-.03),.016,"Cap",8)
        if kind in ("stairs","bridge"):
            for sign in (-1,1):
                side=normal*sign*(width/2-.04)
                for h,rad in ((.61,.022),(1.03,.035)):
                    guard.tube(a+side+UP*h,b+side+UP*h,rad,"Iron",10)
                count=math.ceil(length/1.15)
                for idx in range(count+1):
                    p=a.lerp(b,idx/count)+side
                    guard.tube(p,p+UP*1.03,.028,"Iron",8)
                if kind=="bridge":
                    for h in (-.10,-.45):
                        trim.tube(a+side+UP*h,b+side+UP*h,.10,"Iron",10)
    for x,y,base,top in routes["piers"]:
        bearing.box(x-.34,x+.34,y-.43,y+.43,base,top-.19,"Render")
        bearing.box(x-.49,x+.49,y-.53,y+.53,base,base+.32,"Stone")
        bearing.box(x-.54,x+.54,y-.58,y+.58,top-.25,top,"Cap")
    cap=routes["transverse_bearing"]
    platform(bearing,cap["a"],cap["b"],cap["width"],cap["depth"],"Render")
    # Each two-flight landing is a real slab spanning the ends of both runs.
    for x0,x1,y0,y1,h in routes["landings"]:
        floor.box(x0,x1,y0,y1,h-.28,h+.004,"Flags")
    floor.build()
    trim.build()
    guard.build()
    bearing.build()
    street_apron()



def make_apron_finish():
    """Joint spacing is 0.60 by 0.30 m at the mesh builder's 1.80 m UV repeat."""
    material = MATERIALS["Flags"].copy()
    material.name = "ApronPavers"
    size = 512
    y, x = np.mgrid[:size,:size]
    row = np.floor((y+.5)*6/size).astype(int)
    u = (x+.5)*3/size + (row%2)*.5
    col = np.floor(u).astype(int)%3
    v = (y+.5)*6/size
    joint = np.minimum(np.minimum(u%1,1-u%1)*.60, np.minimum(v%1,1-v%1)*.30)
    height = np.clip((joint-.003)/.007,0,1)
    blocks = np.array([[.96,1.02,1.01],[1.04,.97,1.01],[1,.95,1.04],[1.03,1.01,.98],[.97,1.03,.99],[1.02,.98,1.04]])
    for node in material.node_tree.nodes:
        if node.type != "TEX_IMAGE":
            continue
        source = node.image
        is_normal = any(edge.to_node.type=="NORMAL_MAP" for edge in node.outputs["Color"].links)
        sw, sh = source.size
        pixels = np.empty(sw*sh*4, dtype=np.float32)
        source.pixels.foreach_get(pixels)
        tile = pixels.reshape(sh,sw,4)[(y*sh//size)%sh,(x*sw//size)%sw].copy()
        if is_normal:
            tile[:,:,0] = np.clip(tile[:,:,0] - (np.roll(height,-1,axis=1)-np.roll(height,1,axis=1))*.14,0,1)
            tile[:,:,1] = np.clip(tile[:,:,1] - (np.roll(height,-1,axis=0)-np.roll(height,1,axis=0))*.14,0,1)
        else:
            tile[:,:,:3] *= ((.52+.48*height)*blocks[row,col])[:,:,None]
        target = bpy.data.images.new("ApronPavers-N.png" if is_normal else "ApronPavers.png",width=size,height=size,alpha=False)
        target.colorspace_settings.name=source.colorspace_settings.name
        target.file_format="PNG"
        target.pixels.foreach_set(tile.ravel())
        target.update()
        target.pack()
        node.image = target
    MATERIALS[material.name] = material


def street_apron():
    spec = SITE["apron"]
    cols, rows = spec["columns_u"], spec["rows_v"]
    base = COURT["origin_enu"][2]
    mesh = Placed("COL_LowerYardStreetThreshold", tuple(COURT["origin_enu"]), ANGLE)
    upper, lower = [], []
    for j, v in enumerate(rows):
        upper.append([])
        lower.append([])
        for i, u in enumerate(cols):
            old_ground = spec["measured_ground_m"][j][i]
            across = min(1., max(0., (u - cols[0]) / (-.05 - cols[0])))
            along = min(1., max(0., (v - rows[0]) / (4.60 - rows[0])))
            tied = old_ground + spec["ground_allowance_m"]
            surface = tied + across * along * (spec["deck_edge_m"] - tied)
            upper[j].append((u, v, surface-base))
            lower[j].append((u, v, min(old_ground-.13, surface-.15)-base))
    for j in range(len(rows)-1):
        for i in range(len(cols)-1):
            # Split the twisted paving along a consistent diagonal so the render and collision use the same planes.
            a, b, c, d = upper[j][i], upper[j][i+1], upper[j+1][i+1], upper[j+1][i]
            mesh.face([a,b,c], "ApronPavers")
            mesh.face([a,c,d], "ApronPavers")
            mesh.face([lower[j+1][i],lower[j+1][i+1],lower[j][i+1],lower[j][i]], "Stone")
    perimeter = ([(0,i) for i in range(len(cols))]
                 + [(j,len(cols)-1) for j in range(1,len(rows))]
                 + [(len(rows)-1,i) for i in reversed(range(len(cols)-1))]
                 + [(j,0) for j in reversed(range(1,len(rows)-1))])
    for k,(j,i) in enumerate(perimeter):
        jj,ii = perimeter[(k+1)%len(perimeter)]
        mesh.face([upper[j][i],lower[j][i],lower[jj][ii],upper[jj][ii]], "Stone")
    mesh.build()


def build(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    source=HERE.parent/"school_court/school-court.blend"
    names={"Flags","Stone","Cap","Iron","Rail","Render","Brick","Sage","Recess","Glass","Runoff","Court","Paint","Rim"}
    with bpy.data.libraries.load(str(source),link=False) as (given,used):
        assert names <= set(given.materials)
        used.materials=sorted(names)
    MATERIALS.update({m.name:m for m in used.materials})
    make_apron_finish()
    field()
    classrooms()
    bridge()
    bpy.context.scene.unit_settings.system="METRIC"
    for area in bpy.context.screen.areas:
        if area.type=="VIEW_3D":
            view=area.spaces.active.region_3d
            q=Vector((70,166.6,41));p=Vector((65,224,54.5))
            view.view_location=p;view.view_distance=(q-p).length;view.view_rotation=(p-q).to_track_quat("-Z","Y")
            area.spaces.active.shading.color_type="TEXTURE"
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.file.pack_all()
    out.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/"street-side-campus.blend"),compress=True)
    bpy.ops.export_scene.gltf(filepath=str(out/"street-side-campus.glb"),export_format="GLB",export_yup=True,
                              export_tangents=True,export_animations=False,export_cameras=False,export_lights=False)

if __name__=="__main__":
    build(Path(sys.argv[-1]).resolve())
