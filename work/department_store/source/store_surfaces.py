"""World-registered tile cuts, department print mounts and moulded merchandise."""
import math
import random

PITCH=.64


def tile_random(i,j,floor):
    return random.Random(((i+513)*73856093)^((j+257)*19349663)^(floor*83492791))


def tiled_surface(mesh,x0,x1,z0,z1,y):
    level=round(y/4.2)
    for i in range(math.floor(x0/PITCH),math.ceil(x1/PITCH)):
        for j in range(math.floor(z0/PITCH),math.ceil(z1/PITCH)):
            ox,oz=i*PITCH,j*PITCH
            rng=tile_random(i,j,level)
            u,v=rng.random(),rng.random()
            angle=rng.randrange(4)*math.pi/2+rng.gauss(0,.035)
            ca,sa=math.cos(angle),math.sin(angle)
            scale=.82+rng.gauss(0,.035)
            # The strips exactly partition the slab, including fragments at atrium cuts.
            for xa,xb,za,zb,mat in [(0,PITCH-.006,0,PITCH-.006,"terrazzo"),(PITCH-.006,PITCH,0,PITCH,"tile joint"),(0,PITCH-.006,PITCH-.006,PITCH,"tile joint")]:
                a,b=max(x0,ox+xa),min(x1,ox+xb)
                c,d=max(z0,oz+za),min(z1,oz+zb)
                if b-a<.00001 or d-c<.00001: continue
                pts=[(a,y,c),(a,y,d),(b,y,d),(b,y,c)]
                uv=[(u+((x-ox)*ca-(z-oz)*sa)*scale,v+((x-ox)*sa+(z-oz)*ca)*scale) for x,_,z in pts]
                mesh(pts,[(0,1,2,3)],mat,[uv])


def tile_tone(i,j,level):
    rng=tile_random(i,j,level)
    # Warm abrasion in traffic corridors and a little retained soil outside them.
    x,z=(i+.5)*PITCH,(j+.5)*PITCH
    aisle=((-20,6.5),(12,6.6),(-3,-1.6))[level]
    wear=math.exp(-.5*((x-aisle[0])/9)**2-.5*((z-aisle[1])/1.2)**2)
    lum=max(.67,min(.99,rng.gauss(.86,.045)+.065*wear))
    warmth=max(-.055,min(.055,rng.gauss(.012,.018)))
    return (min(1,lum+warmth),lum,max(0,lum-warmth),1)


def rounded_case(mesh,x,y,z,rings,mat):
    """Each moulding ring is (height, width, depth, corner radius)."""
    pts=[]
    for h,w,d,r in rings:
        for sx,sz,start in [(1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)]:
            for k in range(5):
                a=math.radians(start+k*22.5)
                pts.append((x+sx*(w/2-r)+r*math.cos(a),y+h,z+sz*(d/2-r)+r*math.sin(a)))
    faces=[tuple(range(20)),tuple(reversed(range(len(pts)-20,len(pts))))]
    faces.extend((a+i,a+i+20,a+(i+1)%20+20,a+(i+1)%20) for a in range(0,len(pts)-20,20) for i in range(20))
    mesh(pts,faces,mat)


def cooler(mesh,box,rod,x,y,z):
    rounded_case(mesh,x,y,z,[(0,.60,.415,.05),(.035,.65,.46,.055),(.105,.665,.473,.06),(.405,.682,.486,.06),(.432,.66,.47,.055)],"wares")
    rounded_case(mesh,x,y,z,[(.411,.673,.48,.05),(.426,.70,.51,.062),(.467,.70,.51,.062),(.492,.668,.472,.055)],"ink_blue")
    for s in (-1,1):
        rod((x+s*.26,y+.32,z+.241),(x+s*.26,y+.443,z+.249),.016,"brass",12)
        rod((x+s*.104,y+.49,z),(x+s*.104,y+.524,z),.014,"tinplate",12)
    rod((x-.106,y+.524,z),(x+.106,y+.524,z),.016,"radio bezel",16)
    for h in (.10,.125):
        rounded_case(mesh,x,y,z,[(h,.668,.477,.06),(h+.012,.670,.48,.06)],"radio trim")
    box(x,y+.222,z+.244,.18,.064,.003,"ink_blue")
    box(x,y+.246,z+.247,.12,.012,.003,"wares")


