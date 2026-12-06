"""Large shop fittings, in metres. Coordinates are east, height, south."""
import math
from paired_layout import register


def build(section, start_item, mesh, box, rod, turned, hit, floor_stock, mug):
    section("11 Sales furniture and service bays")
    signs=[]
    fabrics=("bolt_indigo","bolt_madder","bolt_jade","bolt_ochre")

    def item(name):
        start_item("Store fitting - "+name)

    def fascia(title,x,bottom,z,width,height):
        box(x,bottom,z,width,height,.085,"frame",True)
        for y in (bottom+.026,bottom+height-.035):
            box(x,y,z,width-.075,.008,.09,"brass")
        for side,angle in ((1,0),(-1,math.pi)):
            signs.append((title,(x,bottom+height*.13,z+side*.049),height*1.35,angle))

    def lattice(x,y,z,width,height):
        for dx in (-width/2,width/2):
            box(x+dx,y,z,.078,height,.088,"wood",True)
        for dy in (0,height-.075):
            box(x,y+dy,z,width,.075,.083,"wood",True)
        # An open central light with smaller geometric fretwork along the edges.
        for dx in (-.37,-.29,.29,.37):
            box(x+width*dx,y+.07,z,.026,height-.14,.038,"wood")
        for dy in (.17,.80):
            box(x,y+height*dy,z,width-.08,.025,.042,"wood")
        for dx in (-.19,0,.19):
            for start,end in ((.07,.17),(.80,.94)):
                box(x+width*dx,y+height*start,z,.022,height*(end-start),.034,"wood")
        # The gaps in the fretwork are narrower than a player. A thin panel
        # covers its bars only where there is dense joinery.
        for dx in (-.35,.35):
            box(x+width*dx,y+.10,z,width*.105,height-.20,.021,"weave",True)

    item("Piece goods - double sided bolt counter")
    x,z=-12.80,.70
    box(x,0,z,4.32,.13,1.16,"frame",True)
    box(x,.13,z,4.42,.60,1.27,"wood",True)
    for side in (-1,1):
        front=z+side*.641
        for i in range(6):
            xx=x+(i-2.5)*.70
            box(xx,.21,front,.65,.40,.025,"rubbed_edge")
            box(xx,.49,front+side*.022,.18,.021,.032,"brass")
        box(x,.735,z+side*.41,4.54,.085,.63,"wood",True)
    for dx in (-2.10,0,2.10):
        box(x+dx,.73,z,.092,1.45,.17,"wood",True)
    for height in (.89,1.43):
        box(x,height,z,4.42,.085,.83,"wood",True)
        for i in range(4):
            for side in (-1,1):
                xx=x+(i-1.5)*1.045
                yy=height+.227
                zz=z+side*.28
                mat=fabrics[(i+(0 if side<0 else 2)+(1 if height>1 else 0))%4]
                rod((xx-.476,yy,zz),(xx+.476,yy,zz),.143,mat,24)
                rod((xx-.492,yy,zz),(xx+.492,yy,zz),.049,"carton",16)
                hit(xx,yy,zz,.952,.272,.272)
                if height>1:
                    # Draped samples face each aisle; wavy hems reveal the
                    # checked fabric at standing eye height.
                    verts=[]
                    for j in range(10):
                        offset=(j/9-.5)*.74
                        fold=.020*math.cos(j*math.pi/2)
                        for d,h in ((.09,.109),(.148,.012),(.183,-.31+.016*math.sin(j))):
                            verts.append((xx+offset,yy+h,zz+side*(d+fold)))
                    faces=[(j*3+k,j*3+k+1,j*3+k+4,j*3+k+3) for j in range(9) for k in (0,1)]
                    mesh(verts,faces,mat)
    fascia("花布绸缎",x,2.18,z,4.48,.36)

    item("Tailoring - skirt form and hanging sample lengths")
    x,z=-5.74,.79
    box(x,0,z,2.43,.13,1.06,"wood",True)
    box(x,.13,z,2.48,.045,1.09,"rubbed_edge",True)
    xx=x-.54
    turned(xx,.175,z,[(0,.26),(.058,.24),(.12,.083),(.64,.047)],"wood",24)
    def dress_form(rings,mat):
        pts=[(xx+w*math.cos(i*math.tau/32),h,z+d*math.sin(i*math.tau/32))
             for h,w,d in rings for i in range(32)]
        faces=[(j*32+i,(j+1)*32+i,(j+1)*32+(i+1)%32,j*32+(i+1)%32)
               for j in range(len(rings)-1) for i in range(32)]
        faces.append(tuple(reversed(range(len(pts)-32,len(pts)))))
        mesh(pts,faces,mat)
    dress_form([(.64,.33,.25),(.67,.32,.25),(.96,.245,.20),(1.15,.21,.16),(1.27,.16,.13)],"bolt_madder")
    dress_form([(1.25,.165,.136),(1.35,.19,.15),(1.49,.236,.177),(1.61,.225,.143),
                (1.68,.217,.119),(1.73,.087,.079),(1.80,.078,.067)],"dishcloth")
    turned(xx,1.795,z,[(0,.076),(.028,.067),(.058,.028),(.074,.024)],"brass",18)
    hit(xx,1.16,z,.42,1.22,.29)
    for dx in (.00,1.07):
        box(x+dx,.175,z-.15,.074,1.83,.074,"wood",True)
    rod((x-.07,1.98,z-.15),(x+1.14,1.98,z-.15),.033,"brass")
    for j,mat in enumerate(("bolt_indigo","bolt_ochre","bolt_jade")):
        xx=x+.19+j*.33
        points=[]
        for k in range(9):
            u=(k/8-.5)*.28
            fold=.018*math.sin(k*1.75)
            for h,v in ((1.63,-.19),(1.994,-.18),(2.015,-.148),(1.985,-.11),(.72+j*.105,-.076+fold)):
                points.append((xx+u,h,z+v+fold))
        mesh(points,[(k*5+n,k*5+n+1,k*5+n+6,k*5+n+5) for k in range(8) for n in range(4)],mat)

    def face_ring(cx,cy,cz,w,h,depth,mat):
        # Square tubes have rounded, convex faces. Retain a dark bezel on
        # every side of the slightly green CRT glass.
        pts=[]
        for scale,dz in ((1,0),(.97,.018),(.85,depth*.70),(.42,depth*.96),(.04,depth)):
            for j in range(32):
                angle=j*math.tau/32
                co,si=math.cos(angle),math.sin(angle)
                pts.append((cx+w*.5*scale*math.copysign(abs(co)**.60,co),
                            cy+h*.5*scale*math.copysign(abs(si)**.60,si),cz+dz))
        faces=[(k*32+j,k*32+(j+1)%32,(k+1)*32+(j+1)%32,(k+1)*32+j)
               for k in range(4) for j in range(32)]
        faces.append(tuple(range(128,160)))
        mesh(pts,faces,mat)

    def television(x,y,z,w,h):
        d=w*.53
        box(x,y,z,w*.82,.065,d*.83,"frame",True)
        box(x,y+.065,z,w,h,d,"wood",True)
        face=z+d*.5
        box(x,y+.105,face,w*.945,h-.082,.025,"radio trim")
        cx=x-w*.115
        cy=y+.065+h*.52
        face_ring(cx,cy,face+.016,w*.665,h*.81,.040,"radio bezel")
        face_ring(cx,cy,face+.048,w*.604,h*.72,.047,"tube glass")
        for dy in (.62,.81):
            xx=x+w*.355
            yy=y+.065+h*dy
            rod((xx,yy,face+.010),(xx,yy,face+.057),w*.052,"brass",18)
            rod((xx,yy,face+.053),(xx,yy,face+.07),w*.041,"radio bezel",18)
            box(xx,yy+.002,face+.071,.012,.025,.004,"wares")
        for line in range(7):
            box(x+w*.335,y+.17+line*h*.035,face+.019,w*.175,.008,.012,"radio bezel")

    item("Wireless - television showroom console")
    x,z=1.72,.58
    box(x,0,z,4.12,.13,1.13,"frame",True)
    box(x,.13,z,4.26,.63,1.24,"wood",True)
    box(x,.76,z,4.43,.079,1.34,"rubbed_edge",True)
    for i in range(4):
        xx=x+(i-1.5)*1.00
        box(xx,.21,z+.625,.93,.45,.031,"radio trim")
        for k in range(9):
            box(xx-.38+k*.094,.245,z+.647,.024,.38,.018,"wood")
    for dx,w,h in [(-1.37,1.07,.77),(-.04,1.21,.85),(1.37,1.06,.75)]:
        television(x+dx,.839,z+.14,w,h)
    for dx in (-2.06,2.06):
        box(x+dx,.83,z-.47,.083,1.62,.09,"wood",True)
    fascia("家用电器",x,2.13,z-.47,4.22,.36)

    item("Haberdashery - treadle machine window platform")
    x,z=-10.51,11.14
    box(x,0,z,3.82,.16,1.15,"wood",True)
    box(x,.16,z,3.90,.045,1.18,"rubbed_edge",True)
    for xx in (x-.93,x+.93):
        for side in (-1,1):
            leg=xx+side*.48
            rod((leg,.215,z-.28),(leg,.926,z+.13),.036,"radio bezel")
            rod((leg,.215,z+.28),(leg,.926,z-.13),.036,"radio bezel")
            box(leg,.205,z,.081,.046,.67,"frame",True)
        box(xx,.915,z,1.37,.078,.70,"wood",True)
        rod((xx-.49,.47,z),(xx+.49,.47,z),.03,"frame")
        for j in range(8):
            box(xx-.22+j*.062,.33,z+.01,.023,.033,.29,"frame")
        box(xx,.994,z,.88,.035,.35,"radio bezel")
        # Bent cast arm, needle bar, balance wheel and its leather drive belt.
        for a,b,r in [((.30,1.04),(.30,1.34),.083),((.30,1.34),(.19,1.39),.082),
                      ((.19,1.39),(-.22,1.39),.064),((-.22,1.39),(-.31,1.32),.067),
                      ((-.31,1.32),(-.31,1.18),.059)]:
            rod((xx+a[0],a[1],z),(xx+b[0],b[1],z),r,"radio bezel",16)
        rod((xx-.31,1.19,z),(xx-.31,1.04,z),.010,"tinplate")
        for j in range(24):
            a,b=j*math.tau/24,(j+1)*math.tau/24
            start=(xx+.408,1.34+.126*math.cos(a),z+.126*math.sin(a))
            end=(xx+.408,1.34+.126*math.cos(b),z+.126*math.sin(b))
            rod(start,end,.014,"brass")
            if j%4==0: rod((xx+.408,1.34,z),start,.007,"tinplate")
        for dz in (-.115,.115):
            rod((xx+.41,.48,z+dz),(xx+.41,1.34,z+dz),.006,"wood")
        hit(xx,1.23,z, .92,.47,.34)

    for title,x,z in [("针织百货",-8,8.5),("搪瓷日用",6,4.4)]:
        item("Island canopy "+title)
        for dx in (-2.10,2.10):
            for dz in (-.51,.51):
                box(x+dx,0,z+dz,.065,2.26,.065,"wood",True)
                box(x+dx,.95,z+dz,.072,.065,.072,"brass")
            box(x+dx,2.19,z,.10,.088,1.13,"wood")
        for dz in (-.52,.52):
            box(x,2.21,z+dz,4.31,.093,.088,"wood",True)
        for dx in (-1.82,-.77,.77,1.82): box(x+dx,2.23,z,.065,.043,1.08,"wood")
        fascia(title,x,2.27,z,2.48,.30)

    item("Left luggage - enamel parcel lockers")
    x,z=-28.22,4.48
    box(x,0,z,3.77,.15,.81,"radio bezel",True)
    box(x,.15,z,3.85,1.98,.83,"locker paint",True)
    for i in range(7):
        for row in range(3):
            xx=x+(i-3)*.535
            yy=.186+row*.641
            box(xx,yy,z-.425,.509,.606,.024,"frame")
            box(xx,yy+.014,z-.447,.482,.577,.025,"locker paint")
            box(xx,yy+.38,z-.466,.15,.071,.012,"brass")
            box(xx,yy+.393,z-.473,.116,.041,.004,"wares")
            box(xx+.154,yy+.23,z-.469,.024,.115,.033,"radio bezel")
            for line in range(3):
                box(xx,yy+.10+line*.024,z-.463,.26,.008,.008,"frame")
    fascia("寄存处",x,2.12,z,3.87,.27)

    for name,x,z,width in [("Weighing reserve",17.56,-5.35,4.95),("Loading reserve",29.05,-7.45,4.52)]:
        item("High pallet rack - "+name)
        depth=1.57
        for dx in (-width/2,0,width/2):
            for dz in (-depth/2,depth/2):
                box(x+dx,0,z+dz,.15,.059,.16,"radio bezel")
                box(x+dx,.059,z+dz,.077,3.16,.08,"frame",True)
            for y in (.37,1.73):
                rod((x+dx,y,z-.77),(x+dx,y+1.22,z+.77),.021,"frame")
                rod((x+dx,y,z+.77),(x+dx,y+1.22,z-.77),.021,"frame")
        for level,h in enumerate((.18,1.35,2.46)):
            box(x,h,z,width,.09,depth,"wood",True)
            for dz in (-.80,.80):
                box(x,h-.04,z+dz,width+.09,.13,.055,"rack enamel",True)
            for bay in (-1,1):
                xx=x+bay*width*.25
                if level==1 and bay==1 and name=="Loading reserve":
                    continue
                w=width*.43
                box(xx,h+.09,z,w,.083,1.26,"wood",True)
                if level==0 and bay==-1:
                    # The low pallet takes loose incoming stock and a player-sized vacancy.
                    continue
                for col in (-1,1):
                    if level==2 and bay==1 and col==-1:
                        continue
                    cx=xx+col*w*.246
                    bottom=h+.173
                    height=(.62,.81,.55)[(level+(1 if col>0 else 0))%3]
                    box(cx,bottom,z,w*.455,height,1.08,"carton",True)
                    for dx in (-.26,.26):
                        box(cx+w*dx*.64,bottom,z+.543,.033,height,.005,"tape")
                        box(cx+w*dx*.64,bottom+height,z,.033,.005,1.08,"tape")
                    box(cx-.15,bottom+.18,z+.546,.19,.11,.008,"wares")
    cages=[((16.15,-3.55,0),(16.94,-3.60,0)),((27.64,-5.65,0),(18.80,-3.60,0))]
    for i,(first,second) in enumerate(cages):
        x,z,_=first
        name="Goods lift roll cage "+str(i+1)
        item(name)
        register(floor_stock,"Store fitting - "+name,0,first,second)
        for dx in (-.59,.59):
            for dz in (-.42,.42):
                rod((x+dx-.045,.115,z+dz),(x+dx+.045,.115,z+dz),.115,"radio bezel",14)
                box(x+dx-.045,.12,z+dz,.03,.13,.07,"tinplate")
        box(x,.204,z,1.42,.12,1.04,"frame",True)
        for dx in (-.69,.69):
            for dz in (-.49,.49): box(x+dx,.324,z+dz,.043,1.57,.043,"tinplate")
            for j in range(6): box(x+dx,.33,z-.42+j*.165,.015,1.50,.015,"tinplate")
            for h in (.59,1.13,1.85): box(x+dx,h,z,.026,.035,1.00,"tinplate")
            hit(x+dx,1.10,z,.043,1.57,1.00)
        for j in range(10):
            box(x-.64+j*.142,.33,z-.49,.015,1.50,.018,"tinplate")
        for h in (.59,1.13,1.85): box(x,h,z-.49,1.40,.035,.027,"tinplate")
        hit(x,1.10,z-.49,1.41,1.57,.044)
        for row in range(2-i):
            for dx in (-.31,.31):
                box(x+dx,.324+row*.40,z,.56,.40,.74,"carton",True)
                box(x+dx,.721+row*.40,z,.06,.007,.74,"tape")

    item("Gallery - tea merchant's long bar")
    x,y,z=-25.38,4.2,2.79
    box(x,y,z,5.08,.14,1.13,"frame",True)
    box(x,y+.14,z,5.23,.83,1.22,"wood",True)
    box(x,y+.97,z,5.43,.105,1.38,"wood",True)
    for i in range(6):
        xx=x+(i-2.5)*.84
        box(xx,y+.22,z+.619,.76,.66,.022,"frame")
        box(xx,y+.265,z+.637,.67,.565,.021,"weave")
    for dx in (-2.47,2.47):
        box(x+dx,y+1.075,z-.49,.13,1.42,.13,"wood",True)
    fascia("山城茶庄",x,y+2.35,z-.49,5.19,.37)
    for dx in (-2.06,2.06): lattice(x+dx,y+1.075,z-.49,.68,1.31)
    for i in range(4):
        xx=x+(i-1.5)*.93
        turned(xx,y+1.075,z-.03,[(0,.175),(.055,.216),(.35,.24),(.49,.185),(.54,.16)],"wares",28)
        for h,r in ((.13,.227),(.38,.232)):
            turned(xx,y+1.075+h,z-.03,[(0,r),(.020,r)],"ink_blue",28)
        turned(xx,y+1.605,z-.03,[(0,.168),(.042,.174),(.068,.09),(.095,.046)],"wood",24)
        hit(xx,y+1.38,z-.03,.47,.61,.47)

    for name,x,z,mat in [("East I",13.55,-9.18,"bolt_jade"),("East II",18.37,-9.18,"bolt_indigo"),
                         ("West gallery",-26.18,8.81,"bolt_madder")]:
        item("Window tea booth - "+name)
        y=4.2
        for side in (-1,1):
            zz=z+side*.85
            box(x,y,zz,2.69,.39,.50,"wood",True)
            box(x,y+.39,zz,2.77,.096,.57,mat,True)
            back=z+side*1.12
            box(x,y+.40,back,2.79,.69,.116,"wood",True)
            box(x,y+.55,back-side*.07,2.58,.43,.055,mat)
            box(x,y+1.09,back,2.87,.061,.17,"rubbed_edge",True)
            if side<0: lattice(x,y+1.151,back,2.69,.83)
        for dx in (-.77,.77):
            box(x+dx,y,z,.19,.70,.41,"wood",True)
        box(x,y+.70,z,2.15,.084,.69,"wood",True)
        for dx in (-.52,.44): mug(x+dx,y+.784,z+.05)

    for i,x in enumerate((-11.38,-3.18)):
        item("Tea room freestanding divider "+str(i+1))
        z=-8.25
        for dx in (-.83,.83):
            box(x+dx,4.2,z,.31,.083,.64,"wood",True)
        box(x,4.283,z,1.8,.66,.13,"wood",True)
        box(x,4.38,z+.073,1.56,.46,.022,"weave")
        lattice(x,4.943,z,1.74,1.09)

    item("Tea room - wall dresser for loose tea")
    x,y,z=-5.49,4.2,-11.35
    box(x,y,z,4.75,.12,.86,"frame",True)
    box(x,y+.12,z,4.90,.80,.91,"wood",True)
    box(x,y+.92,z,5.01,.087,1.0,"rubbed_edge",True)
    for i in range(7):
        for row in range(2):
            xx=x+(i-3)*.675
            yy=y+.19+row*.342
            box(xx,yy,z+.459,.632,.302,.032,"radio trim")
            box(xx,yy+.125,z+.484,.18,.071,.022,"brass")
            box(xx,yy+.139,z+.497,.133,.039,.005,"wares")
    box(x,y+1.01,z-.36,4.81,1.56,.072,"wood",True)
    for dx in (-2.40,-.80,.80,2.40):
        box(x+dx,y+1.01,z,.083,1.61,.73,"wood",True)
        box(x+dx,y+1.01,z+.35,.104,1.61,.089,"rubbed_edge")
    for h in (1.57,2.16):
        box(x,y+h,z,4.83,.060,.67,"wood",True)
    for i in range(9):
        xx=x+(i-4)*.53
        for row,base in enumerate((1.007,1.630)):
            rings=[(0,.117),(.045,.15),(.30,.158),(.368,.117),(.398,.11)]
            turned(xx,y+base,z+.012,rings,"tea_tin" if (i+row)%3 else "wares",24)
            turned(xx,y+base+.398,z+.012,[(0,.115),(.030,.123),(.047,.10)],"brass",24)
            hit(xx,y+base+.222,z+.012,.288,.445,.288)
    # Arched timber valances join the three bays above the upper shelf.
    for bay in (-1,0,1):
        cx=x+bay*1.60
        pts=[]
        for j in range(17):
            t=j/16
            xx=cx+(t-.5)*1.53
            pts.extend([(xx,y+2.61,z+.35),(xx,y+2.29+.18*math.sin(t*math.pi),z+.35)])
        mesh(pts,[(j,j+1,j+3,j+2) for j in range(0,32,2)],"wood")
    box(x,y+2.59,z,5.00,.12,.85,"wood",True)
    fascia("茗茶",x,y+2.33,z+.37,1.12,.30)

    item("Gallery - slatted waiting settle")
    x,y,z=-12.49,4.2,-.38
    for dx in (-1.88,-.65,.65,1.88):
        box(x+dx,y,z,.13,.44,.55,"frame",True)
        box(x+dx,y+.38,z-.25,.081,.70,.082,"frame")
    for k in range(5):
        box(x,y+.44,z-.22+k*.105,4.13,.051,.093,"wood",True)
    for h in (.64,.79,.94):
        box(x,y+h,z-.266,4.13,.105,.064,"wood",True)
    for dx in (-1.99,1.99):
        rod((x+dx,y+.47,z+.20),(x+dx,y+.69,z+.20),.023,"frame")
        rod((x+dx,y+.69,z+.20),(x+dx,y+.69,z-.25),.025,"brass")

    item("Function room - nested tabletops on a transport stand")
    x,y,z=28.76,4.2,2.71
    for dx in (-1.13,1.13):
        for dz in (-.40,.40):
            rod((x+dx-.048,y+.12,z+dz),(x+dx+.048,y+.12,z+dz),.12,"radio bezel",14)
    box(x,y+.22,z,2.72,.12,1.06,"frame",True)
    for dx in (-1.23,1.23):
        rod((x+dx,y+.33,z-.47),(x+dx,y+1.89,z+.05),.033,"frame")
        rod((x+dx,y+.33,z+.47),(x+dx,y+1.89,z+.05),.033,"frame")
    for k in range(5):
        zz=z-.35+k*.155
        box(x,y+.34,zz,2.32,1.38,.093,"wood",True)
        box(x,y+1.72,zz,2.35,.037,.105,"rubbed_edge")
        for dx in (-1.05,1.05):
            box(x+dx,y+.45,zz+.061,.045,1.13,.034,"tinplate")
        box(x,y+.45,zz+.061,2.09,.039,.035,"tinplate")

    item("Wash room - floor standing hot water boiler")
    x,y,z=20.98,4.2,10.72
    turned(x,y,z,[(0,.55),(.10,.57),(.17,.47),(.28,.44),(.32,.49),(1.69,.49),(1.80,.43),(1.89,.27)],"locker paint",40)
    hit(x,y+.93,z,.88,1.86,.88)
    for h in (.32,1.63):
        turned(x,y+h,z,[(0,.492),(.04,.502),(.064,.494)],"brass",36)
    for dx in (-.28,.28):
        rod((x+dx,y+.66,z-.38),(x+dx,y+.66,z-.63),.031,"brass")
        rod((x+dx-.08,y+.72,z-.53),(x+dx+.08,y+.72,z-.53),.017,"flask_red")
    rod((x,y+1.86,z),(x,y+2.43,z),.091,"tinplate")
    rod((x,y+2.43,z),(x,y+2.72,z+.28),.091,"tinplate")
    rod((x,y+2.72,z+.28),(x,y+2.72,11.90),.091,"tinplate")
    return signs
