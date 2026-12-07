"""Upper-storey tea service. Both seating plans use the same physical articles."""
import math
from paired_layout import new_pool, register
from counter_goods import pastry
from store_surfaces import rounded_case


def build(section, item, mesh, box, rod, turned, hit):
    section("12 Tea shop and window service")
    floor=4.2
    signs=[]
    pool=new_pool()

    def place(name,pose):
        nonlocal origin_x,origin_z,c,s
        origin_x,origin_z,yaw=pose
        c,s=round(math.cos(math.radians(yaw))),round(math.sin(math.radians(yaw)))
        item(name)

    def fixed(name,x,z,yaw=0):
        place("Store fitting - "+name,(x,z,yaw))

    def mobile(name,first,second):
        # Model in the first pose so the editable .blend opens in the split-table plan.
        name="Tea service - "+name
        place(name,first)
        register(pool,name,floor,first,second)

    origin_x=origin_z=s=0
    c=1
    def point(x,h,z):
        return origin_x+c*x+s*z, floor+h, origin_z-s*x+c*z

    def block(x,h,z,w,height,d,material,solid=False):
        box(*point(x,h,z),w if c else d,height,d if c else w,material,solid)

    def volume(x,mid,z,w,h,d):
        hit(*point(x,mid,z),w if c else d,h,d if c else w)

    def bar(start,end,r,mat,segments=10):
        rod(point(*start),point(*end),r,mat,segments)

    def profile(x,h,z,rings,mat,n=28):
        turned(*point(x,h,z),rings,mat,n)

    def arc(x,h,z,rx,ry,depth,r,material,start=0,end=math.pi):
        steps=max(12,round((end-start)*9))
        vertices=[]
        for j in range(steps+1):
            a=start+(end-start)*j/steps
            for k in range(8):
                roll=k*math.tau/8
                offset=r*math.cos(roll)
                vertices.append(point(x+(rx+offset)*math.cos(a),h+(ry+offset)*math.sin(a),
                                      z+depth*math.cos(a)+r*math.sin(roll)))
        faces=[(j*8+k,(j+1)*8+k,(j+1)*8+(k+1)%8,j*8+(k+1)%8)
               for j in range(steps) for k in range(8)]
        if end-start<math.tau:
            faces.extend([tuple(reversed(range(8))),tuple(range(steps*8,steps*8+8))])
        mesh(vertices,faces,material)

    def kettle(x,h,z,scale,metal):
        rings=[(0,.14),(.025,.19),(.08,.222),(.19,.225),(.25,.18),(.278,.12)]
        profile(x,h,z,[(a*scale,b*scale) for a,b in rings],metal,32)
        profile(x,h+.274*scale,z,[(0,.13*scale),(.024*scale,.134*scale),(.055*scale,.067*scale),
                                  (.065*scale,.033*scale),(.09*scale,.033*scale)],"wood")
        for dx in (-.175,.175):
            bar((x+dx*scale,h+.21*scale,z),(x+dx*scale,h+.29*scale,z),.017*scale,"radio bezel")
        arc(x,h+.29*scale,z,.175*scale,.19*scale,0,.016*scale,"radio bezel")
        bar((x+.14*scale,h+.09*scale,z+.067*scale),(x+.269*scale,h+.181*scale,z+.07*scale),.047*scale,metal)
        bar((x+.269*scale,h+.181*scale,z+.07*scale),(x+.326*scale,h+.258*scale,z+.07*scale),.032*scale,metal)
        volume(x,h+.14*scale,z,.40*scale,.28*scale,.40*scale)

    def flask(x,h,z,mat):
        profile(x,h,z,[(0,.099),(.018,.116),(.046,.120),(.318,.120),(.365,.112),(.402,.076)],mat)
        for base,r in ((.032,.121),(.300,.122),(.389,.082)):
            profile(x,h+base,z,[(0,r),(.013,r)],"brass")
        profile(x,h+.397,z,[(0,.081),(.053,.075),(.065,.060)],"tinplate")
        bar((x+.103,h+.101,z),(x+.166,h+.123,z),.012,"frame")
        bar((x+.166,h+.123,z),(x+.166,h+.293,z),.012,"frame")
        bar((x+.166,h+.293,z),(x+.108,h+.307,z),.012,"frame")
        volume(x,h+.228,z,.231,.456,.231)

    def gaiwan(x,h,z):
        profile(x,h,z,[(0,.047),(.010,.079),(.021,.084),(.024,.076)],"wares")
        profile(x,h+.02,z,[(0,.036),(.019,.046),(.056,.070),(.073,.072)],"wares")
        profile(x,h+.086,z,[(0,.073),(.007,.075)],"ink_blue")
        profile(x,h+.093,z,[(0,.066),(.013,.068),(.026,.043),(.032,.017),(.046,.022)],"wares")

    fixed("Tea cake sample cabinet",-25.24,.13)
    block(0,0,0,4.00,.12,.77,"frame",True)
    block(0,.12,0,4.10,.71,.85,"wood",True)
    block(0,.83,0,4.22,.09,.95,"rubbed_edge",True)
    for j in range(7):
        x=(j-3)*.565
        block(x,.19,.431,.527,.51,.026,"weave")
        block(x,.54,.454,.18,.025,.031,"brass")
    block(0,.92,-.324,4.01,1.45,.068,"frame",True)
    for dx in (-1.95,-.66,.66,1.95):
        block(dx,.92,.02,.084,1.48,.67,"wood",True)
    block(0,1.63,.04,4.02,.058,.66,"wood",True)
    for level,h in enumerate((.92,1.688)):
        for j in range(6):
            xx=(j-2.5)*.652
            # Upright wrapped tea cakes show the round paper face to the customer.
            r=.227 if j%2 else .245
            bar((xx,h+r,.09),(xx,h+r,.194),r,"weave",32)
            coords=[(math.cos(k*math.tau/32),math.sin(k*math.tau/32)) for k in range(32)]
            paper="tea_paper_red" if (j+level)%3 else "tea_paper_green"
            mesh([point(xx+u*r*.973,h+r+v*r*.973,.195) for u,v in coords],
                 [tuple(range(32))],paper,[[(.5+.50*u,.5+.50*v) for u,v in coords]])
            block(xx,h+.030,.231,.27,.027,.066,"wood")
            volume(xx,h+r,.13,.46,2*r,.12)
    block(0,2.39,0,4.23,.12,.78,"wood",True)
    block(0,2.48,.28,2.23,.32,.085,"frame",True)
    signs.append(("沱茶饼茶",point(0,2.52,.333),.40,0))
    # A framed seasonal bill and three hanging order tags belong to the fixed
    # sample cabinet. Keep the shelf itself and its hiding positions available.
    from store_surfaces import print_face
    block(-1.54,2.51,.12,.77,1.09,.065,"wood")
    print_face(mesh,1,[point(u,h,.156) for u,h in [(-1.89,2.54),(-1.19,2.54),(-1.19,3.57),(-1.89,3.57)]])
    for k,label in enumerate(["沱茶","花茶","毛尖"]):
        x=1.22+k*.30
        bar((x,2.36,.34),(x,2.54,.34),.012,"brass")
        block(x,2.048,.34,.264,.32,.028,"wares")
        signs.append((label,point(x,2.154,.358),.123,0))

    fixed("Copper kettle stove",-30.92,8.64,90)
    block(0,0,0,2.68,.13,1.07,"stone",True)
    block(0,.13,0,2.60,.73,.98,"stove glaze",True)
    block(0,.86,0,2.76,.094,1.09,"radio bezel",True)
    for row in range(3):
        block(0,.22+row*.22,.494,2.55,.009,.008,"stone")
        for j in range(5):
            block(-1.09+j*.49+(.17 if row%2 else 0),.23+row*.22,.495,.009,.20,.010,"stone")
    for xx in (-.64,.59):
        block(xx,.22,.505,.62,.39,.04,"radio bezel")
        block(xx,.25,.536,.54,.32,.03,"frame")
        for j in range(5): block(xx-.16+j*.078,.31,.553,.039,.12,.009,"radio bezel")
        block(xx,.53,.564,.25,.025,.03,"brass")
        profile(xx,.954,0,[(0,.326),(.036,.322)],"frame",36)
        kettle(xx,.990,0,1.37,"kettle copper" if xx<0 else "tinplate")
    bar((-1.12,.954,-.34),(-1.12,2.18,-.34),.084,"radio bezel")
    bar((-1.12,2.18,-.34),(-1.12,2.42,-.56),.085,"radio bezel")
    bar((-1.12,2.42,-.56),(-1.12,4.20,-.56),.085,"radio bezel")
    profile(-1.12,4.15,-.56,[(0,.149),(.049,.15)],"tinplate")
    for h,v in ((1.21,-.34),(1.82,-.34),(2.77,-.56),(3.57,-.56)):
        profile(-1.12,h,v,[(0,.088),(.033,.093)],"tinplate")

    fixed("Tea pastry display",17.98,-3.13)
    block(0,0,0,3.17,.13,.80,"frame",True)
    block(0,.13,0,3.28,.59,.86,"wood",True)
    for j in range(4):
        x=(j-1.5)*.76
        block(x,.22,-.437,.69,.40,.029,"weave")
        block(x,.522,-.459,.16,.025,.036,"brass")
    for h in (.72,1.15):
        block(0,h,0,3.35,.06,.94,"wood",True)
        for j in range(4):
            x=(j-1.5)*.79
            # Enamel dish with a short foot, sloping rim and indigo rolled lip.
            rounded_case(mesh,*point(x,h+.06,0),[(0,.59,.41,.045),(.011,.61,.43,.045),(.025,.68,.52,.06)],"wares")
            rounded_case(mesh,*point(x,h+.086,0),[(0,.68,.52,.06),(.008,.69,.53,.06)],"ink_blue")
            rounded_case(mesh,*point(x,h+.094,0),[(0,.657,.497,.057),(.002,.655,.495,.057)],"wares")
            for k in range(6):
                xx=x+(k%3-1)*.186
                zz=(k//3-.5)*.204
                pastry(mesh,point,xx,h+.096,zz,j,k+j*23+round(h*100))
            if h==.72:
                for side,angle in ((-1,math.pi),(1,0)):
                    block(x,h+.061,side*.333,.345,.108,.018,"frame")
                    signs.append((("菊花饼","小麻花","绿豆糕","芝麻薄脆")[j],point(x,h+.080,side*.350),.103,angle))
    for dx in (-1.64,0,1.64):
        for dz in (-.44,.44): block(dx,.78,dz,.042,.89,.047,"brass",True)
    for dz in (-.44,.44): block(0,.78,dz,3.24,.87,.019,"glass",True)
    for dx in (-1.64,1.64): block(dx,.78,0,.020,.87,.85,"glass",True)
    block(0,1.65,0,3.44,.10,1.01,"wood",True)
    for side,angle in ((-1,math.pi),(1,0)):
        block(0,1.68,side*.51,1.09,.22,.044,"frame",True)
        signs.append(("茶点",point(0,1.71,side*.541),.25,angle))

    fixed("Moon gate curio shelf",12.97,-3.52)
    block(0,0,0,1.89,.16,.59,"wood",True)
    block(0,.16,0,1.60,.42,.48,"weave",True)
    # A freestanding circular display frame, open to the booths behind it.
    for dz in (-.17,.17):
        arc(0,1.47,dz,.855,.882,0,.044,"wood",0,math.tau)
    for h,w in [(.82,1.08),(1.36,1.62),(1.87,1.42)]:
        block(0,h,0,w,.049,.39,"wood",True)
    for dx,h,ht in [(-.50,.87,.49),(.34,1.409,.46),(-.18,1.919,.33)]:
        block(dx,h,0,.045,ht,.34,"wood",True)
    for x,h,mat in [(-.20,.869,"tea_tin"),(.49,1.409,"wares"),(-.46,1.919,"kettle copper")]:
        profile(x,h,0,[(0,.085),(.033,.125),(.146,.128),(.253,.057),(.283,.070)],mat)
        volume(x,h+.14,0,.22,.28,.22)

    # Side chairs face +z in their local frame. Each teapot, flask and tray
    # is part of its table so the host moves the complete setting together.
    tables=[
        ("Counter",(-26.20,4.60,0),(-26.30,4.61,0),
         [((-27.18,4.60,90),(-27.28,4.61,90)),((-25.22,4.60,270),(-26.30,3.94,0))]),
        ("West booth",(-23.69,8.50,90),(-25.13,4.61,180),
         [((-23.69,7.51,0),(-24.15,4.61,270)),((-23.69,9.49,180),(-25.13,3.94,0))]),
        ("Window west",(13.48,-5.19,0),(15.64,-5.19,0),
         [((12.50,-5.19,90),(15.64,-5.94,0)),((14.46,-5.19,270),(15.64,-4.44,180))]),
        ("Window east",(18.18,-5.25,0),(16.81,-5.19,180),
         [((17.20,-5.25,90),(16.81,-5.94,0)),((19.16,-5.25,270),(16.81,-4.44,180))])]
    for i,(name,a,b,seats) in enumerate(tables):
        mobile(name+" tea table",a,b)
        for dx in (-.49,.49):
            for dz in (-.235,.235): block(dx,0,dz,.071,.71,.071,"wood",True)
            block(dx,.21,0,.045,.046,.49,"wood")
        block(0,.69,0,1.16,.078,.66,"rubbed_edge",True)
        block(0,.61,0,1.07,.083,.57,"wood")
        block(-.14,.768,0,.64,.024,.39,"wood",True)
        for dx in (-.398,.125): block(dx,.792,0,.012,.005,.337,"brass")
        kettle(-.19,.792,-.035,.57,"kettle copper" if i%2==0 else "wares")
        for dx,dz in ((-.342,.104),(.054,.089)): gaiwan(dx,.792,dz)
        flask(.39,.768,-.075,"flask_red" if i%2==0 else "ink_blue")
        for j,(seat_a,seat_b) in enumerate(seats):
            mobile(name+" chair "+str(j+1),seat_a,seat_b)
            for dx in (-.204,.204):
                for dz in (-.193,.193):
                    bar((dx*1.12,0,dz*1.13),(dx,.454,dz),.023,"bamboo")
                bar((dx,.19,-.193),(dx,.19,.193),.018,"bamboo")
                bar((dx,.43,-.193),(dx,.86,-.238),.022,"bamboo")
                bar((dx,.44,.154),(dx,.652,.129),.016,"bamboo")
                bar((dx,.652,.139),(dx,.69,-.218),.022,"bamboo")
            block(0,.422,0,.48,.060,.46,"weave",True)
            volume(0,.21,0,.44,.42,.42)
            for j in range(7):
                dx=(j-3)*.059
                bar((dx,.54,-.208),(dx,.83,-.244),.010,"bamboo")
            arc(0,.83,-.244,.21,.122,0,.022,"bamboo")
            volume(0,.687,-.226,.44,.41,.053)

    mobile("Thermos stand",(-23.76,6.48,0),(-23.14,4.36,90))
    for dx in (-.30,.30):
        for dz in (-.18,.18): block(dx,0,dz,.049,.73,.052,"wood",True)
    for h in (.14,.53): block(0,h,0,.69,.05,.46,"wood",True)
    for dx in (-.17,.16): flask(dx,.58,.01,"flask_red" if dx<0 else "frame")
    for dz in (-.19,.19): bar((-.32,.72,dz),(.32,.72,dz),.013,"brass")

    mobile("Cup return trolley",(15.71,-3.71,0),(14.26,-5.18,90))
    for dx in (-.42,.42):
        for dz in (-.212,.212):
            bar((dx-.032,.084,dz),(dx+.032,.084,dz),.081,"radio bezel")
            block(dx,.10,dz,.037,.84,.036,"brass")
    for h in (.20,.72): block(0,h,0,.95,.055,.56,"wood",True)
    for dx in (-.23,0,.23): gaiwan(dx,.775,0)
    flask(.30,.255,.05,"ink_blue")
    bar((-.447,.93,-.24),(-.447,.93,.24),.020,"wood")

    # The original booths already have enamel mugs at either side of the table.
    # Add a central serving tray and a flask at the free outer corner.
    for i,(name,x,z) in enumerate([("West",-26.18,8.81),("East I",13.55,-9.18),("East II",18.37,-9.18)]):
        place("Window booth tea tray "+name,(x,z,0))
        block(0,.784,-.03,.59,.027,.35,"wood",True)
        kettle(-.065,.811,-.059,.57,"kettle copper" if i==0 else "wares")
        gaiwan(.203,.811,.018)
        flask(-.824 if i==1 else .824,.784,-.051,"flask_red" if i!=1 else "frame")
    return signs,pool
