"""Place marks and small set dressing in store coordinates, in metres."""
import math
import random


def tile_uv(tile,u,v):
    # v runs downward from the top of the printed page.
    return ((tile%4+.012+.976*u)/4,1-(tile//4+.012+.976*v)/4)


def furnish(section,item,mesh,box,rod,hit):
    section("10 Daily use and closing shift")
    rng=random.Random(120603)

    def project(x,y,z,angle,u,v,lift=0):
        a=math.radians(angle)
        return (x+u*math.cos(a)-v*math.sin(a),y+lift,z+u*math.sin(a)+v*math.cos(a))

    def mark(tile,x,y,z,w,d,angle=0,mirror=False,mat=None):
        coords=[(0,0),(0,1),(1,1),(1,0)]
        points=[project(x,y+.004,z,angle,(u-.5)*w,(v-.5)*d) for u,v in coords]
        mesh(points,[(0,1,2,3)],mat or ("spilled water" if tile in (3,6) else "ground traces"),
             [[tile_uv(tile,1-u if mirror else u,v) for u,v in coords]])

    def wall(tile,x,y,z,w,h,direction):
        # Angle points along the horizontal axis of the finished wall face.
        coords=[(0,1),(1,1),(1,0),(0,0)]
        points=[project(x,y,z,direction,(u-.5)*w,0,(1-v)*h) for u,v in coords]
        mesh(points,[(0,1,2,3)],"ground traces",[[tile_uv(tile,u,v) for u,v in coords]])

    def paper(tile,x,y,z,w,d,angle,curl=.014):
        # A bent corner and a dog-ear catch light even on the dull brown floor.
        coords=[(.03,.04),(.49,.015),(.95,.035),(.985,.71),(.82,.98),(.05,.97),(.43,.55)]
        lifts=[.001,.002,.003,curl*.28,curl,.003,curl*.32]
        faces=[(i,6,(i+1)%6) for i in range(6)]
        mesh([project(x,y+.004,z,angle,(u-.5)*w,(v-.5)*d,lifts[i]) for i,(u,v) in enumerate(coords)],
             faces,"printed scraps",[[tile_uv(tile,*coords[j]) for j in f] for f in faces])

    def cabbage_leaf(x,y,z,length,width,angle,rise,kind):
        # Five cross-folds per rib. Torn lobes on opposite sides do not line up.
        pts=[]; uv=[]; faces=[]
        for j,rad in enumerate((.055,.19,.37,.47,.53,.47,.49,.37,.25,.025)):
            t=j/9
            for k in range(5):
                side=(k-2)/2
                reach=width*side*rad*rng.uniform(.89,1.09)
                curl=(abs(side)**1.65)*width*(.06+.16*math.sin(t*math.pi))*(.7+.3*math.cos(j*2.4+k))
                lift=rise*t**1.28+length*.040*math.sin(t*math.pi)+curl
                pts.append(project(x,y,z,angle,reach,-t*length,lift))
                uv.append(tile_uv(12+kind,.5+side*.47,1-t))
            if j:
                for k in range(4):
                    i=(j-1)*5+k
                    faces.append((i,i+1,i+6,i+5))
        mesh(pts,faces,"printed scraps",[[uv[i] for i in f] for f in faces])

    item("Receiving - vegetable tray on the scale bench")
    x,z=16.5,9.8
    box(x,.88,z,1.01,.055,.65,"wood")
    for dx in (-.47,.47):
        for dz in (-.285,.285):
            box(x+dx,.935,z+dz,.055,.27,.055,"wood")
    for h in (.965,1.08):
        for dz in (-.308,.308): box(x,h,z+dz,1.0,.077,.027,"wood")
        for dx in (-.485,.485): box(x+dx,h,z,.03,.077,.62,"wood")
    for i,(dx,dz) in enumerate(((-.275,-.12),(.05,-.135),(.285,.125),(-.205,.13))):
        for j in range(14):
            a=j*137+i*63
            length=.145+.085*(1-j/14)
            cabbage_leaf(x+dx,.938+j*.01,z+dz,length,.235-j*.005,a,.19+j*.003,(2 if j>6 else (0 if j%4 else 1)))
    hit(x,1.08,z,1.01,.40,.65)
    paper(8,18.57,.88,9.55,.21,.155,-8)
    item("Receiving - dropped outer leaves and trolley turn")
    for dx,dz,length,w,a,k in ((-.39,.42,.27,.22,38,0),(-.24,.77,.20,.14,-67,1),(.18,.93,.28,.20,136,0),
                                (.39,1.35,.18,.13,201,2),(-.51,.17,.17,.12,121,1),(.72,1.69,.12,.09,70,0)):
        cabbage_leaf(x+dx,.006,z-dz,length,w,a,.012,k)
    mark(0,16.68,0,9.19,2.71,1.15,3)
    mark(2,18.44,0,7.55,1.48,4.70,25)
    mark(2,19.05,0,3.15,1.24,3.68,-12,True)
    wall(5,13.121,.26,5.53,1.76,.42,-90)
    wall(5,21.878,.17,8.35,1.06,.32,90)

    item("Packing - torn corrugate, strapping and transfer slip")
    paper(10,29.58,0,-2.94,.41,.26,-18,.032)
    paper(8,28.93,0,-2.68,.18,.22,17,.023)
    paper(10,29.83,0,-3.12,.11,.25,44)
    paper(8,29.72,.896,-3.235,.17,.12,6)
    # Open packing band, folded back on itself where it was cut from a carton.
    for x,z,a in ((29.37,-2.66,-19),(28.24,8.13,63)):
        path=[(-.24,-.10,.001),(-.11,-.13,.002),(.12,-.09,.015),(.21,.03,.068),(.12,.13,.032),(-.04,.13,.003),(-.17,.08,.004)]
        pts=[project(x,.008,z,a,u,v+dv,h) for u,v,h in path for dv in (-.007,.007)]
        mesh(pts,[(i,i+1,i+3,i+2) for i in range(0,len(pts)-2,2)],"tape")
    mark(2,28.07,0,-1.94,1.30,3.95,53)
    mark(2,27.31,0,7.57,1.58,3.25,-39)
    mark(7,29.25,.001,-2.98,2.70,1.37,19)
    mark(0,28.75,0,8.23,3.39,1.67,3)
    mark(0,16.37,0,-8.06,3.21,1.29,-7)

    item("Entrance - umbrella drips and drying shoe treads")
    for x,y,z,a in [(-30.65,0,2.47,-31),(-30.68,4.2,-6.37,-12)]:
        mark(3,x,y,z,1.31,.83,a)
        mark(6,x+.35,y+.002,z+.19,1.13,.89,a+17)
        for i in range(6):
            xx=x+.51+i*.38
            zz=z+.28+i*.20+(.095 if i%2 else -.105)
            mark(1,xx,y+.002,zz,.375,.46,116+4*i+(7 if i%2 else -7),bool(i%2),
                 ("ground traces","fading tread","last tread")[i//2])
    for x,y,z,w,d,a in [(-22.05,0,11.12,2.19,1.03,-1.3),(-26.13,4.2,-11.10,1.84,.87,2.5)]:
        mark(15,x,y+.002,z,w,d,a,mat="printed scraps")
        for i in range(23):
            u=rng.choice((-1,1))*w*rng.uniform(.42,.49)
            start=project(x,y+.007,z,a,u,d*.49)
            end=project(x,y+.006,z,a,u+rng.uniform(-.011,.013),d*.5+rng.uniform(.017,.052))
            rod(start,end,.0023,"carton",4)
    # Dirt retains in the walked edge of each threshold and beside the benches.
    for x,y,z,w,d,a in [(-22,0,11.65,3.43,1.05,0),(-26,4.2,-11.55,3.82,1.12,2),
                        (-30.54,0,.56,2.87,.74,0),(28,4.2,9.03,3.01,1.07,-2),
                        (27.8,4.2,-10.48,3.04,.95,3)]:
        mark(0,x,y,z,w,d,a)

    item("Sales - stock tickets, cabinet dust and sweeping")
    for x,z in [(-15,8.5),(-8,8.5),(-1,8.5),(6,8.5),(-15,4.4),(-8,4.4),(-1,4.4),(6,4.4)]:
        mark(0,x+rng.uniform(-.7,.7),0,z-.52,rng.uniform(2.7,4.1),rng.uniform(.66,1.04),rng.uniform(-3,3))
    for x,z,w,a in [(-15.64,7.59,.175,16),(-15.87,7.84,.089,-28),(-6.46,4.09,.13,47),(4.53,-4.83,.13,-9)]:
        paper(11,x,0,z,w,w*.72,a)
    for x,z in [(-13,-5.06),(-5,-5.09),(4,-5.12),(-14,-10.45),(4,-10.48)]:
        mark(0,x,0,z,4.94,1.13,2)
    for x,z,a in [(-11.9,6.85,28),(-4.9,2.62,164),(2.14,-4.02,11),(-22.82,1.68,67),(12.21,7.69,85)]:
        mark(7,x,0,z,2.28,1.37,a)

    item("Tea room - newspaper, tea rings and split melon seeds")
    for x,z,a in [(-7,-4.8,18),(1,-9,-13),(-15,-9,4),(8,-4.8,-31)]:
        mark(4,x+.34,4.97,z+.19,.24,.23,a)
        mark(4,x+.49,4.971,z+.09,.19,.19,a+59)
    paper(9,-6.63,4.97,-4.50,.51,.32,-8,.041)
    paper(9,1.46,4.97,-8.92,.31,.21,11,.012)
    # Split black-and-cream sunflower husks, mostly kept in one pile by the reader.
    for i in range(22):
        on_table=i<16
        x=(-7.25 if on_table else -7.56)+rng.uniform(-.12,.12)
        z=(-4.54 if on_table else -4.08)+rng.uniform(-.072,.072)*(1 if on_table else 3)
        y=4.975 if on_table else 4.205
        a=rng.randrange(360)
        pts=[project(x,y,z,a,u,v,h) for u,v,h in [(-.018,0,0),(-.003,.006,0),(.018,.002,0),(.002,-.005,0),(0,0,.004)]]
        mesh(pts,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],"frame")
        rod(pts[0],pts[4],.0014,"carton",4)
    for x,z in [(-7,-4.8),(1,-9),(-15,-9),(8,-4.8),(-15,-4.8)]:
        mark(5,x-.94,4.2,z+.27,.86,.49,23)
        mark(5,x+.94,4.2,z-.17,.63,.39,-19)
    for x,z,a in [(-12.3,-3.65,-28),(-19.5,-9.36,3),(-3.4,-2.91,176),(7.21,.69,118),(17.3,5.12,1)]:
        mark(7,x,4.2,z,2.47,1.17,a)

    item("Wash room - damp cloth, rinse splashes and drying tides")
    for x,z,w,d,a in [(16.85,9.92,1.30,1.04,19),(17.97,9.88,1.63,.99,-31),(19.46,10.0,.79,.70,18)]:
        mark(3,x,4.2,z,w,d,a)
        mark(6,x+.14,4.202,z-.33,w*1.22,d*1.25,a+15)
    mark(7,17.59,4.2,9.16,3.01,1.24,161)
    # A flush slot drain and a narrow drying run connect the two splash zones.
    mark(3,17.46,4.203,9.68,1.11,.28,157)
    box(17.52,4.207,9.62,.44,.007,.235,"tinplate")
    for i in range(12):
        box(17.32+i*.036,4.2142,9.62,.017,.0015,.17,"frame")
    for x in (16.81,18.02): wall(6,x,5.15,11.839,.79,.49,180)
    # Cotton dishcloth over the edge; thin red woven stripes follow the folds.
    profile=[(10.53,4.988),(10.36,4.993),(10.207,4.986),(10.185,4.965),(10.19,4.84),(10.185,4.73)]
    def cloth_point(dx,j):
        zz,yy=profile[j]
        ripple=.012*math.sin(dx*72+j*.4)
        return (18.77+dx,yy+(ripple if j<4 else dx*.049),zz+(ripple if j>=3 else dx*.08))
    for k in range(18):
        left=-.18+k*.02
        pts=[cloth_point(dx,j) for j in range(len(profile)) for dx in (left,left+.02)]
        faces=[(j,j+2,j+3,j+1) for j in range(0,len(pts)-2,2)]
        mesh(pts,faces,"cloth stripe" if k in (2,4,14) else "dishcloth")

    item("Wash room - enamel pail under the sink")
    # Visible through the legs of the existing solid workbench.
    x,z=16.39,10.55
    for radius,height,upper,top,mat in [(.163,0,.184,.045,"ink_blue"),(.184,.045,.222,.325,"wares"),
                                        (.222,.325,.226,.34,"ink_blue"),(.216,.337,.181,.068,"wares")]:
        pts=[(x+r*math.cos(i*math.tau/28),4.2+h,z+r*math.sin(i*math.tau/28))
             for h,r in [(height,radius),(top,upper)] for i in range(28)]
        mesh(pts,[(i,28+i,28+(i+1)%28,(i+1)%28) for i in range(28)],mat)
    prev=(x-.219,4.506,z)
    for i in range(1,15):
        a=math.pi*i/14
        curr=(x-.219*math.cos(a),4.506+.24*math.sin(a),z-.03*math.sin(a))
        rod(prev,curr,.006,"tinplate")
        prev=curr

    item("Circulation - edge dust, repeated turns and old notice glue")
    for x,y,z,w,d,a in [
        (-20.7,0,9.86,2.6,1.1,32),(-24.8,0,-2.8,3.3,1.1,2),(24.3,0,-2.82,2.8,1.16,-2),
        (-25,4.2,-9.28,3.4,.75,2),(24,4.2,-9.28,2.9,.8,1),(-19.92,4.2,1.57,2.57,.75,-3),
        (6.29,4.2,1.74,5.84,.73,1),(10.51,4.2,6.6,6.86,.76,89),
        (-15.9,0,1.8,1.55,.95,28),(8.2,0,1.78,1.37,.89,-22)]:
        mark(0,x,y,z,w,d,a)
    # Repeated handling and peeling of price lists beside the low duty window.
    for x,h,z,w,d in [(-28.53,1.16,5.005,.38,.31),(-27.92,1.42,5.005,.24,.21)]:
        wall(5,x,h,z,w,d,180)
        for dx,dy in [(-.34,.86),(.36,.12)]:
            box(x+dx*w,h+dy*d,z-.007,.046,.054,.002,"tape")

    item("Market - repair slips, reading marks and wrapping trimmings")
    for x,z,w,d,a in [(-16.1,-4.68,4.8,.96,2),(-25.2,8.17,4.1,.77,-2),
                        (-6.7,2.47,3.8,.87,3),(1.9,2.45,3.9,.76,-4),
                        (16.6,6.0,3.9,1.12,3),(28.1,5.04,3.55,.82,-6),
                        (-26.3,-2.87,2.9,.94,8),(24.9,-2.78,2.86,.92,-5)]:
        mark(0,x,8.4,z,w,d,a)
    mark(2,23.93,8.4,4.62,1.39,3.6,-37)
    for tile,x,z,w,d,a in [(8,-17.4,-4.58,.18,.13,12),(11,-17.54,-4.42,.096,.076,-27),
                            (9,-7.46,1.41,.29,.19,-21),(11,1.29,1.63,.11,.07,43),
                            (10,29.51,5.11,.37,.22,-12),(8,29.73,5.29,.18,.12,26)]:
        paper(tile,x,8.4,z,w,d,a)
    paper(9,18.48,4.2,2.28,.31,.20,17)
    for x,z,a in [(8.35,-7.67,28),(8.58,-7.62,-17)]:
        paper(11,x,0,z,.14,.09,a)
