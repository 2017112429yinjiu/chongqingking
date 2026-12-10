"""Partitions follow existing departments. Coordinates are in the store's metre grid."""
import math

from counter_goods import bench, folded_paper, print_patch
from disguise_stock import shelf_bay
from market_articles import printed, third_floor_article
from sales_rooms import furnish as furnish_sales_rooms


def furnish(section,item,mesh,box,rod,turned,table,hit,bays):
    section("18 Service rooms")
    signs = []

    def screen(name,x1,z1,x2,z2,f,finish,clerestory=True):
        item(name)
        along_x = z1==z2
        length = abs(x2-x1)+abs(z2-z1)
        x,z = (x1+x2)/2,(z1+z2)/2

        def course(y,h,depth,mat):
            box(x,f+y,z,length if along_x else depth,h,depth if along_x else length,mat)

        # One continuous collision box per wall, including the glazing.
        hit(x,f+1.57,z,length if along_x else .12,3.14,.12 if along_x else length)
        course(0,.10,.15,"wood")
        course(.10,1.00,.12,finish)
        course(1.10,.055,.15,"wood")
        course(1.155,1.18,.12,"plaster" if finish=="dado" else finish)
        course(2.335,.065,.15,"wood")
        course(2.40,.66,.032,"glass" if clerestory else finish)
        course(3.06,.08,.15,"wood")
        count = max(1,math.ceil(length/1.08))
        for i in range(count+1):
            t=(.035+(length-.07)*i/count)/length
            xx=x1+(x2-x1)*t
            zz=z1+(z2-z1)*t
            box(xx,f+.10,zz,.055 if along_x else .145,2.96,.145 if along_x else .055,"frame")

    def entry(name,left,right,center,z,f,finish,width=1.85):
        screen(name+" west",left,z,center-width/2,z,f,finish)
        screen(name+" east",center+width/2,z,right,z,f,finish)
        item(name+" lintel")
        box(center,f+2.39,z,width,.75,.14,"wood",True)
        box(center,f+2.48,z,width-.12,.53,.16,"frame")
        for side in (-1,1):
            signs.append((name,(center,f+2.56,z+side*.084),.41,0 if side>0 else math.pi))

    # A street-side alterations room with a measuring counter and bolts of fabric.
    left,right=-31.64,-28.58
    entry("量衣室",left,right,-30.08,-3.48,0,"dado",1.64)
    screen("Alterations east wall",right,-9.58,right,-3.55,0,"dado")
    screen("Alterations rear wall",left,-9.58,right,-9.58,0,"dado")
    item("Alterations counter and measuring rule")
    table(-30.1,0,-8.85,2.37,.74,.83)
    for i,cloth in enumerate(("bolt_indigo","bolt_madder","bolt_jade")):
        z=-8.99+i*.17
        rod((-31.16,.94,z),(-30.31,.94,z),.085,cloth,20)
    box(-29.73,.831,-8.59,.97,.013,.055,"brass")
    for i in range(19):
        box(-30.16+i*.048,.844,-8.60,.006,.002,.035 if i%5==0 else .019,"ink_blue")
    bench(mesh,rod,hit,-30.11,0,-6.88,1.15,.42,.45)

    # Glazed upper panels admit daylight into the existing window tea service.
    left,right=-9.65,-4.67
    entry("品茗间",left,right,-7.15,-7.12,4.2,"weave",2.05)
    for x in (left,right):
        screen("Tea room return "+str(x),x,-10.63,x,-7.19,4.2,"weave")

    f=8.4
    # An open doorway from the landing, plus a second exit at the east end.
    left,right=-31.63,-22.45
    entry("报刊阅览室",left,right,-26.0,1.20,f,"weave",2.36)
    screen("Reading room window return",right,1.27,right,3.57,f,"weave")
    screen("Reading room magazine wall",left,6.28,right,6.28,f,"weave")
    item("Reading room newspaper desk")
    table(-27.1,f,5.50,6.62,.88,.76)
    bays.append(shelf_bay("Reading room illustrated magazines","periodical",f,.76,5.49,
                          [-28.70,-27.97,-27.19,-26.46,-25.69],-1))
    for xx in (-30.0,-24.2):
        turned(xx,f+.76,5.48,[(0,.18),(.03,.19),(.065,.12)],"brass")
        rod((xx,f+.82,5.48),(xx,f+1.21,5.48),.024,"brass")
        turned(xx,f+1.16,5.48,[(0,.22),(.04,.23),(.19,.10),(.20,.07)],"stove glaze")
    for j in range(5):
        yy=f+.76+.014*j
        folded_paper(mesh,-29.50+.025*j,yy,5.49,.43,.36,j*.04,j%3)
    item("Reading room display ledges")
    for h in (1.08,1.84):
        box(-28.0,f+h,6.04,5.18,.047,.32,"wood")
        for j in range(6):
            x=-30.18+j*.76
            box(x,f+h+.047,6.07,.52,.48,.048,"tea_paper_plain")
            print_patch(mesh,j%4,lambda u,v:(x+(.5-u)*.51,f+h+.05+v*.47,6.044))

    # Along the east facade, leather cases and an inspection bench occupy the
    # previously empty end bay, beyond the service stair.
    left,right=27.36,31.64
    entry("箱包整备间",left,right,29.51,-3.20,f,"dado",1.91)
    screen("Travel room west wall",left,-10.49,left,-3.27,f,"dado")
    screen("Travel room rear wall",left,-10.49,right,-10.49,f,"dado")
    item("Travel room sample plinth")
    box(29.54,f,-9.67,3.50,.18,1.10,"wood",True)
    bays.append(shelf_bay("Travel room demonstration cases","suitcase",f,.18,-9.61,
                          [28.26,29.13,30.02,30.85],1))
    item("Travel room strap and paper station")
    table(30.99,f,-6.58,.81,2.36,.85)
    for j in range(3):
        zz=-7.24+j*.15
        rod((30.70,f+.967,zz),(31.28,f+.967,zz),.11,"carton" if j%2 else "tea_paper_plain",24)
    third_floor_article("periodical",30.99,f+.85,-5.92,mesh,box,rod,turned,hit)
    item("Luggage packing room route posters and strap rail")
    for j in range(2):
        x=28.64+j*1.66
        box(x,f+1.14,-10.38,1.14,1.29,.066,"wood")
        printed(mesh,3,[(x-.53,f+1.18,-10.343),(x+.53,f+1.18,-10.343),
                        (x+.53,f+2.39,-10.343),(x-.53,f+2.39,-10.343)])
    rod((27.54,f+1.96,-7.55),(27.54,f+1.96,-5.35),.025,"brass")
    for j in range(6):
        z=-7.34+j*.34
        drop=.57+.13*(j%3)
        for k in range(20):
            a,b=math.tau*k/20,math.tau*(k+1)/20
            def end(t):
                return (27.54+.077*math.cos(t),f+1.97-drop*(1+math.sin(t))/2,z)
            rod(end(a),end(b),.016,"wood" if j%2 else "radio trim")

    # Eye-height spinner on the open floor between stationery and travel.
    item("Stationery island revolving periodical rack")
    x,z=8.04,5.93
    turned(x,f,z,[(0,.47),(.09,.49),(.15,.36),(.19,.14)],"stove glaze",32)
    rod((x,f+.18,z),(x,f+2.10,z),.059,"brass",20)
    for level in range(3):
        h=f+.39+level*.49
        turned(x,h,z,[(0,.36),(.043,.44),(.10,.44)],"wood",16)
        for j in range(4):
            a=j*math.pi/2+level*.19
            def cover(u,v):
                r=.40-.075*v
                side=(u-.5)*.44
                return (x+r*math.sin(a)+side*math.cos(a),h+.091+v*.39,
                        z+r*math.cos(a)-side*math.sin(a))
            print_patch(mesh,(j+level)%4,cover)
            rod(cover(0,.27),cover(1,.27),.012,"brass")
    turned(x,f+1.99,z,[(0,.23),(.07,.27),(.10,.20),(.13,.07)],"rack enamel",24)
    hit(x,f+1.06,z,.94,2.12,.94)

    # The watchmaker retains clear counter approaches from the central aisle.
    entry("钟表工作间",-20.23,-11.49,-17.20,-3.72,f,"stove glaze",3.70)
    for xx in (-20.23,-11.49):
        screen("Watchmaker rear return "+str(xx),xx,-11.75,xx,-8.48,f,"stove glaze")
        screen("Watchmaker front return "+str(xx),xx,-6.02,xx,-3.79,f,"stove glaze")
    signs.extend(furnish_sales_rooms(item,mesh,box,rod,turned,table,hit))
    return signs
