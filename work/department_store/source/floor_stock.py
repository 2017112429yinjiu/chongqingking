"""Ground-floor counter service and receiving stock, modelled at their split-bay positions."""
import math

from paired_layout import register


def build(section, item, mesh, box, rod, turned, hit, pool):
    section("13 Piece goods, appliance trials and goods inwards")
    fabrics = ("bolt_madder", "bolt_jade", "bolt_indigo", "bolt_ochre")
    x = z = 0

    def article(name, first, second):
        nonlocal x, z
        x, z, yaw = first
        assert yaw == 0
        name = "Shop stock - " + name
        item(name)
        register(pool, name, 0, first, second)

    def block(u, h, v, w, height, depth, material):
        box(x+u, h, z+v, w, height, depth, material)

    def solid(u, mid, v, w, height, depth):
        hit(x+u, mid, z+v, w, height, depth)

    def bar(a, b, r, mat, segments=12):
        rod((x+a[0], a[1], z+a[2]), (x+b[0], b[1], z+b[2]), r, mat, segments)

    def rolling_frame(w, d, top, material):
        for u in (-w*.41, w*.41):
            for v in (-d*.34, d*.34):
                bar((u-.028,.083,v),(u+.028,.083,v),.083,"radio bezel")
                block(u,.12,v,.045,top-.12,.047,"frame")
        for h in (.19,top):
            block(0,h,0,w,.052,d,material)
            block(0,h-.043,0,w-.055,.043,d-.035,"frame")
        solid(0,(top+.052)/2,0,w,top+.052,d)

    def carton(u, base, v, w, height, d, opened=False):
        if opened:
            for side in (-1,1):
                block(u+side*(w-.018)/2,base,v,.018,height,d,"carton")
                block(u,base,v+side*(d-.018)/2,w-.036,height,.018,"carton")
                # Splayed flaps with real edges and a visible corrugated underside.
                a=v+side*d*.5
                b=a+side*d*.21
                outline=[(x+u-w/2,base+height,z+a),(x+u+w/2,base+height,z+a),
                         (x+u+w/2,base+height+.096,z+b),(x+u-w/2,base+height+.096,z+b)]
                mesh(outline+[(xx,yy-.012,zz) for xx,yy,zz in outline],
                     [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],"carton")
            for j in range(3):
                block(u+(j-1)*w*.294,base+.024,v,w*.267,height*.90,d*.86,
                      ("ink_blue","weave","stove glaze")[j])
        else:
            block(u,base,v,w,height,d,"carton")
            block(u,base+height,v,w*.10,.005,d,"tape")
            block(u,base,v+d*.501,w*.10,height,.007,"tape")
        block(u-w*.24,base+height*.34,v+d*.5+.006,w*.26,height*.28,.006,"wares")
        for j in range(5):
            block(u-w*.327+j*w*.033,base+height*.405,v+d*.5+.011,.006,height*.11,.004,"ink_blue")

    article("Cutting table and measure",(-13.46,1.92,0),(-15.67,.48,90))
    for u in (-.79,.79):
        for v in (-.28,.28): block(u,0,v,.084,.90,.085,"wood")
        block(u,.25,0,.061,.068,.58,"wood")
    block(0,.26,0,1.59,.07,.06,"wood")
    block(0,.87,0,1.87,.085,.76,"rubbed_edge")
    for j,(u,mat) in enumerate(zip((-.58,-.06,.48),fabrics)):
        for layer in range(2+j%2):
            block(u,.955+layer*.039,.025,.45-layer*.012,.039,.54,mat)
        block(u,.959,.30,.43,.027,.16,mat)
        block(u,.68-j*.045,.384,.43,.301+j*.045,.018,mat)
    block(0,.956,-.309,1.71,.020,.058,"bamboo")
    for j in range(33):
        block(-.8+j*.05,.976,-.302,.007,.003,.036 if j%5==0 else .018,"ink_blue")
    solid(0,.54,0,1.87,1.08,.79)

    article("Bolt cradle",(-10.04,.91,0),(-13.87,1.91,90))
    rolling_frame(.77,1.09,.28,"wood")
    for j in range(6):
        u = (j%2-.5)*.31
        v = (j//2-1)*.316
        h = (.90,1.14,1.06)[j%3]
        bar((u,.332,v),(u+.034,.332+h,v),.138,fabrics[j%4],24)
        bar((u+.034,.331+h,v),(u+.036,.357+h,v),.056,"weave",20)
        bar((u+.036,.357+h,v),(u+.036,.36+h,v),.027,"radio bezel",20)
    for v in (-.51,.51):
        for u in (-.35,.35): block(u,.332,v,.041,.36,.046,"wood")
        block(0,.63,v,.73,.065,.041,"wood")
    for u in (-.35,.35): block(u,.63,0,.045,.065,1.04,"wood")
    solid(0,.904,0,.68,1.144,.975)

    article("Swatch drawers",(-11.75,1.89,0),(-12.33,1.89,0))
    block(0,.04,0,1.07,.59,.63,"wood")
    block(0,0,0,.99,.05,.56,"frame")
    block(0,.63,0,1.12,.052,.68,"wood")
    for j in range(3):
        block(0,.09+j*.173,.323,1,.15,.029,"radio trim")
        block(0,.146+j*.173,.347,.22,.025,.032,"brass")
    for j in range(5):
        block(-.07+j*.027,.682+j*.018,.014+j*.025,.72,.018,.43,fabrics[j%4])
    solid(0,.387,0,1.12,.774,.70)

    article("Fan trial stand",(1.13,1.79,0),(4.52,.67,90))
    rolling_frame(1.59,.70,.84,"wood")
    for u,mat in ((-.39,"stove glaze"),(.39,"ink_blue")):
        block(u,.892,0,.36,.048,.28,mat)
        bar((u,.936,-.03),(u,1.26,-.026),.047,mat)
        bar((u,1.34,-.161),(u,1.34,.034),.109,mat,24)
        for j in range(3):
            a = j*math.tau/3
            blade = [(u+r*math.cos(a+t),1.34+r*math.sin(a+t),.010)
                     for r,t in ((.036,0),(.20,-.43),(.236,-.20),(.225,.28),(.103,.53))]
            verts=[(x+xx,yy,z+zz) for xx,yy,zz in blade]
            mesh(verts,[tuple(range(5)),tuple(reversed(range(5)))],"bamboo")
        for radius,depth in ((.252,.053),(.192,.092),(.109,.118)):
            for j in range(24):
                a,b = j*math.tau/24,(j+1)*math.tau/24
                bar((u+radius*math.cos(a),1.34+radius*math.sin(a),depth),
                    (u+radius*math.cos(b),1.34+radius*math.sin(b),depth),.0055,"tinplate",6)
        for j in range(12):
            a=j*math.tau/12
            bar((u,1.34,.128),(u+.252*math.cos(a),1.34+.252*math.sin(a),.053),.005,"tinplate",6)
        bar((u,1.34,.094),(u,1.34,.139),.046,mat,20)
        solid(u,1.25,0,.50,.70,.32)
    carton(-.24,.242,0,.64,.36,.48)

    article("Wireless listening bench",(2.95,1.77,0),(1.15,1.78,0))
    rolling_frame(1.58,.68,.72,"rubbed_edge")
    for j,u in enumerate((-.39,.40)):
        block(u,.772,0,.70,.407,.299,("wood","radio trim")[j])
        block(u,.809,.156,.64,.329,.018,"radio bezel")
        for k in range(10):
            block(u-.280+k*.032,.842,.170,.013,.244,.012,"bamboo")
        block(u+.172,1.046,.170,.188,.057,.012,"tube glass")
        for k in range(7):
            block(u+.096+k*.023,1.061,.178,.006,.025,.005,"wares")
        for dx in (.105,.24): bar((u+dx,.921,.162),(u+dx,.921,.192),.033,"brass",16)
        for dx in (-.17,.17): block(u+dx,1.179,0,.024,.087,.025,"radio bezel")
        block(u,1.250,0,.363,.022,.026,"radio bezel")
        solid(u,1.018,0,.70,.493,.33)

    article("Appliance reserve", (4.74,.64,0),(2.93,1.83,180))
    block(0,0,0,1.17,.10,.66,"wood")
    for u in (-.279,.279):
        carton(u,.10,0,.54,.40,.58)
    carton(-.279,.505,0,.52,.345,.51)
    solid(0,.302,0,1.17,.604,.66)
    solid(-.279,.725,0,.52,.245,.51)

    article("Receiving inspection shelf",(19.08,-2.55,0),(27.78,-5.72,0))
    rolling_frame(1.39,.69,1.02,"rack enamel")
    for u in (-.35,.35): carton(u,.242,0,.57,.44,.55)
    carton(-.22,1.072,0,.73,.30,.43,True)
    block(.44,1.072,0,.32,.023,.33,"wood")
    block(.44,1.095,0,.276,.006,.284,"wares")
    block(.44,1.103,-.103,.154,.014,.034,"tinplate")
    solid(-.22,1.27,0,.73,.397,.62)

    article("Part-open consignment",(28.23,-4.43,0),(15.27,-2.54,180))
    for u in (-.46,0,.46): block(u,0,0,.111,.094,.74,"wood")
    for v in (-.281,0,.281): block(0,.094,v,1.20,.049,.217,"wood")
    carton(-.264,.143,0,.62,.54,.59,True)
    carton(.318,.143,0,.49,.63,.54)
    solid(0,.39,0,1.20,.78,.85)
