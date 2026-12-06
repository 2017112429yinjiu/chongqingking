"""Clock repair, stationery and travel goods on the public third floor."""
import math
from disguise_stock import shelf_bay


def furnish(section,item,mesh,box,rod,turned,table,hit,bays):
    section("15 Stationery, travel and clock department")
    signs=[]
    floor=8.4

    def fixture(name):
        item("Market - "+name)

    def title(text,x,y,z,w,h=.43):
        box(x,y,z,w,h,.094,"frame",True)
        box(x,y+.024,z,w-.09,.018,.103,"brass")
        signs.append((text,(x,y+.083,z+.053),h*1.02,0))
        signs.append((text,(x,y+.083,z-.053),h*1.02,math.pi))

    def folio(x,y,z,w,h,colour):
        box(x,y,z,w,h,.114,colour)
        box(x,y+h*.26,z+.058,w*.63,h*.46,.006,"wares")
        for dy,scale in ((.55,.49),(.47,.40),(.40,.50)):
            box(x,y+h*dy,z+.062,w*scale,.013,.004,"ink_blue")
        box(x-w*.40,y+.015,z+.058,.015,h-.033,.006,"brass")

    def bookstand(x,y,z,w,name,heading):
        fixture(name)
        box(x,y,z,w,.12,1.05,"frame",True)
        for dx in (-w*.45,0,w*.45):
            box(x+dx,y+.12,z,.085,1.44,.93,"wood",True)
        for level in range(3):
            h=y+.20+level*.455
            box(x,h,z,w,.064,1.02,"wood",True)
            for side in (-1,1):
                box(x,h+.062,z+side*.48,w,.082,.046,"rubbed_edge")
                for j in range(int(w/.57)):
                    if (j+level*2+(side+1))%6==0: continue
                    xx=x-w/2+.43+j*.54
                    hh=.265+.046*((j+level)%3)
                    mat=("ink_blue","flask_red","stove glaze","carton")[(j+level+side)%4]
                    if name.startswith("Ground"):
                        for k in range(2):
                            spool=xx-.095+k*.19
                            yy=h+.074
                            turned(spool,yy,z+side*.31,[(0,.081),(.022,.081),(.026,.061),
                                   (.156,.061),(.163,.081),(.182,.081)],"bamboo",14)
                            turned(spool,yy+.034,z+side*.31,[(0,.071),(.116,.071)],mat,14)
                    elif name.startswith("Tea room"):
                        # Folded newspapers hang over rods, with the masthead facing the aisle.
                        rod((xx-.212,h+.32,z+side*.30),(xx+.212,h+.32,z+side*.30),.017,"bamboo")
                        box(xx,h+.087,z+side*.31,.376,.228,.074,"wares")
                        zz=z+side*.352
                        box(xx,h+.255,zz,.26,.034,.008,mat)
                        for col in (-.086,.086):
                            for row in range(4):
                                box(xx+col,h+.12+row*.024,zz,.127,.006,.008,"radio trim")
                    elif side>0: folio(xx,h+.073,z+.30,.433,hh,mat)
                    else:
                        box(xx,h+.08,z-.31,.43,hh,.15,mat)
                        box(xx,h+.18,z-.39,.28,.108,.012,"wares")
                hit(x,h+.23,z+side*.29,w-.22,.33,.26)
        for dx in (-w*.40,w*.40):
            box(x+dx,y+1.50,z,.06,.39,.06,"brass")
        title(heading,x,y+1.85,z,w*.74,.37)

    def luggage(x,y,z,w,h,d,material):
        box(x,y+.028,z,w,h,d,material,True)
        for u in (-.30,.30):
            box(x+u*w,y+.023,z,.042,h+.018,d+.018,"radio trim")
            box(x+u*w,y+h*.54,z+d*.5+.014,.055,.077,.030,"brass")
        for dx in (-.12,.12):
            rod((x+dx,y+h+.021,z),(x+dx,y+h+.119,z),.018,"radio bezel")
        rod((x-.123,y+h+.119,z),(x+.123,y+h+.119,z),.019,"radio bezel")
        box(x+w*.085,y+h*.29,z+d*.5+.004,w*.14,.088,.007,"wares")

    def luggage_island(x,z,name):
        fixture(name)
        box(x,floor,z,5.10,.19,1.97,"wood",True)
        box(x,floor+.19,z-.37,4.88,.42,.94,"radio trim",True)
        for side in range(2):
            for j in range(4-side):
                xx=x+(j-(3-side)*.5)*(1.12+.17*side)
                luggage(xx,floor+(.61 if side else .19),z+(-.38 if side else .55),
                        .81+j%2*.12,.55+.10*((j+side)%3),.33 if not side else .42,
                        ("bolt_indigo","weave","bolt_madder","stove glaze")[(j+side)%4])

    def dial(x,y,z,r,index):
        for start,end,rad,mat in ((0,.073,r,"wood"),(.074,.095,r*.92,"brass"),(.096,.104,r*.85,"wares")):
            rod((x,y,z+start),(x,y,z+end),rad,mat,40)
        for j in range(12):
            a=j*math.tau/12
            rod((x+math.sin(a)*r*.67,y+math.cos(a)*r*.67,z+.108),
                (x+math.sin(a)*r*.79,y+math.cos(a)*r*.79,z+.108),r*.017,"radio bezel",6)
        for angle,length in ((index*.81+.35,.43),(index*.26+2.1,.64)):
            rod((x,y,z+.119),(x+r*length*math.sin(angle),y+r*length*math.cos(angle),z+.119),
                r*.022,"ink_blue")

    # Handmade clock wall, repair bench and customers' pickup counter.
    fixture("Regulator gallery")
    box(-15.8,floor,-10.94,8.20,.19,1.13,"wood",True)
    box(-15.8,floor+.19,-11.01,8.02,2.58,.21,"radio trim",True)
    for j in range(7):
        xx=-19.13+j*1.10
        if j%2==0:
            box(xx,floor+.39,-10.85,.71,1.79,.18,"wood",True)
            box(xx,floor+.48,-10.75,.47,.82,.034,"radio bezel")
            rod((xx,floor+.59,-10.71),(xx,floor+1.56,-10.71),.014,"brass")
            rod((xx,floor+.76,-10.72),(xx,floor+.76,-10.68),.135,"brass",24)
        dial(xx,floor+1.83,-10.72,.405 if j%2==0 else .485,j)
    title("钟表修配",-15.8,floor+2.72,-10.97,5.84,.50)
    fixture("Watchmaker benches")
    table(-16,floor,-5.30,6.0,1.20,.84)
    for j in range(3):
        xx=-18.12+j*.81
        box(xx,floor+.84,-5.30,.71,.023,.75,"stove glaze")
        dial(xx,floor+1.03,-5.45,.157,j)
        box(xx,floor+.865,-5.00,.43,.019,.11,"wood")
        for k in range(5): box(xx-.15+k*.076,floor+.885,-5.0,.013,.013,.096,"brass")
    bays.append(shelf_bay("Watch repair collection table","tin",floor,.84,-5.30,[-15.65,-14.89,-14.10,-13.48],1))

    for x,z,w,name,heading in [
        (-5.8,-10.83,5.8,"School supplies","学生用品"),(4.2,-10.82,6.1,"Art materials","绘图纸品"),
        (-6.1,-4.75,4.88,"Book island west","文学书刊"),(4.75,-4.81,4.08,"Book island east","连环画"),
        (-7.36,6.64,4.7,"Window magazine island","画报杂志"),(3.48,6.67,4.12,"Exercise books","练习本"),
        (9.55,-8.36,3.48,"Ground haberdashery cards","日用针线"),(19.42,1.70,3.62,"Tea room newspaper stand","报刊阅览")]:
        level=0 if name.startswith("Ground") else 4.2 if name.startswith("Tea room") else floor
        bookstand(x,level,z,w,name,heading)

    fixture("Reading commons")
    for x in (-6.75,1.95):
        table(x,floor,.67,4.15,1.31,.72)
        for j in range(3):
            box(x-1.70+j*.17,floor+.72+j*.024,.68,.55,.024,.39,"ink_blue" if j%2 else "weave")
        for dx in (-1.75,1.75):
            turned(x+dx,floor+.72,.23,[(0,.073),(.16,.073)],"brass")
            for k in range(4):
                rod((x+dx+.018*k-.032,floor+.85,.23),(x+dx+k*.035-.06,floor+1.04,.23),.007,"wood")
        side="west" if x<0 else "east"
        bays.append(shelf_bay("Reading table "+side,"basket",floor,.72,.85,[x-.51,x+.25,x+1.03],-1))
        bays.append(shelf_bay("Reading stools "+side,"stool",floor,0,2.56,[x-1.44,x-.50,x+.53,x+1.48],1))

    luggage_island(15.32,-5.07,"Stepped suitcase island")
    luggage_island(16.68,6.89,"Window suitcase island")
    fixture("Travel wall storage")
    for h in (.16,1.12):
        box(15.6,floor+h,-10.46,8.8,.09,.99,"wood",True)
        for j in range(6):
            if j==int(h): continue
            luggage(12.02+j*1.41,floor+h+.09,-10.48,1.00,.65,.46,
                    ("weave","bolt_ochre","ink_blue")[j%3])
    for xx in (11.28,15.60,19.92):
        for zz in (-10.87,-10.05): box(xx,floor,zz,.093,2.46,.093,"frame",True)
    title("旅行箱包",15.6,floor+2.32,-10.46,8.4,.47)
    fixture("Travel packing table")
    table(27.92,floor,4.20,4.87,1.34,.69)
    box(29.66,floor+.69,4.17,.68,.08,.58,"weave")
    rod((29.52,floor+.865,4.14),(29.93,floor+.865,4.14),.09,"tape")
    bays.append(shelf_bay("Travel packing table","carton",floor,.69,4.20,[25.97,26.93,27.88,28.79],1))
    fixture("Umbrella fitting rack")
    box(16.8,floor,.73,4.72,.16,.86,"wood",True)
    for dx in (-2.22,2.22):
        box(16.8+dx,floor+.16,.73,.072,1.29,.63,"wood",True)
    for dz in (-.24,.24): box(16.8,floor+.73,.73+dz,4.44,.076,.048,"brass",True)
    for j in range(11):
        xx=14.86+j*.37
        turned(xx,floor+.16,.74,[(0,.021),(.13,.054),(.54,.122),(.78,.083),(.89,.031)],
               ("bolt_indigo","bolt_madder","bolt_jade","bolt_ochre")[j%4],14)
        rod((xx,floor+1.04,.74),(xx,floor+1.38,.74),.019,"wood")
        rod((xx,floor+1.38,.74),(xx+.085,floor+1.36,.74),.022,"wood")
        hit(xx,floor+.71,.74,.25,1.10,.25)
    title("晴雨伞",16.8,floor+1.50,.73,3.3,.36)

    # A shallow bank of numbered drawers and two fitted benches divide the
    # west window service area into a repair queue and a waiting room.
    for x,z,width,name in [(-25.55,8.81,6.8,"Parts drawers"),(-16.47,6.80,5.4,"Service island")]:
        fixture(name)
        box(x,floor,z,width,.99,.99,"wood",True)
        box(x,floor+.99,z,width+.13,.075,1.12,"rubbed_edge",True)
        for j in range(8):
            xx=x+width*((j+.5)/8-.5)
            for h in (.13,.48):
                box(xx,floor+h,z+.505,width/8-.045,.30,.032,"radio trim")
                box(xx,floor+h+.105,z+.535,.16,.064,.030,"brass")
        for j in range(4):
            xx=x-width*.39+j*width*.22
            box(xx,floor+1.065,z,.59,.095,.44,"weave")
            dial(xx,floor+1.37,z-.06,.235,j)
    for x,z,name in [(-26.1,3.32,"Repair waiting bench"),(23.35,9.85,"Travel waiting bench"),
                      (-20.05,-8.41,"Ground wrapping bench"),(28.35,-8.7,"Upper reading bench")]:
        y=0 if name.startswith("Ground") else 4.2 if name.startswith("Upper") else floor
        fixture(name)
        table(x,y,z,2.95,.76,.50)
        for dx in (-1.27,1.27): box(x+dx,y+.49,z-.265,.071,.57,.075,"frame",True)
        box(x,y+.75,z-.29,2.96,.27,.078,"wood",True)
        for j in range(3): box(x-.93+j*.095,y+.50+j*.016,z,.47,.016,.33,"wares")

    fixture("Repair intake backboard and parts bins")
    box(-25.55,floor+1.065,9.14,5.63,1.24,.14,"locker paint",True)
    for j in range(10):
        xx=-27.99+j*.542
        for k in range(2):
            yy=floor+1.20+k*.49
            box(xx,yy,9.047,.45,.31,.09,"radio trim")
            box(xx,yy+.09,8.994,.24,.11,.022,"wares")
            box(xx,yy+.13,8.978,.16,.012,.008,"ink_blue")
    title("修配取件",-25.55,floor+2.31,9.14,3.5,.36)
    fixture("Wrapping bench paper dispenser")
    for xx in (-20.64,-19.47):
        box(xx,.50,-8.39,.062,.47,.39,"frame",True)
    for y,zz,mat in [(.71,-8.28,"carton"),(.89,-8.54,"wares")]:
        rod((-20.65,y,zz),(-19.46,y,zz),.021,"tinplate")
        rod((-20.59,y,zz),(-19.53,y,zz),.092,mat,24)
    fixture("Reader notice rail")
    box(28.35,5.26,-8.99,2.84,.94,.075,"wood",True)
    for j in range(4):
        xx=27.41+j*.61
        box(xx,5.38,-8.94,.51,.57,.026,"wares")
        box(xx,5.80,-8.92,.37,.054,.015,"flask_red" if j==0 else "ink_blue")
        for k in range(4): box(xx,5.45+k*.075,-8.92,.35-.045*(k%3),.012,.012,"radio trim")

    # High fabric banners break the long view across the floor above clear paths.
    for xx,zz,heading,colour in [(-16,-2.55,"钟表修配","stove glaze"),(-4,4.95,"书刊阅览","rack enamel"),
                                    (16,3.18,"旅行用品","ink_blue")]:
        fixture("Department banner "+heading)
        for dx in (-1.51,1.51):
            rod((xx+dx,floor+3.32,zz),(xx+dx,12.34,zz),.012,"brass")
        box(xx,floor+2.66,zz,3.24,.69,.060,colour)
        for dy in (2.665,3.32): box(xx,floor+dy,zz,3.27,.018,.073,"brass")
        signs.append((heading,(xx,floor+2.77,zz+.038),.72,0))
        signs.append((heading,(xx,floor+2.77,zz-.038),.72,math.pi))

    for zone,kind,rise,z,xs,side in [
        ("Repair window plants","plant",0,10.95,[-29.60,-27.73,-25.93,-24.08],-1),
        ("Bookshop window plants","plant",0,10.93,[-6.05,-3.89,-1.75,.39],-1),
        ("Travel window plants","plant",0,11.05,[12.60,14.63,16.52,18.67],-1),
        ("Repair window deliveries","truck",0,7.34,[-28.43,-27.33,-26.15],-1),
        ("Parcel collection stack","cooler",0,3.01,[28.0,28.92,29.85],-1),
        ("Travel wrapping waste","bin",0,6.86,[27.05,28.17,29.44],1),
        ("Periodicals desk boards","board",0,-3.75,[-10.71,-9.79,-8.88],1)]:
        bays.append(shelf_bay(zone,kind,floor,rise,z,xs,side))
    for x,heading in [(-24.0,"三楼　钟表文具"),(24.6,"三楼　旅行用品")]:
        fixture("Landing sign west" if x<0 else "Landing sign east")
        for dx in (-1.55,1.55): rod((x+dx,floor+2.81,-.08),(x+dx,12.34,-.08),.018,"frame")
        title(heading,x,floor+2.47,-.08,3.64,.37)
    return signs
