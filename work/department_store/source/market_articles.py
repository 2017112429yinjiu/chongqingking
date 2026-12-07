"""The three playable third-floor articles and the original printed panels they use."""
import math
from store_surfaces import rounded_case


def printed(mesh, tile, corners):
    # Corners run from bottom left around the printed face. Inset protects the gutters.
    left,right=(tile+.008)/4,(tile+.992)/4
    mesh(corners,[(0,1,2,3)],"market_print",[[(left,.006),(right,.006),(right,.994),(left,.994)]])


def third_floor_article(kind,x,y,z,mesh,box,rod,turned,hit):
    if kind=="suitcase":
        w,h,d=.77,.52,.34
        for dx in (-.28,.28):
            for dz in (-.115,.115):
                box(x+dx,y,z+dz,.071,.027,.053,"radio bezel")
        rounded_case(mesh,x,y,z,[(.027,.70,.27,.055),(.049,.752,.328,.075),
                     (.087,w,d,.082),(.48,w,d,.082),(.521,.755,.326,.075),(.547,.70,.27,.055)],"stove glaze")
        for dx in (-.246,.246):
            # Leather follows all four faces, including the sloped shoulders.
            profile=[(.026,.137),(.049,.166),(.087,.173),(.48,.173),(.521,.166),(.55,.137)]
            belt=[(zz,hh) for hh,zz in profile]+[(-zz,hh) for hh,zz in reversed(profile)]
            for n,(za,ha) in enumerate(belt):
                zb,hb=belt[(n+1)%len(belt)]
                mesh([(x+dx-.021,y+ha,z+za),(x+dx+.021,y+ha,z+za),
                      (x+dx+.021,y+hb,z+zb),(x+dx-.021,y+hb,z+zb)],[(0,1,2,3)],"wood")
            box(x+dx,y+.27,z+.183,.067,.086,.020,"brass")
            box(x+dx,y+.295,z+.196,.041,.031,.009,"radio bezel")
        for sx in (-1,1):
            for sz in (-1,1):
                for rim in [[(.032,.716,.287,.061),(.052,.76,.335,.076),(.088,.775,.346,.082)],
                            [(.48,.775,.346,.082),(.522,.76,.332,.075),(.548,.706,.277,.055)]]:
                    cap=[]
                    for ht,width,depth,r in rim:
                        for k in range(7):
                            angle=k*math.pi/12
                            cap.append((x+sx*(width/2-r+r*math.cos(angle)),y+ht,
                                        z+sz*(depth/2-r+r*math.sin(angle))))
                    mesh(cap,[(i,i+1,i+8,i+7) for i in range(14) if i%7!=6],"brass")
        rounded_case(mesh,x,y,z,[(.357,.772,.344,.081),(.369,.772,.344,.081)],"radio trim")
        for dx in (-.103,.103):
            rod((x+dx,y+.551,z),(x+dx,y+.634,z),.019,"brass",12)
        rod((x-.105,y+.636,z),(x+.105,y+.636,z),.024,"wood",16)
        box(x+.051,y+.179,z+.172,.158,.106,.008,"wares")
        box(x+.051,y+.251,z+.178,.112,.011,.005,"ink_blue")
        hit(x,y+.33,z,.772,.66,.40)
    elif kind=="periodical":
        # Four stitched issues laid flat, with alternating spines and exposed paper edges.
        for j,(dx,dz,w,d,colour) in enumerate([(-.009,.006,.43,.545,"ink_blue"),
                (.012,-.009,.419,.538,"flask_red"),(-.004,.008,.426,.545,"stove glaze"),(0,0,.424,.54,"flask_red")]):
            h=y+j*.031
            box(x+dx,h,z+dz,w,.004,d,colour)
            box(x+dx,h+.004,z+dz,w-.01,.021,d-.009,"wares")
            box(x+dx,h+.025,z+dz,w,.006,d,colour)
            box(x+dx-w*.5,h+.002,z+dz,.008,.027,d,colour)
        printed(mesh,0,[(x-.207,y+.125,z+.264),(x+.207,y+.125,z+.264),
                        (x+.207,y+.125,z-.264),(x-.207,y+.125,z-.264)])
        hit(x,y+.063,z,.452,.126,.57)
    elif kind=="umbrella":
        rod((x,y+.009,z),(x,y+.997,z),.016,"tinplate",12)
        # Alternate valleys and ridges instead of a smooth cone. Each fold stays visible at eye height.
        points=[]
        for h,r in [(.068,.033),(.28,.075),(.65,.111),(.77,.091),(.88,.07),(.90,.044)]:
            for j in range(20):
                a=j*math.pi/10
                rr=r*(1 if j%2==0 else .76)
                points.append((x+math.cos(a)*rr,y+h,z+math.sin(a)*rr))
        for j in range(20):
            faces=[(k*20+j,(k+1)*20+j,(k+1)*20+(j+1)%20,k*20+(j+1)%20) for k in range(5)]
            mesh(points,faces,"stove glaze" if j%2 else "ink_blue")
        turned(x,y+.626,z,[(0,.109),(.039,.109)],"radio trim",20)
        turned(x,y,z,[(0,.018),(.078,.027)],"brass",16)
        # Steam-bent crook with a brass ferrule at either end.
        for j in range(10):
            a,b=math.pi-j*math.pi/10,math.pi-(j+1)*math.pi/10
            rod((x+.069+.069*math.cos(a),y+1.004+.069*math.sin(a),z),
                (x+.069+.069*math.cos(b),y+1.004+.069*math.sin(b),z),.021,"wood",12)
        rod((x+.138,y+1.004,z),(x+.138,y+.962,z),.020,"brass",12)
        box(x,y+.579,z+.097,.097,.126,.013,"wares")
        box(x,y+.668,z+.106,.073,.014,.004,"flask_red")
        hit(x+.024,y+.548,z,.269,1.096,.228)
    else:
        raise ValueError(kind)
