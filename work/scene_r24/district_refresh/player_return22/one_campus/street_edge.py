"""Close the cut masonry, road-side apron and yard approach with full-depth solids."""
from math import ceil,hypot
from mathutils import Vector
from mesh import Batch
from site_plan import BOUNDARY, GROUND, LINK, slope_height, court_point

def fill_entrance(prism):
    slab=Batch('COL_SchoolForecourtFill',None)
    # Exact intersections with the closed outline prevent a slab protruding into the street.
    ring=[(70.70,185.88)]+list(reversed(BOUNDARY[:5]))+[BOUNDARY[-1]]+[(81.42,189.40),(78.95,189.56),(75.04,189.46),(73.794,189.974)]+[(70.70,189.72)]
    # Partition along the true (+E) jamb diagonal and every bend in the landing.
    def sides(x):
        hits=[]
        for u,v in zip(ring,ring[1:]+ring[:1]):
            if abs(u[0]-v[0])<1.e-6 or not (min(u[0],v[0])<=x<max(u[0],v[0])):continue
            a=(x-u[0])/(v[0]-u[0]);hits.append(u[1]+(v[1]-u[1])*a)
        if not hits:return None
        hi=max(hits)
        if x<74.40:
            left=court_point(61.94,188.57);right=court_point(71.35,188.57)
            hi=min(hi,left[1]+(x-left[0])*(right[1]-left[1])/(right[0]-left[0])-.66)
        return (min(hits),max(min(hits)+.01,hi))
    stops=sorted(set([p[0] for p in ring]+[p[0] for p in LINK if 70.70<p[0]<84.99]))
    for a,b in zip(stops,stops[1:]):
        lo=sides(a+.00001);hi=sides(b-.00001)
        if not lo or not hi:continue
        quad=[(a,lo[0]),(b,hi[0]),(b,hi[1]),(a,lo[1])]
        prism(slab,quad,GROUND-1.0,[slope_height(*p)-.026 for p in quad],'Flags','Brick')
    slab.build()

def backfill_and_verge(surface,prism,strip):
    b=Batch('COL_CampusStreetStoneReturn',None)
    contact_y=172.70
    # Turn the original high terrace back into its own lot at the end of the full-height stones.
    ys=[contact_y,173.65,174.82,176.08,177.23]
    heights=[42.88,42.65,42.26,41.57,40.64]
    for y0,y1,h0,h1 in zip(ys,ys[1:],heights,heights[1:]):
        x=60.86
        r=[(x-.10,y0),(x+.21,y0),(x+.21,y1),(x-.10,y1)]
        prism(b,r,[surface(*p)-.20 for p in r],[h0,h0,h1,h1],'Ashlar')
        strip(b,(x+.045,y0,h0),(x+.045,y1,h1),.39,-.010,.073,'Kerb')
    for i in range(16):
        a=60.92+i*.65;c=a+.65
        v=contact_y-.068*(a-60.7);w=contact_y-.068*(c-60.7)
        u=(a,v,surface(a,v));t=(c,w,surface(c,w))
        strip(b,u,t,.31,-.23,.12,'Ashlar')
        strip(b,u,t,.36,.113,.171,'Kerb')
    b.build()

def court_side_walls(surface,parent_surface,prism,strip):
    # Two backed walls follow the actual side boundaries; the street-facing fence remains open.
    b=Batch('COL_CampusSideRetainingMasonry',None)
    for i in [6,7,8,9,10,11,12,13,14]:
        a=Vector(BOUNDARY[i]);c=Vector(BOUNDARY[i+1]);delta=c-a
        normal=Vector((delta.y,-delta.x)).normalized()
        # The parcel is clockwise in EN; the wedge to the left is outside.
        outward=-normal
        n=ceil(delta.length/.82)
        for j in range(n):
            p=a+delta*(j/n);q=a+delta*((j+1)/n)
            points=[p,q];top=[]
            for v in points:
                toe=surface(*(v+outward*.94))
                outer=min(parent_surface(*(v+outward*.94)),toe+.22)
                top.append(max(GROUND+.20,outer))
            r=[p+outward*.33,q+outward*.33,q+outward*.02,p+outward*.02]
            prism(b,r,GROUND-.42,[top[0],top[1],top[1],top[0]],'Ashlar')
            P=p+outward*.18;Q=q+outward*.18
            strip(b,(*P,top[0]),(*Q,top[1]),.37,-.012,.065,'Kerb')
    b.build()

