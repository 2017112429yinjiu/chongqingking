"""Clock repair, stationery and travel goods on the public third floor."""
import math
from disguise_stock import shelf_bay
from market_articles import printed
from store_surfaces import print_face,rounded_case
from counter_goods import print_patch,folded_paper,parts_drawer,bench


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

    def edition(x,y,z,side,tile,w,h,lean):
        # A sloped jacket wraps a recessed page block and a rounded sewn spine.
        def point(u,v,depth=0):
            return (x+side*(u-.5)*w,y+v*h,z+side*(depth-v*lean))
        def quad(corners,material):
            mesh(corners,[(0,1,2,3)],material)
        left,right=(tile%4+.009)/4,(tile%4+.991)/4
        bottom,top=(2-tile//4+.008)/3,(3-tile//4-.008)/3
        mesh([point(0,0),point(1,0),point(1,1),point(0,1)],[(0,1,2,3)],
             "book_jackets",[[(left,bottom),(right,bottom),(right,top),(left,top)]])
        depth=.018+.006*(tile%3)
        quad([point(1,.01,-depth),point(1,.99,-depth),point(1,.99),point(1,.01)],"tea_paper_plain")
        quad([point(0,1,-depth),point(0,1),point(1,1),point(1,1,-depth)],"tea_paper_plain")
        rod(point(.01,0,-depth/2),point(.01,1,-depth/2),depth*.55,"weave",10)

    def placard(x,y,z,w,h,tile):
        box(x,y,z,w+.055,h+.055,.076,"wood")
        left,right=x-w/2,x+w/2
        printed(mesh,tile,[(left,y+.027,z+.041),(right,y+.027,z+.041),
                           (right,y+h+.027,z+.041),(left,y+h+.027,z+.041)])

    def browsing_bin(x,z,w,zone):
        fixture(zone)
        box(x,floor,z,w,.115,.88,"frame",True)
        box(x,floor+.115,z,w-.12,.28,.77,"wood",True)
        box(x,floor+.395,z,w,.063,.89,"rubbed_edge",True)
        for dx in (-w*.47,w*.47):
            box(x+dx,floor+.458,z,.068,.116,.86,"wood",True)
        for j in range(3):
            xx=x+(j-1)*.54
            placard(xx,floor+.458,z-.34,.31,.42,(0,0,2)[j])
        bays.append(shelf_bay(zone,"periodical",floor,.458,z+.06,
                              [x-1.36,x-.48,x+.41,x+1.34],1))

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
                        print_face(mesh,5 if j%2 else 3,[(xx-side*.18,h+.092,zz),(xx+side*.18,h+.092,zz),
                                   (xx+side*.18,h+.308,zz),(xx-side*.18,h+.308,zz)])
                    else:
                        groups={"文学书刊":(0,1,2,3),"连环画":(4,5,1,4),"画报杂志":(6,7,6,5),
                                "练习本":(8,9,8,9),"绘图纸品":(10,11,10,8),"学生用品":(8,9,11,4)}
                        tile=groups[heading][(j+level+int(side>0))%4]
                        yy=h+.073
                        if heading in ("练习本","绘图纸品","连环画") and (j+level)%4==0:
                            for k in range(3+(j%3)):
                                yh=yy+k*.019
                                xx2=xx+.009*k
                                box(xx2,yh,z+side*.31,.29,.016,.23,"tea_paper_plain")
                                box(xx2,yh+.016,z+side*.31,.298,.003,.234,mat)
                                u,v=tile%4,tile//4
                                mesh([(xx2-.147,yh+.0194,z+side*.426),(xx2+.147,yh+.0194,z+side*.426),
                                      (xx2+.147,yh+.0194,z+side*.194),(xx2-.147,yh+.0194,z+side*.194)],
                                     [(0,1,2,3)] if side==1 else [(3,2,1,0)],"book_jackets",
                                     [[((u+.01)/4,(2-v+.01)/3),((u+.99)/4,(2-v+.01)/3),
                                       ((u+.99)/4,(3-v-.01)/3),((u+.01)/4,(3-v-.01)/3)]])
                            continue
                        for k in range(1+(j+level)%3):
                            edition(xx+k*.016,yy,z+side*(.345+k*.029),side,tile,
                                    .225 if heading!="画报杂志" else .268,hh+.035,.077)
                        if j%3==1:
                            for k in range(3):
                                xx2=xx+side*(.15+k*.024)
                                box(xx2,yy,z+side*.28,.020,hh*.88,.18,"weave" if k%2 else "ink_blue")
                hit(x,h+.23,z+side*.29,w-.22,.33,.26)
        for dx in (-w*.40,w*.40):
            box(x+dx,y+1.50,z,.06,.39,.06,"brass")
        title(heading,x,y+1.85,z,w*.74,.37)

    def luggage(x,y,z,w,h,d,material):
        for dx in (-w*.34,w*.34):
            for dz in (-d*.32,d*.32): box(x+dx,y,z+dz,.077,.028,.069,"radio bezel")
        rounded_case(mesh,x,y,z,[(.028,w*.91,d*.78,.065),(.052,w*.98,d*.94,.078),
                     (.095,w,d,.083),(h-.063,w,d,.083),(h-.018,w*.98,d*.94,.076),
                     (h+.028,w*.91,d*.78,.06)],material)
        hit(x,y+.028+h*.5,z,w,h,d)
        for u in (-.30,.30):
            shoulder=[(.026,d*.39),(.052,d*.48),(.094,d*.507),(h-.062,d*.507),(h-.018,d*.48),(h+.029,d*.39)]
            path=shoulder+[(ht,-dz) for ht,dz in reversed(shoulder)]
            for k,(a,za) in enumerate(path):
                b,zb=path[(k+1)%len(path)]
                mesh([(x+u*w-.023,y+a,z+za),(x+u*w+.023,y+a,z+za),
                      (x+u*w+.023,y+b,z+zb),(x+u*w-.023,y+b,z+zb)],[(0,1,2,3)],"radio trim")
            box(x+u*w,y+h*.54,z+d*.5+.014,.055,.077,.030,"brass")
        for dx in (-.12,.12):
            rod((x+dx,y+h+.021,z),(x+dx,y+h+.119,z),.018,"radio bezel")
        rod((x-.123,y+h+.119,z),(x+.123,y+h+.119,z),.019,"radio bezel")
        for side in (-1,1):
            zz=z+side*(d*.5+.006)
            print_patch(mesh,7,lambda u,v:(x+side*(u-.5)*.15+w*.08,y+h*.28+v*.085,zz),cell=3)

    def luggage_island(x,z,name):
        fixture(name)
        box(x,floor,z,5.10,.19,1.97,"wood",True)
        box(x,floor+.19,z-.37,4.88,.42,.94,"radio trim",True)
        for j in range(3):
            luggage(x+(j-1)*1.29,floor+.61,z-.38,.84+j*.06,.59+.06*j,.42,
                    ("bolt_indigo","weave","bolt_madder")[j])
        bays.append(shelf_bay(name,"suitcase",floor,.19,z+.55,
                              [x-1.84,x-.60,x+.61,x+1.81],1))

    def dial(x,y,z,r,index,side=1):
        for start,end,rad,mat in ((0,.073,r,"wood"),(.074,.095,r*.92,"brass"),(.096,.104,r*.85,"wares")):
            rod((x,y,z+side*start),(x,y,z+side*end),rad,mat,40)
        for j in range(12):
            a=j*math.tau/12
            rod((x+math.sin(a)*r*.67,y+math.cos(a)*r*.67,z+side*.108),
                (x+math.sin(a)*r*.79,y+math.cos(a)*r*.79,z+side*.108),r*.017,"radio bezel",6)
        for angle,length in ((index*.81+.35,.43),(index*.26+2.1,.64)):
            rod((x,y,z+side*.119),(x+side*r*length*math.sin(angle),y+r*length*math.cos(angle),z+side*.119),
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
    table(-16,floor,-8.82,6.0,1.20,.84)
    for j in range(3):
        xx=-18.12+j*.81
        box(xx,floor+.84,-8.82,.71,.023,.75,"stove glaze")
        dial(xx,floor+1.03,-8.97,.157,j)
        box(xx,floor+.865,-8.52,.43,.019,.11,"wood")
        for k in range(5): box(xx-.15+k*.076,floor+.885,-8.52,.013,.013,.096,"brass")
    bays.append(shelf_bay("Watch repair collection table","tin",floor,.84,-8.82,[-15.65,-14.89,-14.10,-13.48],1))

    # Floor clocks and the watch-glass counter draw a second silhouette in front of the repair wall.
    fixture("Mantel clock showcase")
    cx,cz=-16.60,2.00
    box(cx,floor,cz,3.85,.19,1.24,"wood",True)
    box(cx,floor+.19,cz,3.65,.58,1.09,"radio trim",True)
    box(cx,floor+.77,cz,3.78,.07,1.16,"brass",True)
    for dx in (-1.83,1.83):
        for dz in (-.53,.53): box(cx+dx,floor+.84,cz+dz,.042,.72,.042,"brass")
    box(cx,floor+.84,cz+.551,3.67,.72,.012,"glass")
    box(cx,floor+1.56,cz,3.77,.022,1.15,"glass")
    hit(cx,floor+1.205,cz,3.76,.73,1.15)
    for i,xx in enumerate([cx-1.23,cx,cx+1.19]):
        box(xx,floor+.84,cz,.85,.073,.54,"wood")
        box(xx,floor+.913,cz-.063,.57,.42,.27,"radio trim")
        dial(xx,floor+1.16,cz+.055,.25,i+2)
        if i==0:
            for u in (-.22,.22):
                turned(xx+u,floor+1.32,cz-.045,[(0,.067),(.053,.115),(.076,.122),(.087,.052)],"brass",20)
            rod((xx-.095,floor+1.40,cz-.045),(xx+.095,floor+1.40,cz-.045),.015,"brass")
        elif i==1:
            for u in (-.317,.317):
                turned(xx+u,floor+.92,cz+.066,[(0,.054),(.053,.050),(.28,.033),(.35,.055)],"brass",16)
            box(xx,floor+1.33,cz-.012,.75,.056,.39,"wood")
            box(xx,floor+1.386,cz-.012,.59,.04,.35,"wood")
        else:
            for u in (-.31,.31):
                rod((xx+u,floor+.96,cz-.012),(xx+u,floor+1.31,cz-.012),.041,"kettle copper")
            rod((xx-.18,floor+1.38,cz),(xx+.18,floor+1.38,cz),.021,"kettle copper")
    for i,(xx,zz) in enumerate([(-13.7,.59),(-12.54,.59)]):
        fixture("Longcase clock "+str(i+1))
        for y,w,h,d,mat in [(0,.93,.17,.62,"wood"),(.17,.75,.37,.50,"radio trim"),
                             (.54,.68,1.12,.47,"wood"),(1.66,.86,.69,.56,"radio trim"),
                             (2.35,.94,.085,.61,"wood"),(2.435,.69,.09,.49,"wood")]:
            box(xx,floor+y,zz,w,h,d,mat,True)
        box(xx,floor+.63,zz+.244,.47,.91,.018,"radio bezel")
        for dx in (-.25,.25): box(xx+dx,floor+.61,zz+.258,.034,.96,.025,"brass")
        rod((xx,floor+.79,zz+.273),(xx,floor+1.51,zz+.273),.012,"brass")
        rod((xx,floor+.84,zz+.265),(xx,floor+.84,zz+.293),.145,"brass",32)
        dial(xx,floor+1.99,zz+.268,.294,5+i)
    fixture("Watch strap samples and service chart")
    box(-18.34,floor+.84,-9.28,1.38,.86,.09,"wood",True)
    for j in range(7):
        xx=-18.88+j*.177
        box(xx,floor+1.04,-9.224,.063,.41,.018,("wood","ink_blue","radio bezel")[j%3])
        box(xx,floor+1.35,-9.207,.084,.081,.022,"brass")
    placard(-17.18,floor+.84,-9.28,.69,.89,1)
    for xx in (-17.49,-16.87): box(xx,floor+.84,-9.29,.045,.94,.09,"frame",True)

    for x,z,w,name,heading in [
        (-5.8,-10.83,5.8,"School supplies","学生用品"),(4.2,-10.82,6.1,"Art materials","绘图纸品"),
        (-6.1,-4.75,4.88,"Book island west","文学书刊"),(4.75,-4.81,4.08,"Book island east","连环画"),
        (-7.20,6.64,4.7,"Window magazine island","画报杂志"),(3.48,6.67,4.12,"Exercise books","练习本"),
        (9.55,-8.36,3.48,"Ground haberdashery cards","日用针线"),(19.42,1.70,3.62,"Tea room newspaper stand","报刊阅览")]:
        level=0 if name.startswith("Ground") else 4.2 if name.startswith("Tea room") else floor
        bookstand(x,level,z,w,name,heading)

    browsing_bin(-6.1,-3.76,3.71,"Literary browsing bin")
    browsing_bin(-7.36,7.64,3.69,"Window periodicals bin")
    fixture("Returns trolley by the periodicals")
    cx,cz=-3.18,6.53
    for dx in (-.45,.45):
        for dz in (-.23,.23):
            rod((cx+dx-.025,floor+.115,cz+dz),(cx+dx+.025,floor+.115,cz+dz),.111,"radio bezel")
            box(cx+dx,floor+.14,cz+dz,.044,.79,.047,"brass",True)
    for h in (.25,.70):
        box(cx,floor+h,cz,1.19,.055,.65,"wood",True)
        for j in range(6):
            xx=cx-.44+j*.152
            edition(xx,floor+h+.055,cz+.16,1,j%8,.142,.24+.035*(j%3),.043)
            edition(xx,floor+h+.055,cz-.16,-1,(j+2)%8,.142,.24+.035*(j%3),.043)
    rod((cx-.53,floor+.92,cz-.28),(cx+.53,floor+.92,cz-.28),.023,"brass")

    fixture("Illustrated postcard spinner")
    x,z=-2.73,-4.90
    turned(x,floor,z,[(0,.39),(.055,.43),(.11,.37),(.15,.15)],"wood",32)
    rod((x,floor+.11,z),(x,floor+2.03,z),.034,"brass")
    hit(x,floor+.96,z,.82,1.92,.77)
    for k in range(3):
        h=floor+.22+k*.48
        box(x,h,z,.77,.038,.69,"wood")
        for side in (-1,1):
            zz=z+side*.276
            for j in (-1,1):
                xx=x+j*.18
                box(xx,h+.04,zz,.297,.363,.044,"wares")
                half=side*.145
                printed(mesh,(k+int(j>0))%3,[(xx-half,h+.047,zz+side*.026),(xx+half,h+.047,zz+side*.026),
                                              (xx+half,h+.391,zz+side*.026),(xx-half,h+.391,zz+side*.026)])
            rod((x-.38,h+.138,zz+side*.043),(x+.38,h+.138,zz+side*.043),.009,"brass")
    title("山城明信片",x,floor+1.76,z,1.02,.28)

    fixture("Reading commons")
    for x in (-5.18,2.70):
        table(x,floor,1.25,4.15,1.31,.72)
        for j in range(3):
            box(x-1.70+j*.17,floor+.72+j*.024,1.26,.55,.024,.39,"ink_blue" if j%2 else "weave")
        for dx in (-1.75,1.75):
            turned(x+dx,floor+.72,.81,[(0,.073),(.16,.073)],"brass")
            for k in range(4):
                rod((x+dx+.018*k-.032,floor+.85,.81),(x+dx+k*.035-.06,floor+1.04,.81),.007,"wood")
        side="west" if x<0 else "east"
        bays.append(shelf_bay("Reading table "+side,"basket",floor,.72,1.43,[x-.51,x+.25,x+1.03],-1))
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
    # Enamel counter dispenser, seen from both the aisle and the packing bench.
    x,y,z=29.66,floor+.69,4.17
    rounded_case(mesh,x,y,z,[(0,.235,.45,.038),(.012,.244,.46,.04)],"radio bezel")
    rounded_case(mesh,x,y+.012,z,[(0,.244,.46,.04),(.042,.235,.45,.04),
                                  (.058,.214,.414,.042)],"stove glaze")
    roll_z=z-.084
    axle_y=y+.18
    for side in (-1,1):
        xx=x+side*.092
        rod((xx,y+.055,roll_z-.053),(xx,axle_y,roll_z),.021,"stove glaze",16)
        rod((xx,axle_y,roll_z),(xx,y+.058,roll_z+.061),.021,"stove glaze",16)
    rod((x-.122,axle_y,roll_z),(x+.122,axle_y,roll_z),.012,"brass",24)
    # Sweep the adhesive and its cardboard core as hollow annuli on the axle.
    def spool(width,outer,inner,mat):
        vertices=[]
        for dx,r in ((-width/2,outer),(width/2,outer),(width/2,inner),(-width/2,inner)):
            for j in range(48):
                angle=j*math.tau/48
                vertices.append((x+dx,axle_y+r*math.cos(angle),roll_z+r*math.sin(angle)))
        faces=[(i*48+j,i*48+(j+1)%48,(i+1)%4*48+(j+1)%48,(i+1)%4*48+j)
               for i in range(4) for j in range(48)]
        mesh(vertices,faces,mat)
    spool(.137,.102,.050,"tape")
    spool(.143,.050,.043,"carton")
    box(x,y+.056,z+.158,.163,.077,.036,"stove glaze")
    box(x,y+.133,z+.168,.161,.008,.032,"tinplate")
    for j in range(13):
        xx=x-.077+j*.012
        mesh([(xx,y+.139,z+.18),(xx+.011,y+.139,z+.18),(xx+.006,y+.145,z+.19)],[(0,2,1)],"tinplate")
    strip=[(roll_z+.050,axle_y+.091),(z+.068,y+.202),(z+.15,y+.144),(z+.18,y+.144)]
    for (za,ya),(zb,yb) in zip(strip,strip[1:]):
        mesh([(x-.063,ya,za),(x-.063,yb,zb),(x+.063,yb,zb),(x+.063,ya,za)],[(0,1,2,3)],"tape")
    hit(x,y+.132,z,.244,.264,.46)
    bays.append(shelf_bay("Travel packing table","carton",floor,.69,4.20,[25.97,26.93,27.88,28.79],1))
    # Open-front drip trays let a folded umbrella slide in from the aisle.
    for xx,zz,name,heading in [(16.8,.73,"Umbrella fitting rack","晴雨伞"),(13.52,-9.05,"Travel umbrella reserve","雨具补货")]:
        fixture(name)
        box(xx,floor,zz,4.52,.15,.84,"wood",True)
        box(xx,floor+.15,zz,4.38,.036,.73,"tinplate",True)
        box(xx,floor+.186,zz,4.25,.006,.63,"radio bezel",True)
        for u in [-1.92,-1.657,-1.394,-.86,-.17,.54,1.26,1.93]:
            sides=(1,) if u in (-1.657,-1.394) else (-1,1)
            for side in sides:
                px=xx+u+side*(.132 if u<-1.25 else .193)
                rod((px,floor+.84,zz-.298),(px,floor+.84,zz+.078),.012,"brass")
                hit(px,floor+.84,zz-.11,.024,.024,.376)
            for dx in (-.066,0,.066): box(xx+u+dx,floor+.192,zz+.13,.025,.002,.093,"frame")
        for dx in (-2.12,2.12): box(xx+dx,floor+.15,zz-.32,.075,1.43,.081,"frame",True)
        box(xx,floor+.84,zz-.315,4.26,.049,.048,"brass",True)
        title(heading,xx,floor+1.58,zz-.32,3.38,.33)
        for j in range(3):
            px=xx-1.92+j*.263
            turned(px,floor+.192,zz,[(0,.021),(.14,.054),(.54,.107),(.78,.079),(.89,.031)],
                   ("bolt_madder","bolt_ochre","bolt_indigo")[j],14)
            rod((px,floor+1.06,zz),(px,floor+1.35,zz),.019,"wood")
            rod((px,floor+1.35,zz),(px+.081,floor+1.33,zz),.021,"wood")
            hit(px,floor+.76,zz,.224,1.14,.223)
        bays.append(shelf_bay(name,"umbrella",floor,.192,zz,[xx-.86,xx-.17,xx+.54,xx+1.26,xx+1.93],1))

    fixture("Baggage weighing station")
    x,z=19.17,-5.16
    box(x,floor,z,1.39,.14,1.09,"radio trim",True)
    box(x,floor+.14,z+.07,1.21,.091,.81,"tinplate",True)
    box(x,floor+.14,z-.44,.105,1.29,.098,"frame",True)
    gauge_y,gauge_z=floor+1.42,z-.36
    rod((x,gauge_y,gauge_z-.086),(x,gauge_y,gauge_z),.322,"radio trim",48)
    points=[(x,gauge_y,gauge_z+.004)]
    uvs=[(.875,.5)]
    for j in range(48):
        a=j*math.tau/48
        points.append((x+.293*math.cos(a),gauge_y+.293*math.sin(a),gauge_z+.004))
        uvs.append((.875+.122*math.cos(a),.5+.488*math.sin(a)))
    faces=[(0,1+j,1+(j+1)%48) for j in range(48)]
    mesh(points,faces,"market_print",[[uvs[i] for i in face] for face in faces])
    rod((x,gauge_y,gauge_z+.012),(x-.167,gauge_y-.166,gauge_z+.012),.009,"flask_red")
    for j in range(7):
        box(x-.45+j*.15,floor+.231,z+.08,.012,.006,.59,"radio trim")

    hit(x,floor+1.42,z-.37,.62,.62,.20)
    fixture("Trunks and hatboxes")
    for xx,zz,y,w,h,d,mat in [(12.72,6.9,0,1.38,.57,.85,"wood"),(12.63,6.87,.60,1.21,.47,.69,"weave"),
                              (13.54,7.64,0,.80,.56,.49,"bolt_ochre")]:
        luggage(xx,floor+y,zz,w,h,d,mat)
    for lift,r in [(1.10,.314),(1.32,.282)]:
        turned(12.61,floor+lift,6.86,[(0,r),(.19,r),(.20,r+.015),(.22,r+.015)],"carton",32)
        turned(12.61,floor+lift+.173,6.86,[(0,r+.011),(.016,r+.011)],"cloth stripe",32)
    fixture("Travel ticket poster")
    for dx in (-.46,.46): box(19.10+dx,floor,-9.77,.066,1.72,.065,"wood",True)
    placard(19.10,floor+1.42,-9.77,.98,1.22,2)

    # A shallow bank of numbered drawers and two fitted benches divide the
    # west window service area into a repair queue and a waiting room.
    for x,z,width,name in [(-27.25,8.81,5.92,"Parts drawers"),(-16.10,7.30,3.65,"Service island")]:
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
            # Both public counter fronts can be approached from this side.
            dial(xx,floor+1.37,z-.06,.235,j,-1 if name=="Parts drawers" else 1)
    for x,z,name in [(-26.1,3.32,"Repair waiting bench"),(23.35,9.85,"Travel waiting bench"),
                      (-20.05,-8.41,"Ground wrapping bench"),(28.35,-8.7,"Upper reading bench")]:
        y=0 if name.startswith("Ground") else 4.2 if name.startswith("Upper") else floor
        fixture(name)
        bench(mesh,rod,hit,x,y,z,2.95,.76,.50)
        for j in range(3):
            folded_paper(mesh,x-.93+j*.106,y+.50+j*.012,z,.46,.33,-.08+j*.074,(0,2,1)[j])

    fixture("Repair intake backboard and parts bins")
    box(-27.25,floor+1.065,9.27,5.63,1.24,.085,"locker paint",True)
    for h in (1.09,1.58,2.15):
        box(-27.25,floor+h,9.11,5.65,.045,.34,"wood")
    for dx in (-2.80,0,2.80): box(-27.25+dx,floor+1.09,9.13,.04,1.10,.29,"wood")
    for j in range(10):
        xx=-29.69+j*.542
        for k in range(2):
            yy=floor+1.135+k*.49
            parts_drawer(mesh,box,rod,xx,yy,9.002,k*10+j)
    title("修配取件",-27.25,floor+2.31,9.14,3.5,.36)
    fixture("Wrapping bench paper dispenser")
    for xx in (-20.64,-19.47):
        box(xx,.50,-8.39,.062,.47,.39,"frame",True)
    for y,zz,mat in [(.71,-8.28,"carton"),(.89,-8.54,"wares")]:
        rod((-20.65,y,zz),(-19.46,y,zz),.021,"tinplate")
        rod((-20.59,y,zz),(-19.53,y,zz),.092,mat,24)
    fixture("Reader notice rail")
    box(28.35,5.26,-8.99,2.84,.94,.075,"wood",True)
    for h in (5.26,6.175): box(28.35,h,-8.944,2.85,.036,.057,"rubbed_edge")
    for xx in (26.947,29.753): box(xx,5.285,-8.942,.035,.89,.048,"wood")
    for j in range(4):
        xx=27.38+j*.64
        tilt=(-.034,.018,-.014,.044)[j]
        def pinned(u,v):
            dx=(u-.5)*.52
            return xx+dx-(v-.5)*tilt,5.37+v*.725+dx*tilt,-8.943+.016*(1-v)**2+.013*(1-v)**4*u**6
        print_patch(mesh,j,pinned,(0,.32,.84,1),(0,.17,.52,1))
        for u in (.10,.90):
            px,py,pz=pinned(u,.975)
            rod((px,py,pz),(px,py,pz+.007),.012,"brass",12)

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
        for dx in (-1.55,1.55): rod((x+dx,floor+2.81,-3.35),(x+dx,12.34,-3.35),.018,"frame")
        title(heading,x,floor+2.47,-3.35,3.64,.37)
    return signs