def folded_carton(mesh,box,x,y,z,w,h,d):
    rounded_case(mesh,x,y,z,[(0,w*.97,d*.96,.016),(.035,w,d,.014),(h-.043,w,d,.014),(h-.012,w*.98,d*.978,.022)],"carton")
    for s in (-1,1):
        box(x+s*w*.247,y+h-.014,z,w*.49,.012,d*.974,"carton")
    box(x,y+h-.002,z,w*.112,.004,d*.98,"tape")
    box(x,y+h*.69,z+d*.5,w*.11,h*.27,.004,"tape")
    box(x-w*.23,y+h*.30,z+d*.5,w*.31,h*.27,.005,"wares")
    for k in range(7):
        box(x-w*(.36-k*.035),y+h*.34,z+d*.5+.003,w*(.008+(k%3)*.006),h*.13,.003,"ink_blue")
    for dx in (.20,.29):
        cx=x+w*dx
        box(cx,y+h*.25,z+d*.5+.002,.012,h*.17,.002,"radio trim")
        mesh([(cx-.022,y+h*.40,z+d*.5+.005),(cx+.022,y+h*.40,z+d*.5+.005),(cx,y+h*.48,z+d*.5+.005)],[(0,1,2)],"radio trim")


def print_face(mesh,tile,points):
    u,v=(tile%3)/3,1-(tile//3+1)/2
    mesh(points,[(0,1,2,3)],"shop_prints",[[(u+a/3,v+b/2) for a,b in [(.005,.005),(.995,.005),(.995,.995),(.005,.995)]]])


def prints(section,item,mesh,box):
    section("16 Shop bills and noticeboards")
    # Each origin is surveyed on an opaque wall; the horizontal axis is the
    # reader's right. Projecting paper corners stay inside the frame depth.
    mounts=[
        ("Appliance demonstration",0,(12.887,1.40,2.45),(-1,0),1.00,1.41),
        ("New deliveries",4,(13.115,1.49,3.52),(1,0),.68,.95),
        ("Receiving circular",3,(13.115,1.40,2.64),(1,0),.75,1.05),
        ("Entrance radio bill",0,(-29.1,1.32,5.006),(0,-1),.86,1.21),
        ("Tea counter bill",1,(16.24,5.56,3.895),(0,1),.94,1.32),
        ("Tea room window bill",1,(18,5.65,11.885),(0,-1),1.05,1.47),
        ("Tea room evening edition",5,(17.14,5.64,11.885),(0,-1),.56,.79),
        ("Luggage window display",2,(18.15,9.75,11.885),(0,-1),1.08,1.52),
        ("Reading room edition",5,(-6.08,9.80,11.885),(0,-1),.80,1.12),
        ("Reading room supplement",3,(-5.17,9.76,11.885),(0,-1),.69,.97),
    ]
    for k,(name,tile,(x,y,z),(nx,nz),w,h) in enumerate(mounts):
        item("Wall paper - "+name)
        def p(u,v,depth):
            return (x+nz*u+nx*depth,y+v,z-nx*u+nz*depth)
        def mount(u,v,depth,width,height,thick,mat):
            xx,yy,zz=p(u,v,depth)
            box(xx,yy,zz,width if nz else thick,height,thick if nz else width,mat)
        mount(0,-.025,.014,w+.05,h+.05,.021,"wood" if tile<3 else "carton")
        for frac in (0,1):
            mount(0,h*frac-.022,.033,w+.066,.030,.027,"wood" if tile<3 else "frame")
        uv0=(tile%3)/3
        uv1=1-(tile//3+1)/2
        rows=[(0,.041,.010),(.12,.030,.002),(.49,.032,0),(.51,.030,0),(1,.030,0)]
        for (v0,e0,c0),(v1,e1,c1) in zip(rows,rows[1:]):
            for u0,u1 in [(0,.08),(.08,.92),(.92,1)]:
                points=[]; uv=[]
                for u,v,e,c in [(u0,v0,e0,c0),(u1,v0,e0,c0),(u1,v1,e1,c1),(u0,v1,e1,c1)]:
                    points.append(p((u-.5)*w,v*h,e+(c if u==k%2 else 0)))
                    uv.append((uv0+(.003+.994*u)/3,uv1+(.003+.994*v)/2))
                mesh(points,[(0,1,2,3)],"shop_prints",[uv])
        for side in (-1,1): mount(side*w*.43,h-.032,.034,.023,.019,.012,"brass")
        # Wainscot protrudes farther than the plaster. Mount on the room side
        # of both, without crossing the window or adjacent door bay.
        base=math.floor((y+.1)/4.2)*4.2
        if tile in (0,1,2,4,5):
            width=min(2.78,w*2.45)
            verts=[p(u,v+base-y,.031) for u,v in [(-width/2,.06),(width/2,.06),(width/2,.78),(-width/2,.78)]]
            us=[(0,0),(1,0),(1,1),(0,1)]
            if k%2: us=[(1-u,v) for u,v in us]
            mesh(verts,[(0,1,2,3)],"wall scuffs",[us])
