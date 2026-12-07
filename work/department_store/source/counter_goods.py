"""Close-range articles for the customer service, reading and tea counters."""
import math
import random
from store_surfaces import rounded_case


def print_patch(mesh,page,point,us=(0,1),vs=(0,1),cell=None):
    """Map a continuous sheet across its folds; v runs from bottom to masthead."""
    width,height=.25,.5
    left,bottom=(page%4)*width,1-(page//4+1)*height
    if cell is not None:
        width/=3
        height/=7
        left+=(cell%3)*width
        bottom+=(6-cell//3)*height
    for a,b in zip(us,us[1:]):
        for c,d in zip(vs,vs[1:]):
            corners=[(a,c),(b,c),(b,d),(a,d)]
            uv=[(left+width*(.012+.976*u),bottom+height*(.012+.976*v)) for u,v in corners]
            mesh([point(u,v) for u,v in corners],[(0,1,2,3)],"counter_print",[uv])


def folded_paper(mesh,x,y,z,w,d,angle,page):
    co,si=math.cos(angle),math.sin(angle)
    def at(u,v,lift):
        dx,dz=(u-.5)*w,(.5-v)*d
        crease=.009*math.exp(-abs(u-.53)*16)+.016*max(0,1-u*4)*v**3
        return (x+dx*co-dz*si,y+lift+crease,z+dz*co+dx*si)
    breaks=(0,.12,.45,.53,.65,1)
    # Nested leaves expose a few irregular edges under the masthead.
    for j in range(3):
        lift=.002+j*.0022
        points=[at(u+.007*j,v-.005*j,lift) for u in breaks for v in (0,1)]
        mesh(points,[(k,k+2,k+3,k+1) for k in range(0,len(points)-2,2)],"tea_paper_plain")
    print_patch(mesh,page,lambda u,v:at(u,v,.010),breaks,(0,.74,1))


def bench(mesh,rod,hit,x,y,z,w,d,h):
    # Slatted seat with radiused ends, splayed tubular trestles and bolted back.
    for i in range(4):
        dz=(i-1.5)*d/4
        slat=d/4-.009
        rounded_case(mesh,x,y+h-.063,z+dz,[(0,w-.012,slat-.012,.027),(.012,w,slat,.032),
                     (.049,w,slat,.032),(.063,w-.012,slat-.012,.027)],"wood")
    for sx in (-1,1):
        xx=x+sx*w*.398
        for sz in (-1,1):
            rod((xx+sx*.042,y+.021,z+sz*d*.422),(xx,y+h-.068,z+sz*d*.323),.031,"frame",12)
        rod((xx,y+h-.077,z-d*.40),(xx,y+h-.077,z+d*.40),.030,"frame",12)
        rod((xx,y+h-.078,z-d*.30),(xx,y+h+.44,z-d*.49),.026,"frame",12)
    for i in range(2):
        ht=h+.17+i*.126
        zz=z-d*.455-i*.019
        rounded_case(mesh,x,y+ht,zz,[(0,w-.052,.046,.016),(.013,w-.04,.056,.02),
                     (.094,w-.04,.056,.02),(.107,w-.052,.046,.016)],"wood")
        for sx in (-1,1): rod((x+sx*w*.398,y+ht+.052,zz+.026),(x+sx*w*.398,y+ht+.052,zz+.034),.013,"brass",12)
    hit(x,y+h/2,z,w,h,d)
    hit(x,y+h+.27,z-d*.46,w-.04,.32,.076)


def open_ledger(mesh,rod,x,y,z):
    rounded_case(mesh,x,y,z,[(0,.53,.343,.017),(.012,.54,.35,.018),(.020,.531,.344,.017)],"wood")
    for side,page in [(-1,4),(1,5)]:
        cx=x+side*.127
        def surface(u,v,lift):
            near_spine=1-u if side==1 else u
            rise=.017*math.sin(math.pi*near_spine)+.007*(1-v)**3
            return cx+(u-.5)*.248,y+.020+rise+lift,z+(.5-v)*.316
        for j in range(4):
            points=[surface(u,v,.003*j) for u in (0,.25,.5,.75,1) for v in (0,1)]
            mesh(points,[(k,k+2,k+3,k+1) for k in range(0,8,2)],"tea_paper_plain")
        print_patch(mesh,page,lambda u,v:surface(u,v,.013),(0,.25,.5,.75,1),(0,.6,1))
    rod((x+.25,y+.030,z+.143),(x+.34,y+.035,z-.12),.008,"ink_blue",12)
    rod((x+.34,y+.035,z-.12),(x+.347,y+.033,z-.142),.005,"brass",10)


def locker_bank(mesh,box,rod,hit,x,z):
    rounded_case(mesh,x,0,z,[(0,3.70,.75,.035),(.038,3.76,.80,.04),(.15,3.76,.80,.04)],"radio bezel")
    hit(x,.075,z,3.77,.15,.81)
    hit(x,1.14,z,3.85,1.98,.83)
    box(x,.15,z+.375,3.82,1.94,.064,"frame")
    for i in range(8):
        box(x+(i-3.5)*.535,.15,z,.047,1.97,.82,"locker paint")
    for row in range(4):
        box(x,.15+row*.641,z,3.81,.040,.82,"locker paint")
    rounded_case(mesh,x,2.09,z,[(0,3.88,.85,.048),(.035,3.89,.86,.05),
                 (.070,3.86,.84,.047),(.105,3.79,.78,.04)],"locker paint")
    for row in range(3):
        for col in range(7):
            number=(2-row)*7+6-col
            xx=x+(col-3)*.535
            yy=.193+row*.641
            angle=math.radians({4:57,16:24}.get(number,0))
            def p(u,v,depth):
                return (xx+.242+u*math.cos(angle)+depth*math.sin(angle),yy+v,
                        z-.410+u*math.sin(angle)-depth*math.cos(angle))
            # Pressed steel skin has a rolled shoulder and a recessed central panel.
            rings=[(.0,.0,.0),(.003,.003,.020),(.013,.013,.032),(.033,.032,.032),(.043,.041,.022)]
            pts=[p(u,v,dd) for du,dv,dd in rings for u,v in [(-.49+du,dv),(-du,dv),(-du,.583-dv),(-.49+du,.583-dv)]]
            faces=[(k,k//4*4+(k+1)%4,k//4*4+(k+1)%4+4,k+4) for k in range(16)]
            mesh(pts,faces+[(16,17,18,19)],("locker sage","locker paint","locker teal")[(col+row*2)%3])
            for v in (.10,.137,.174):
                # The projecting louvre casts a real shadow across the vent.
                lip=[p(u,v+dv,dd) for u in (-.375,-.13) for dv,dd in [(0,.023),(.005,.038),(.018,.032),(.023,.023)]]
                mesh(lip,[(k,k+4,k+5,k+1) for k in range(3)],"locker teal")
            for va in (.11,.44): rod(p(-.045,va,.031),p(-.045,va+.047,.031),.011,"tinplate",12)
            for va in (.25,.319): rod(p(-.41,va,.026),p(-.41,va,.061),.010,"brass",12)
            rod(p(-.41,.25,.061),p(-.41,.319,.061),.012,"radio bezel",14)
            rod(p(-.35,.295,.024),p(-.35,.295,.032),.019,"brass",20)
            rod(p(-.35,.291,.033),p(-.35,.300,.033),.003,"radio bezel",8)
            plate=[p(u,v,.026) for u,v in [(-.35,.378),(-.14,.378),(-.14,.475),(-.35,.475)]]
            mesh(plate,[(0,1,2,3)],"brass")
            print_patch(mesh,6,lambda u,v:p(-.151-.188*u,.388+.076*v,.0275),cell=number)
            if angle:
                depth=.49*math.sin(angle)
                hit(xx,yy+.29,z-.41-depth/2,.48,.58,depth+.04)
                for k in range(2):
                    rounded_case(mesh,xx,yy+k*.068,z-.16,
                                 [(0,.310,.29,.04),(.015,.33,.30,.05),(.054,.32,.29,.05),(.067,.30,.27,.045)],
                                 ("bolt_madder","bolt_ochre")[k] if number==4 else "weave")
            if number in (1,6,12):
                chain=[p(-.35+.019*math.cos(k*math.tau/12),.261+.026*math.sin(k*math.tau/12),.044) for k in range(12)]
                for k in range(12): rod(chain[k],chain[(k+1)%12],.003,"brass",8)
                rod(p(-.35,.243,.045),p(-.36,.189,.046),.005,"brass",10)
                rod(p(-.36,.198,.045),p(-.375,.198,.045),.004,"brass",8)


def parts_drawer(mesh,box,rod,x,y,z,number):
    pull=(.13 if number in (2,13) else .053 if number in (7,18) else .012)
    front=z-pull
    # Raised sides and a lowered scoop front leave the open bins readable.
    box(x,y,z+.035,.439,.022,.28+pull,"wood")
    for side in (-1,1):
        xx=x+side*.210
        verts=[(xx+dx,y+ht,zz) for dx in (-.009,.009)
               for zz,ht in [(front,.018),(front,.202),(front+.068,.268),(z+.18,.29),(z+.18,.018)]]
        mesh(verts,[(0,1,2,3,4),(9,8,7,6,5)]+[(i,(i+1)%5,(i+1)%5+5,i+5) for i in range(5)],"radio trim")
    outline=[(-.22,0),(.22,0),(.22,.217),(.11,.217),(.062,.180),(-.062,.180),(-.11,.217),(-.22,.217)]
    pts=[(x+dx,y+dy,front+dz) for dz in (0,.023) for dx,dy in outline]
    mesh(pts,[tuple(range(8)),tuple(range(15,7,-1))]+[(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)],"wood")
    box(x,y+.053,front-.005,.211,.089,.009,"brass")
    print_patch(mesh,7,lambda u,v:(x+.097-u*.194,y+.059+.075*v,front-.012),cell=number)
    for side in (-1,1): rod((x+side*.051,y+.159,front),(x+side*.051,y+.154,front-.027),.007,"brass",10)
    rod((x-.051,y+.154,front-.027),(x+.051,y+.154,front-.027),.008,"brass",12)
    if pull>.05:
        for k in range(2):
            cx=x-.078+k*.14
            rod((cx,y+.071,front+.047),(cx,y+.078,front+.047),.042,"brass",24)
            rod((cx,y+.078,front+.047),(cx,y+.081,front+.047),.018,"radio bezel",20)


def pastry(mesh,point,x,h,z,kind,seed):
    rng=random.Random(seed)
    rotation=rng.uniform(-.45,.45)
    stretch=rng.uniform(.93,1.05)
    def p(u,v,w):
        a,b=u*stretch,w/stretch
        return point(x+a*math.cos(rotation)-b*math.sin(rotation),h+v,z+b*math.cos(rotation)+a*math.sin(rotation))
    def mould(rings,n,lobes,ripple,aspect,material):
        verts=[]
        for yy,rr in rings:
            for k in range(n):
                a=k*math.tau/n
                r=rr*(1+ripple*math.cos(lobes*a))
                verts.append(p(r*math.cos(a),yy,r*aspect*math.sin(a)))
        sides=[(j*n+k,(j+1)*n+k,(j+1)*n+(k+1)%n,j*n+(k+1)%n) for j in range(len(rings)-1) for k in range(n)]
        mesh(verts,sides+[tuple(range((len(rings)-1)*n,len(rings)*n))[::-1]],material)
    def seed_grain(cx,cz,yy,rx,rz,angle,mat):
        pts=[p(cx,yy+.0019,cz)]
        for k in range(8):
            a=k*math.tau/8
            u,v=rx*math.cos(a),rz*math.sin(a)
            pts.append(p(cx+u*math.cos(angle)-v*math.sin(angle),yy,cz+u*math.sin(angle)+v*math.cos(angle)))
        mesh(pts,[(0,(k+1)%8+1,k+1) for k in range(8)],mat)
    if kind in (0,2):
        green=kind==2
        tint="mung cake" if green else "honey crust"
        mould([(0,.060),(.009,.070),(.040,.072),(.052,.067),(.057,.059)],48,12,.075,1,tint)
        mould([(.057,.045),(.061,.045),(.065,.039)],40,8,.14,1,"mung crest" if green else "toasted rim")
        for k in range(6):
            a=k*math.tau/6
            seed_grain(.020*math.cos(a),.020*math.sin(a),.066,.012,.0055,a,"mung cake" if green else "pastry")
        seed_grain(0,0,.066,.005,.005,0,"toasted rim")
    elif kind==1:
        # Three ropes of fried dough turn around the long axis of the twist.
        for strand,mat in enumerate(("honey crust","pastry","honey crust")):
            pts=[]
            for k in range(34):
                t=k/33
                a=t*math.tau*2.1+strand*math.tau/3
                taper=.44+.56*math.sin(t*math.pi)**.45
                for j in range(8):
                    b=j*math.tau/8
                    pts.append(p((t-.5)*.159,.029+(.016*math.sin(a)+.014*math.sin(b))*taper,
                                 (.022*math.cos(a)+.016*math.cos(b))*taper+.008*math.sin(t*math.pi)))
            mesh(pts,[(8*k+j,8*k+(j+1)%8,8*(k+1)+(j+1)%8,8*(k+1)+j)
                      for k in range(33) for j in range(8)]+[tuple(range(8)),tuple(range(264,272))],mat)
    else:
        mould([(0,.065),(.009,.073),(.035,.074),(.043,.067)],32,0,0,.61,"honey crust")
        for k in range(24):
            a=rng.uniform(0,math.tau)
            r=math.sqrt(rng.random())*.061
            seed_grain(r*math.cos(a),.60*r*math.sin(a),.044,.004,.002,rng.uniform(0,math.pi),"sesame" if k%6 else "toasted rim")
