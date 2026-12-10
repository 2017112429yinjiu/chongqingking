"""Third-floor shop fronts, cross-aisle doors and fitted window displays."""
import math

from counter_goods import print_patch
from store_surfaces import print_face, rounded_case


def furnish(item, mesh, box, rod, turned, table, hit):
    floor = 8.4
    signs = []

    def course(axis, fixed, start, end, bottom, height, thickness, material):
        mid = (start + end) / 2
        length = end - start
        if axis == "x":
            box(mid, floor + bottom, fixed, length, height, thickness, material)
        else:
            box(fixed, floor + bottom, mid, thickness, height, length, material)

    def wall(axis, fixed, a, b, trim, glazing=False):
        course(axis, fixed, a,b,0,.13,.24,"stone")
        course(axis, fixed, a,b,.13,.81,.20,trim)
        course(axis, fixed, a,b,.94,.055,.255,"rubbed_edge")
        course(axis, fixed, a,b,.995,1.48,.045 if glazing else .20,"glass" if glazing else "plaster")
        if glazing:
            for i in range(4):
                at=a+.026+(b-a-.052)*i/3
                course(axis,fixed,at-.025,at+.025,.995,1.48,.134,trim)
        course(axis,fixed,a,b,2.475,.075,.236,trim)
        course(axis,fixed,a,b,2.55,1.65,.20,"plaster")
        if axis=="x": hit((a+b)/2,floor+2.1,fixed,b-a,4.2,.20)
        else: hit(fixed,floor+2.1,(a+b)/2,.20,4.2,b-a)

    def doorway(axis,fixed,a,b,trim):
        # A shallow transom and full-height jambs leave the opening open at shoe level.
        course(axis,fixed,a,b,2.67,1.53,.20,"plaster")
        course(axis,fixed,a,b,2.54,.13,.27,trim)
        if axis=="x": hit((a+b)/2,floor+3.37,fixed,b-a,1.66,.22)
        else: hit(fixed,floor+3.37,(a+b)/2,.22,1.66,b-a)
        for edge in (a,b):
            course(axis,fixed,edge-.052,edge+.052,0,2.54,.26,trim)
            if axis=="x": hit(edge,floor+1.27,fixed,.104,2.54,.26)
            else: hit(fixed,floor+1.27,edge,.26,2.54,.104)

    def side(x,start,end,openings,trim):
        cursor=start
        for mid,width in openings:
            a,b=mid-width/2,mid+width/2
            wall("z",x,cursor,a,trim)
            doorway("z",x,a,b,trim)
            cursor=b
        wall("z",x,cursor,end,trim)

    def shop(title,department,left,right,front,back,door,width,window,palette,flank):
        trim,paint=palette
        outward=1 if back<front else -1
        item("Shopfront - "+title)
        sections=sorted([(door-width/2,door+width/2,"door"),(*window,"window")])
        cursor=left
        for a,b,kind in sections:
            wall("x",front,cursor,a,trim)
            if kind=="door": doorway("x",front,a,b,trim)
            else: wall("x",front,a,b,trim,True)
            cursor=b
        wall("x",front,cursor,right,trim)
        sign_z=front+outward*.17
        span=right-left
        center=(left+right)/2
        # Continuous signboard and stepped cornice read at the far stair.
        box(center,floor+2.66,sign_z,span,.78,.13,paint)
        for height,thick,mat in [(2.63,.055,"brass"),(3.442,.055,"brass"),(3.498,.10,trim)]:
            box(center,floor+height,sign_z,span+.08,thick,.23,mat)
        signs.append((title,(center,floor+2.748,sign_z+outward*.079),1.14,0 if outward>0 else math.pi))
        ends=(back,front-.101) if outward>0 else (front+.101,back)
        openings=[(-7.25,2.6)] if back<front else [(4.25,2.85),(9.45,2.55)]
        if title=="渝州钟表行": openings=[(4.25,3.60),(9.45,3.55)]
        for end_x in (left,right):
            item("Shop return - "+title+str(end_x))
            side(end_x,*ends,openings,trim)
        # On the corner facing the stairs the projecting enamel sign can be read side-on.
        x=right if flank==1 else left
        z=front-outward*1.32
        box(x+flank*.158,floor+2.47,z,.104,.67,2.50,paint)
        for h in (2.46,3.14): box(x+flank*.161,floor+h,z,.124,.027,2.56,"brass")
        signs.append((title,(x+flank*.225,floor+2.58,z),.76,flank*math.pi/2))
        # Mount a double-sided hanging blade high above the public aisle.
        at=door+.72
        z=front+outward*.54
        rod((at,floor+3.77,front),(at,floor+3.77,front+outward*.88),.026,"brass",12)
        for dz in (-.22,.22):
            rod((at,floor+3.39,z+dz),(at,floor+3.77,z+dz),.013,"brass",10)
        box(at,floor+2.84,z,.055,.55,.74,paint)
        for sign in (-1,1):
            signs.append((department,(at+sign*.045,floor+2.92,z),.65,sign*math.pi/2))

    shop("渝州钟表行","钟表",-22.03,-11.85,-.78,11.94,-19.95,3.36,(-18.18,-15.32),
         ("wood","frame"),-1)
    shop("山城书社","书刊",-9.78,9.24,-.90,11.94,-2.25,2.96,(3.68,7.50),
         ("stove glaze","ink_blue"),-1)
    shop("旅行箱包部","箱包",11.47,22.26,-.78,11.94,19.98,2.90,(14.28,17.60),
         ("wood","flask_red"),1)
    shop("文化用品部","文具",-.75,9.24,-3.18,-11.94,.95,2.35,(3.91,7.64),
         ("stove glaze","radio trim"),1)

    # The first return seen from each stair is a shop display at eye level.
    item("Clock shop - landing dial")
    x,z=-22.03,.47
    for depth,r,mat in [(.135,.497,"wood"),(.180,.457,"brass"),(.211,.416,"wares")]:
        rod((x-depth,floor+1.78,z),(x-depth-.035,floor+1.78,z),r,mat,64)
    for j in range(12):
        a=j*math.tau/12
        rod((x-.252,floor+1.78+.31*math.cos(a),z+.31*math.sin(a)),
            (x-.252,floor+1.78+.37*math.cos(a),z+.37*math.sin(a)),.014,"frame",8)
    for a,length in [(1.2,.29),(-.86,.21)]:
        rod((x-.266,floor+1.78,z),(x-.266,floor+1.78+length*math.cos(a),z+length*math.sin(a)),.018,"frame",10)

    for name,x,z,side,tile in [("Travel window ticket",22.26,.57,1,2),
                               ("Bookshop new arrivals",-9.78,.56,-1,5),
                               ("Stationery circular",9.24,-4.47,1,3)]:
        item(name)
        box(x+side*.135,floor+1.04,z,.058,1.32,1.06,"wood")
        print_face(mesh,tile,[(x+side*.17,floor+1.075+v*1.25,z-side*(u-.5)*.98)
                              for u,v in ((0,0),(1,0),(1,1),(0,1))])
        box(x+side*.17,floor+1.02,z,.103,.038,1.12,"brass")

    # Clock shop: a wall of display regulators, with real dials, hands and pendulums.
    item("Shop goods - pendulum cabinet")
    x=-12.16
    for j in range(3):
        z=6.09+j*.69
        box(x,floor+.70,z,.32,1.80,.64,"wood")
        box(x-.172,floor+.77,z,.025,.95,.45,"radio bezel")
        rod((x-.20,floor+1.68,z),(x-.20,floor+.96,z+.025*(j-1)),.012,"brass",10)
        rod((x-.185,floor+.96,z+.025*(j-1)),(x-.224,floor+.96,z+.025*(j-1)),.108,"brass",24)
        for dx,r,mat in [(.18,.278,"brass"),(.204,.246,"wares")]:
            rod((x-dx,floor+2.10,z),(x-dx-.020,floor+2.10,z),r,mat,32)
        for k in range(12):
            a=k*math.tau/12
            rod((x-.230,floor+2.10+.193*math.cos(a),z+.193*math.sin(a)),
                (x-.230,floor+2.10+.218*math.cos(a),z+.218*math.sin(a)),.009,"frame")
        for a,r in ((-.85-j*.22,.125),(1.6+j*.9,.18)):
            rod((x-.245,floor+2.10,z),(x-.245,floor+2.10+r*math.cos(a),z+r*math.sin(a)),.010,"frame")
        hit(x-.045,floor+1.60,z,.46,1.8,.64)

    # Freestanding two-sided book display between the window islands, with tilted covers.
    item("Shop goods - illustrated editions")
    x,z=-.55,6.53
    box(x,floor,z,1.90,.17,1.17,"wood",True)
    for level in range(2):
        h=floor+.17+level*.51
        d=.94-level*.36
        box(x,h,z,1.78,.45,d,"wood",True)
        for face in (-1,1):
            for j in range(4):
                xx=x-.64+j*.43
                def page(u,v):
                    return (xx+face*(u-.5)*.37,h+.045+v*.38,z+face*(d/2+.056-.043*v))
                print_patch(mesh,(j+level+int(face>0))%4,page)
            box(x,h+.018,z+face*(d/2+.053),1.82,.035,.065,"brass")

    # Weekenders: curved bodies, stitched leather ends and two arched handles.
    item("Shop goods - soft luggage bench")
    table(12.30,floor,1.46,.90,2.45,.62)
    for j,body in enumerate(("weave","stove glaze")):
        z=.87+j*1.09
        y=floor+.62
        rounded_case(mesh,12.30,y,z,[(0,.50,.77,.08),(.05,.55,.86,.10),
            (.20,.57,.89,.12),(.35,.48,.83,.12),(.405,.35,.71,.10)],body)
        for zz in (z-.25,z+.25):
            for i in range(12):
                def handle(t):
                    a=t*math.pi/12
                    return (12.30-.137*math.cos(a),y+.394+.113*math.sin(a),zz)
                rod(handle(i),handle(i+1),.014,"wood",10)
        box(12.595,y+.15,z,.009,.105,.14,"tea_paper_plain")
        hit(12.30,y+.255,z,.57,.51,.89)

    # A fitted travel outfitter occupies the solid pier between the two side doors.
    item("Shop goods - sun hats and shoulder bags")
    x,z=21.91,6.83
    for h in (.26,1.02,1.79):
        box(x,floor+h,z,.42,.045,2.11,"wood")
        box(x-.21,floor+h,z,.026,.047,2.11,"brass")
    for dz in (-1.0,1.0):
        box(x+.13,floor,z+dz,.09,2.25,.074,"wood")
    hit(x,floor+1.01,z,.44,2.02,2.11)
    for k in range(3):
        zz=z+(k-1)*.66
        turned(x-.04,floor+1.835,zz,[(0,.27),(.030,.29),(.047,.188),(.16,.154),(.19,.094)],"bamboo",32)
        turned(x-.04,floor+1.876,zz,[(0,.189),(.036,.181)],("flask_red","ink_blue","wood")[k],32)
        for level in (0,1):
            y=floor+(.305,1.065)[level]
            rounded_case(mesh,x,y,zz,[(0,.20,.40,.048),(.07,.28,.49,.062),(.28,.23,.47,.061),
                (.34,.14,.41,.045)],("bolt_indigo","weave","bolt_madder")[(k+level)%3])
            for i in range(10):
                def loop(t):
                    a=t*math.pi/10
                    return x-.014,y+.33+.124*math.sin(a),zz+.12*math.cos(a)
                rod(loop(i),loop(i+1),.012,"wood",8)
            box(x-.124,y+.22,zz,.020,.056,.067,"brass")

    # Drafting counter: angled drawing board, rolled plans and an upright pencil display.
    item("Shop goods - drawing supply counter")
    table(5.40,floor,-8.86,3.15,1.03,.85)
    for j in range(4):
        zz=-9.12+j*.14
        rod((4.04,floor+.93,zz),(4.70+.08*j,floor+.93,zz),.067,"tea_paper_plain",20)
    def drawing(u,v):
        return (4.85+u*.92,floor+.865+v*.14,-8.46-v*.72)
    print_patch(mesh,1,drawing)
    box(5.3,floor+.854,-8.438,.99,.025,.045,"wood")
    for j in range(3):
        xx=6.01+j*.29
        turned(xx,floor+.85,-8.91,[(0,.105),(.18,.12),(.202,.118)],"stove glaze",16)
        for k in range(6):
            a=k*math.pi/3
            tip=(xx+.097*math.cos(a),floor+1.22+.018*(k%3),-8.91+.097*math.sin(a))
            rod((xx+.044*math.cos(a),floor+1.04,-8.91+.044*math.sin(a)),tip,.012,
                ("flask_red","wood","ink_blue")[j],8)

    # Color, local print and brass frames identify the public side of the blind piers.
    for xx,z,direction,tile in [(-13.64,-.78,-1,4),(-6.87,-.90,-1,5),
                                (12.96,-.78,-1,2),(3.07,-3.18,1,3)]:
        item("Shop bill "+str(xx))
        zz=z+direction*.135
        box(xx,floor+1.22,zz,1.01,1.20,.040,"wood")
        print_face(mesh,tile,[(xx+direction*(u-.5)*.94,floor+1.255+v*1.13,zz+direction*.022)
                              for u,v in ((0,0),(1,0),(1,1),(0,1))])
    return signs
