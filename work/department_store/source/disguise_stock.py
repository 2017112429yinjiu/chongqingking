"""Real merchandise and the open positions beside it. Coordinates are Godot metres."""
import math
from market_articles import third_floor_article

def shelf_bay(name, kind, floor, rise, z, xs, approach):
    return (name, kind, floor, rise, [(x,z) for x in xs], (0,approach))


def build(section,item,mesh,box,rod,turned,hit,table,crate,basin,canister,bays):
    section("14 Shelves and public amenities")
    pools={}
    evidence=[]
    seen=set()
    for name,cx,width,kind in [("Weighing pallet",17.56,4.95,"carton"),("Loading pallet",29.05,4.52,"cooler")]:
        center=cx-width*.25
        z=-5.35 if kind=="carton" else -7.45
        bays.append(shelf_bay(name,kind,0,.353,z,[center-.48,center+.49],-1))

    bays.extend([
        ("Low entrance plants","plant",0,0,[(-19.85,10.97),(-17.94,11.05)],(0,-1)),
        ("Tea gallery plants","plant",4.2,0,[(30.92,6.72),(30.82,8.85),(30.85,10.24)],(-1,0)),
        ("Tea window plants","plant",4.2,0,[(-30.91,-8.31),(-30.78,-10.85)],(1,0)),
        ("Sales waste bins","bin",0,0,[(2.55,11.18),(4.45,11.18)],(0,-1)),
        ("Loading waste bins","bin",0,0,[(31.12,-.10),(31.18,1.42)],(-1,0)),
        ("Tea wash bins","bin",4.2,0,[(13.75,8.88),(13.79,10.60)],(1,0)),
        ("Low entrance boards","board",0,0,[(-17.87,4.41),(-17.90,8.57)],(-1,0)),
        ("Tea gallery boards","board",4.2,0,[(-18.60,-1.87),(-16.57,-1.92)],(0,1)),
        ("Weighing hand trucks","truck",0,0,[(14.07,8.37),(14.06,10.94)],(1,0)),
        ("Upper delivery trucks","truck",4.2,0,[(28.29,-.63),(29.48,-.78)],(0,1)),
        ("Upper delivery boxes","carton",4.2,0,[(27.73,-4.64),(28.76,-4.56),(29.80,-4.73)],(0,-1)),
        ("Cold dispatch","cooler",0,0,[(27.15,7.30),(28.05,7.32)],(0,-1)),
        ("Tailoring seats","stool",0,0,[(-6.65,-.45),(-4.97,-.47)],(0,-1)),
        ("West tea seats","stool",4.2,0,[(-28.76,3.59),(-30.02,3.46)],(0,-1)),
        ("Tea refill flasks","flask",4.2,.56,[(27.32,7.24),(27.86,7.24),(28.45,7.24)],(0,-1)),
    ])

    def sign(x,y,z,w,h,tile,back=False):
        u,v=(tile%2)*.5, .5 if tile<2 else 0
        dx=-w/2 if back else w/2
        pts=[(x-dx,y,z),(x+dx,y,z),(x+dx,y+h,z),(x-dx,y+h,z)]
        mesh(pts,[(0,1,2,3)],"public_signs",[[(u,v),(u+.5,v),(u+.5,v+.5),(u,v+.5)]])

    # A serving shelf at the bench carries the glass-lined bottles and cups.
    item("Disguise display - Window flask service")
    table(27.88,4.2,7.24,1.90,.71,.56,"wood")
    for dx in (-.70,-.55):
        turned(27.88+dx,4.76,7.45,[(0,.051),(.10,.062),(.106,.058),(.013,.045)],"wares",20)

    item("Store fitting - Parcel wrapping ledge")
    table(3.49,0,11.27,1.27,.75,.83)
    for i in range(4):
        box(3.31+i*.012,.83+i*.009,11.23,.63,.009,.38,"carton")
    rod((3.81,.918,11.11),(3.81,.918,11.47),.087,"weave",24)
    for dx in (-.17,.17):
        box(3.45+dx,.869,11.20,.17,.008,.24,"wares")
        for j in range(5): box(3.45+dx,.878,11.13+j*.026,.12,.002,.006,"ink_blue")

    item("Store fitting - Entrance plant care")
    turned(-18.90,0,11.24,[(0,.12),(.06,.159),(.264,.152),(.281,.122)],"stove glaze")
    rod((-18.80,.095,11.24),(-18.59,.308,11.24),.038,"tinplate")
    for dx in (-.10,.10):
        rod((-18.90+dx,.236,11.24),(-18.90+dx,.393,11.24),.012,"tinplate")
    rod((-19.0,.393,11.24),(-18.80,.393,11.24),.012,"bamboo")
    hit(-18.85,.20,11.24,.46,.4,.32)

    item("Store fitting - Loading sweep station")
    for xx in (30.69,31.07):
        rod((xx,.12,.68),(xx+.10,1.16,.65),.022,"bamboo")
    box(30.69,.065,.68,.32,.11,.08,"weave")
    box(31.07,.012,.69,.25,.026,.22,"tinplate")
    box(31.07,.036,.59,.25,.083,.025,"tinplate")
    hit(30.91,.58,.65,.73,1.16,.27)

    item("Store fitting - Tea wash returns")
    table(13.89,4.2,9.72,.62,.72,.62,"wood")
    for j in range(3): basin(13.89,4.82+j*.026,9.72)
    hit(13.89,4.946,9.72,.67,.25,.67)

    item("Store fitting - Upper delivery tally desk")
    table(29.50,4.2,-3.0,1.65,.73,.81)
    for j in range(3):
        box(29.22,5.01+j*.034,-3.0,.46,.034,.32,"wood" if j==0 else "wares")
    for k in range(6): box(29.22,5.112,-3.1+k*.031,.31,.002,.005,"ink_blue")
    box(29.99,5.01,-3.01,.16,.063,.14,"radio bezel")
    turned(29.99,5.073,-3.01,[(0,.035),(.056,.029),(.079,.043)],"wood")
    box(29.24,5.01,-3.27,.41,.31,.028,"wood")
    sign(29.24,5.03,-3.253,.38,.27,3)

    # Slatted stock steps on the service side of the eight glazed counters.
    for x in (-15,-8,-1,6):
        for z in (5.39,9.49):
            item("Store fitting - Counter footboard %d %.2f"%(x,z))
            for dx in (-1.50,0,1.50): box(x+dx,0,z,.10,.176,.52,"wood")
            for dz in (-.166,0,.166): box(x,.176,z+dz,3.60,.044,.143,"rubbed_edge")
            hit(x,.11,z,3.60,.22,.49)

    def shape(kind,x,y,z):
        def b(u,h,v,w,height,d,mat):
            box(x+u,y+h,z+v,w,height,d,mat)
        def r(a,c,rad,mat,n=12):
            rod((x+a[0],y+a[1],z+a[2]),(x+c[0],y+c[1],z+c[2]),rad,mat,n)
        def profile(u,h,v,rings,mat,n=28):
            turned(x+u,y+h,z+v,rings,mat,n)
        def body(w,h,d):
            hit(x,y+h/2,z,w,h,d)
        if kind=="crate":
            crate(x,y,z)
            body(.705,.355,.465)
        elif kind=="stool":
            table(x,y,z,.53,.51,.45)
        elif kind=="basin":
            basin(x,y,z)
            body(.67,.197,.67)
        elif kind=="tin":
            canister(x,y,z,"biscuit")
            body(.45,.299,.45)
        elif kind=="cooler":
            b(0,0,0,.68,.43,.49,"wares")
            b(0,.43,0,.70,.07,.51,"ink_blue")
            for u in (-.25,.25): b(u,.33,.25,.066,.123,.025,"brass")
            b(0,.50,0,.27,.04,.06,"frame")
            body(.70,.54,.525)
        elif kind=="carton":
            b(0,0,0,.64,.48,.53,"carton")
            b(0,.48,0,.084,.005,.53,"tape")
            b(0,.33,.266,.084,.15,.006,"tape")
            b(-.135,.14,.267,.18,.116,.006,"wares")
            for k in range(6): b(-.208+k*.018,.16,.272,.006,.054,.003,"ink_blue")
            body(.64,.485,.544)
        elif kind=="plant":
            profile(0,0,0,[(0,.18),(.024,.224),(.048,.229),(.058,.204)],"terracotta")
            profile(0,.043,0,[(0,.146),(.25,.202),(.265,.220),(.309,.219),(.323,.198)],"terracotta")
            profile(0,.353,0,[(0,.191),(.008,.19)],"bank")
            for i in range(17):
                a=i*2.40
                dx,dz=math.cos(a),math.sin(a)
                span=.21+.13*(i%4)/3
                length=.39+.26*((i*5)%9)/8
                pts=[]
                for j,(rad,up,width) in enumerate(((.035,0,.009),(.25,.53,.047),(.56,1,.062),(.83,1.06,.046),(1,.88,.002))):
                    u,v=span*rad*dx,span*rad*dz
                    for side in (-1,0,1):
                        pts.append((x+u-side*width*dz,y+.36+length*up+(.016 if side==0 else 0),z+v+side*width*dx))
                faces=[(j*3+k,j*3+k+1,j*3+k+4,j*3+k+3) for j in range(4) for k in range(2)]
                mesh(pts,faces,"leaf" if i%3 else "frame")
            b(0,.34,.143,.015,.16,.015,"bamboo")
            b(0,.459,.155,.138,.088,.010,"wares")
            sign(x,y+.46,z+.161,.135,.086,2)
            body(.46,.37,.46)
            hit(x,y+.68,z,.48,.62,.47)
        elif kind=="bin":
            # Enamel pedal bin with a rounded rectangular body and hinged lid.
            def shell(w,d,r,h):
                coords=[]
                for signx,signz,start in [(1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)]:
                    for i in range(5):
                        a=math.radians(start+i*22.5)
                        coords.append((x+signx*(w/2-r)+r*math.cos(a),y+h,z+signz*(d/2-r)+r*math.sin(a)))
                return coords
            rings=[shell(w,d,.067,h) for w,d,h in [(.34,.32,.02),(.40,.37,.065),(.42,.39,.52),(.43,.40,.548)]]
            faces=[(j*20+i,j*20+(i+1)%20,(j+1)*20+(i+1)%20,(j+1)*20+i) for j in range(3) for i in range(20)]
            mesh(sum(rings,[]),[tuple(reversed(f)) for f in faces],"stove glaze")
            profile(0,0,0,[(0,.165),(.026,.17)],"radio bezel")
            b(0,.546,0,.421,.041,.39,"tinplate")
            b(0,.093,.219,.152,.03,.106,"radio bezel")
            b(0,.351,.196,.178,.087,.015,"wares")
            sign(x,y+.35,z+.205,.174,.086,1)
            for u in (-.11,.11): b(u,.516,-.19,.055,.061,.046,"frame")
            body(.43,.587,.40)
        elif kind=="board":
            for u in (-.222,.222):
                for s in (-1,1): r((u,0,s*.224),(u,.93,0),.023,"wood")
            b(0,.324,.015,.50,.56,.035,"frame")
            sign(x,y+.37,z+.035,.419,.46,0)
            sign(x,y+.37,z-.005,.419,.46,0,True)
            body(.50,.94,.49)
        elif kind=="truck":
            for u in (-.256,.256):
                r((u-.035,.137,-.062),(u+.035,.137,-.062),.137,"radio bezel",24)
                r((u-.039,.137,-.062),(u+.039,.137,-.062),.062,"tinplate",16)
                r((u*.76,.09,-.03),(u*.76,1.06,-.196),.021,"frame")
                r((u*.76,1.06,-.196),(u*.76,1.155,-.245),.026,"radio bezel")
            for h in (.29,.57,.88):
                r((-.20,h,-.03-h*.145),(.20,h,-.03-h*.145),.016,"tinplate")
            b(0,.019,.115,.52,.042,.38,"rack enamel")
            b(0,.71,-.136,.245,.13,.02,"stove glaze")
            body(.595,1.17,.57)
        elif kind=="basket":
            profile(0,0,0,[(0,.163),(.04,.195),(.212,.240),(.232,.245),(.239,.221),(.041,.15)],"weave")
            profile(0,.218,0,[(0,.244),(.016,.247)],"bamboo")
            for i in range(16):
                a,c=i*math.pi/16,(i+1)*math.pi/16
                r((.228*math.cos(a),.228+.222*math.sin(a),0),
                  (.228*math.cos(c),.228+.222*math.sin(c),0),.015,"bamboo")
            b(0,.108,.228,.144,.085,.011,"wares")
            body(.49,.464,.49)
        elif kind=="flask":
            profile(0,0,0,[(0,.095),(.02,.12),(.337,.12),(.393,.086),(.407,.067)],"flask_red")
            for h in (.037,.314): profile(0,h,0,[(0,.122),(.014,.122)],"brass")
            profile(0,.405,0,[(0,.074),(.052,.074),(.065,.055)],"tinplate")
            for h in (.12,.29): r((.10,h,0),(.166,h,0),.011,"tinplate")
            r((.166,.12,0),(.166,.29,0),.015,"radio bezel")
            b(0,.174,.119,.115,.078,.008,"wares")
            body(.32,.47,.25)
        else:
            third_floor_article(kind,x,y,z,mesh,box,rod,turned,hit)

    for i,(zone,kind,floor,rise,slots,approach) in enumerate(bays):
        category="window" if kind=="plant" else "table" if kind in ("stool","flask") or "table" in zone.lower() else "shelf" if rise else "service"
        pool={"density":category,"kind":kind,"half_turn":kind in ("basin","tin","basket","crate","stool","carton","suitcase","periodical"),
              "members":[],"slots":[[x,floor+rise,z] for x,z in slots]}
        pools["disguise_stock_%02d"%i]=pool
        members=[]
        for n,(ax,az) in enumerate(slots):
            name="Disguise sample - "+kind if kind not in seen else "Disguise stock - %s %d"%(zone,n+1)
            seen.add(kind)
            members.append(name)
            item(name)
            pool["members"].append({"name":name,"home":[ax,floor+rise,az]})
            shape(kind,ax,floor+rise,az)
        evidence.append(dict(zone=zone,kind=kind,floor=floor,rise=rise,slots=slots,
                             approach=approach,members=members))
    return pools,evidence