def street_walk(surface,prism):
    walk=Batch('COL_CampusRoadsideFlagstones',None)
    # Grade and crossfall follow the active public carriageway. The stone edge stays south of the school fence.
    points=[(55.32,177.80),(59.15,179.66),(61.65,180.53),(64.0,181.55),(67.5,182.79),
            (71.0,183.72),(74.8,184.04),(78.3,184.09),(80.7,183.68),(83.0,183.67),(86.35,185.43),(89.30,186.65)]
    tan=[Vector((d[0]-a[0],d[1]-a[1])).normalized() for a,d in zip(points,points[1:])]
    norm=[Vector((-v.y,v.x)) for v in tan]
    mid=[norm[0]]+[(a+b).normalized()/max(.7,(a+b).normalized().dot(b)) for a,b in zip(norm,norm[1:])]+[norm[-1]]
    for i,(a,b) in enumerate(zip(points,points[1:])):
        dist=hypot(b[0]-a[0],b[1]-a[1]);n=ceil(dist/.94)
        def p(t,k):
            q=Vector(a).lerp(Vector(b),t)+mid[i].lerp(mid[i+1],t)*k
            return tuple(q)
        for j in range(n):
            for k,l,mat in [(-.64,-.48,'Kerb'),(-.48,.59,'StreetFlags'),(.59,.67,'Ashlar')]:
                r=[p(j/n,k),p((j+1)/n,k),p((j+1)/n,l),p(j/n,l)]
                top=[surface(*q)+.047 for q in r]
                # Curbs are walkable at both ends, with an almost flush interface to the existing road.
                prism(walk,r,[z-.17 for z in top],top,mat)
    walk.build()


def exposed_footings(parent_surface, surface, prism, strip):
    from site_plan import HOMES
    b=Batch('COL_ResidentialCourtFacingFoundations',None)
    for (ex,ny),ca,sa,w,d,door in HOMES:
        def point(u,v):
            return Vector((ex+u*ca-v*sa,ny+u*sa+v*ca))
        frame=[point(-w,-d),point(w,-d),point(w,d),point(-w,d)]
        doorpoint=point(door,-d)
        for face,(a,c) in enumerate(zip(frame,frame[1:]+frame[:1])):
            delta=c-a;side=Vector((delta.y,-delta.x)).normalized()
            count=ceil(delta.length/.82)
            for i in range(count):
                p=a+delta*(i/count);q=a+delta*((i+1)/count)
                centre=(p+q)/2
                if min(p.x,q.x)<51.5 or (centre-doorpoint).length<2.5:continue
                top=[parent_surface(*v)+.044 for v in (p,q)]
                bottoms=[surface(*(v+side*.89))-.26 for v in (p,q)]
                if max(t-z for t,z in zip(top,bottoms))<.61:continue
                # Register the masonry outside the surveyed earth face. Old grade returned in front of
                # the first 24 cm at the foot of both street-facing houses, leaving a serrated soil line.
                def width(vertex):
                    u=(vertex.x-ex)*ca+(vertex.y-ny)*sa
                    if face==0 and ex<60:
                        return .24+.61*max(0.,min(1.,(u-.67)/1.22,(w+.24-u)/.70))
                    if face==0 and ex>70:
                        return .24+.44*max(0.,min(1.,(-u-3.7)/1.5))
                    return .24
                dp,dq=width(p),width(q)
                corners=[p-side*.045,p+side*dp,q+side*dq,q-side*.045]
                prism(b,corners,[bottoms[0],bottoms[0],bottoms[1],bottoms[1]],
                      [top[0],top[0],top[1],top[1]],'Ashlar')
                caps=[p-side*.058,p+side*(dp+.029),q+side*(dq+.029),q-side*.058]
                prism(b,caps,[top[0]-.015,top[0]-.015,top[1]-.015,top[1]-.015],
                      [top[0]+.063,top[0]+.063,top[1]+.063,top[1]+.063],'Kerb')
    if b.faces:b.build()
