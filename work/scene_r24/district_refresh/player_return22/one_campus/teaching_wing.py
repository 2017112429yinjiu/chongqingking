"""The original game's teaching wing. Local x runs along the gallery, y measures into the building."""
from math import cos, radians, sin
from mathutils import Vector
from mesh import Batch

NEAR = (59.16,205.77)
BEARING = -2.4
LENGTH, DEPTH, HEIGHT = 15.10, 5.35, 12.36
DIRECTION = (sin(radians(BEARING)),cos(radians(BEARING)))
FRONT = (DIRECTION[1],-DIRECTION[0])

def world(along, inside):
    return (NEAR[0]+along*DIRECTION[0]-inside*FRONT[0],NEAR[1]+along*DIRECTION[1]-inside*FRONT[1])

def build(ground):
    wing=Batch('ClassroomWing',None)
    box, tube = wing.box, wing.tube
    # The three slabs turn the corner within one envelope. The street end closes the gallery.
    box(.02,LENGTH-.02,.04,DEPTH,-.25,.055,'Stone')
    for z in (0.,4.04,8.08):
        box(.02,LENGTH-.02,.01,DEPTH-.01,z-.035,z+.068,'Flags')
        box(.27,LENGTH-.26,1.69,DEPTH-.22,z+.07,z+.75,'Brick')
        box(.27,LENGTH-.26,1.69,DEPTH-.22,z+3.03,z+3.89,'Render')
        box(.25,LENGTH-.25,DEPTH-.23,DEPTH,z+.07,z+3.91,'Render')
        for pier in (.32,3.95,7.55,11.15,LENGTH-.37):
            box(pier-.105,pier+.105,1.67,1.91,z+.70,z+3.09,'Render')
            box(pier-.105,pier+.105,.09,.31,z+.03,z+3.91,'Render')
            box(pier-.125,pier+.125,.075,.325,z+.04,z+.27,'Stone')
        for centre in (2.12,5.75,9.35,12.98):
            # The sash is set behind the gallery colonnade and brick sill.
            box(centre-1.66,centre+1.66,1.75,1.83,z+.79,z+3.0,'Recess')
            for j in range(4):
                u=centre-1.58+.79*j
                box(u,u+.72,1.725,1.752,z+.88,z+2.92,'Glass')
                box(u,u+.72,1.715,1.725,z+2.15,z+2.19,'Rail')
            box(centre-1.7,centre+1.7,1.54,1.92,z+.72,z+.81,'Cap')
        box(-.045,LENGTH+.045,-.115,1.91,z+3.68,z+3.90,'Sage')
        if z:
            box(.20,LENGTH-.2,.095,.224,z+.09,z+.44,'Sage')
            for j in range(36):
                x=.30+j*(LENGTH-.60)/35.
                tube((x,.158,z+.44),(x,.158,z+1.12),.017,'Iron',8)
            tube((.17,.158,z+1.13),(LENGTH-.17,.158,z+1.13),.033,'Rail')
        # Make genuine recesses in the short end. Lintels and sills span their reveals.
        for a,b in ((0.,1.55),(2.54,3.13),(4.12,DEPTH)):
            box(0,.28,a,b,z+.025,z+3.95,'Brick' if a==0 else 'Render')
        for a,b in ((1.55,2.54),(3.13,4.12)):
            box(0,.285,a,b,z+.04,z+1.12,'Render')
            box(0,.285,a,b,z+3.14,z+3.95,'Render')
            box(.16,.215,a+.055,b-.055,z+1.20,z+3.06,'Recess')
            box(.145,.16,a+.115,b-.115,z+1.30,z+2.99,'Glass')
            box(.135,.15,a+.10,b-.10,z+2.26,z+2.31,'Rail')
            box(-.095,.29,a-.06,b+.06,z+1.10,z+1.20,'Cap')
        box(-.028,.05,.14,.67,z+.08,z+3.96,'Brick')
        box(-.028,.05,DEPTH-.50,DEPTH-.12,z+.08,z+3.96,'Brick')
        box(-.060,.30,.01,DEPTH-.01,z+3.94,z+4.04,'Cap')
        box(LENGTH-.23,LENGTH,.0,DEPTH,z+.04,z+3.95,'Brick')
    box(-.105,LENGTH+.105,-.15,DEPTH+.15,12.01,12.22,'Cap')
    for a,b in ((-.10,.11),(LENGTH-.11,LENGTH+.10)):
        box(a,b,-.12,DEPTH+.12,12.22,HEIGHT,'Sage')
    for a,b in ((-.12,.11),(DEPTH-.10,DEPTH+.12)):
        box(.10,LENGTH-.10,a,b,12.22,HEIGHT,'Sage')
    tube((-.108,DEPTH-.33,.32),(-.108,DEPTH-.33,12.1),.063,'Rail',10)
    for z in (1.05,3.53,5.70,8.38,11.26):
        box(-.168,.025,DEPTH-.412,DEPTH-.247,z,z+.035,'Iron')
    wing.sign(7.55,-.125,7.80,2.85,.61,'Building')
    wing.sign(.92,-.028,1.70,1.10,.35,'Yard')
    for i,v in enumerate(wing.verts):
        x,n=world(v.x,v.y)
        wing.verts[i]=Vector((x,n,ground+v.z))
    return wing.build()
