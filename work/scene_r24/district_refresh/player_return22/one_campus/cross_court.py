"""Single marked playing field and the approach from the existing left-hand gateway."""
from math import atan2,cos,pi,sin,tau
from mathutils import Matrix
from mesh import Batch
from site_plan import BOUNDARY,GROUND,PLAYER,FIELD_WIDTH,FIELD_LENGTH,field_point
from earth import donor

def build(prism):
    base=Batch('COL_TeachingCourtFlags',None)
    # This solid covers the already graded yard, below the sloping gate approach.
    prism(base,list(reversed(BOUNDARY)),GROUND-.46,GROUND-.040,'Flags','Stone')
    base.build()
    court=Batch('CourtSurfaces',None)
    def rect(x0,x1,y0,y1,lo,hi,material):
        ring=[field_point(x0,y0),field_point(x1,y0),field_point(x1,y1),field_point(x0,y1)]
        prism(court,ring,GROUND+lo,GROUND+hi,material)
    def stripe(a,b,width=.085):
        dx=b[0]-a[0];dy=b[1]-a[1];angle=atan2(dy,dx)
        tx=-sin(angle)*width/2;ty=cos(angle)*width/2
        points=[(a[0]-tx,a[1]-ty),(b[0]-tx,b[1]-ty),(b[0]+tx,b[1]+ty),(a[0]+tx,a[1]+ty)]
        court.face([(*field_point(x,y),GROUND+.009) for x,y in points],'Paint')
    def arc(x,y,r,a,b,n):
        for j in range(n):
            u=a+(b-a)*j/n;v=a+(b-a)*(j+1)/n
            stripe((x+r*cos(u),y+r*sin(u)),(x+r*cos(v),y+r*sin(v)))
    width,length=FIELD_WIDTH/2,FIELD_LENGTH/2
    # The marked field has a southern runoff and one integrated sideline warm-up apron.
    runoff=[(-width-.14,-length-.50),(width+.14,-length-.50),(width+.65,-8.0),
            (width+.17,6.05),(6.82,6.55),(10.70,7.45),(10.72,10.70),
            (8.30,12.24),(width+.14,length+.38),(-width-.14,length+.38),
            (-width-.14,5.76),(-width-1.14,-4.0)]
    prism(court,[field_point(x,y) for x,y in runoff],GROUND-.18,GROUND-.009,'Runoff')
    rect(-width,width,-length,length,-.011,0.,'Court')
    for end in (-1,1):
        near=end*(length-.14);free=near-end*3.75
        rect(-1.44,1.44,min(near,free),max(near,free),.0001,.0028,'Runoff')
    for u in [-width+.13,width-.13]:stripe((u,-length+.13),(u,length-.13))
    for v in [-length+.13,0,length-.13]:stripe((-width+.13,v),(width-.13,v))
    arc(0,0,1.46,0,tau,60)
    for end in (-1,1):
        base_y=end*(length-.13);line_y=base_y-end*3.77
        for u in (-1.49,1.49):stripe((u,base_y),(u,line_y))
        stripe((-1.49,line_y),(1.49,line_y))
        upper=0 if end<0 else pi
        arc(0,line_y,1.49,upper,upper+pi,32)
        arc(0,base_y,3.44,upper,upper+pi,48)
    court.build()
    hoops=donor(PLAYER/'school_court/school-court.blend','BasketballHoopsAndNets')
    for vertex in hoops.data.vertices:
        x,y,h=vertex.co
        end=1 if x>0 else -1
        e,n=field_point(y-13.1,x-end*10.60+end*(length+.55))
        vertex.co=(e,n,GROUND+h)
    hoops.parent=None
    hoops.matrix_world=Matrix.Identity(4)
    from mesh import MATERIALS
    for slot in hoops.material_slots:
        slot.material=MATERIALS[slot.material.name.split('.')[0]]
