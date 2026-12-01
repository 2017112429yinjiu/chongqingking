"""Keep the real game door and touchdown; turn its two flights behind the public gable."""
from math import ceil
import numpy as np
from site_frame import ASSETS, LEVEL, box, interval, local, point, post, read

GALLERY=[(3.40,.63),(3.10,-.62),(3.88,-.91),(6.25,-1.52),(9.81,-2.43),(10.54,-2.46),
         (11.04,-1.91),(12.04,1.38)]
UPPER_HEIGHT=41.265436295571874-LEVEL
TURN_HEIGHT=UPPER_HEIGHT-.80

def section(points,width):
    route=np.array(points)
    normals=[]
    for a,b in zip(route,route[1:]):
        d=b-a;d/=np.linalg.norm(d);normals.append(np.array([-d[1],d[0]]))
    result=[]
    for i,p in enumerate(route):
        if i==0: side=normals[0]
        elif i==len(route)-1: side=normals[-1]
        else:
            avg=normals[i-1]+normals[i];avg/=np.linalg.norm(avg)
            side=avg/max(.45,avg@normals[i])
        result.append((p-width/2*side,p+width/2*side))
    return result

def slab(mesh,ring,bottom,top,finish):
    mesh.solid([point(*p,bottom) for p in ring],[point(*p,top) for p in ring],finish)

def deck_rail(mesh,a,b,z1,z2,finish):
    a,b=np.asarray(a),np.asarray(b)
    post(mesh,(*a,z1+.92),(*b,z2+.92),.025,finish,sides=8)
    post(mesh,(*a,z1+.45),(*b,z2+.45),.014,finish,sides=8)
    count=max(1,ceil(np.linalg.norm(b-a)/.72))
    for t in np.linspace(0,1,count+1)[:-1]:
        p=a+(b-a)*t;z=z1+(z2-z1)*t
        post(mesh,(*p,z-.03),(*p,z+.935),.019,finish,sides=7)

def build(s,m):
    original=read(ASSETS/'district_500/matix_streets.json')['rear_stair']
    foot=np.array(original['path_east_north_up'][-1])
    unit=foot[:2]-np.array(original['path_east_north_up'][-2][:2]);unit/=np.linalg.norm(unit)
    low=np.array(local(*(foot[:2]-.80*unit)))
    bottom=UPPER_HEIGHT-original['rise_m']
    # The first and last archived character positions remain the same.
    door=original['path_east_north_up'][0]
    gallery=[local(*door[:2]),*GALLERY[1:]]
    a=np.array(gallery[-1]);b=np.array([12.67,3.67]);c=np.array([13.43,3.59])
    # Carry the five folded gallery segments and the two runs on continuous, closed slabs.
    stair=s.mesh('COL_Liangtingzi_RearStair_43')
    hand=s.mesh('COL_Shop43_GalleryRailAndStairHandrail')
    piers=s.mesh('COL_Shop43_GableAndGalleryBearings')
    turns=[*gallery,b,c,low]
    # Each shared cross-section is bisected, so consecutive faces meet at the bends.
    spans=section(turns,1.72)
    for idx in range(len(gallery)-1):
        l,r=spans[idx];nl,nr=spans[idx+1]
        slab(stair,[l,nl,nr,r],UPPER_HEIGHT-.205,UPPER_HEIGHT,m['stone'])
        if idx>=2: deck_rail(hand,l,nl,UPPER_HEIGHT,UPPER_HEIGHT,m['rail'])
        if idx>=len(gallery)-3: deck_rail(hand,r,nr,UPPER_HEIGHT,UPPER_HEIGHT,m['rail'])
    # The gallery turns around the retained gable. Finish its street face and tie
    # both edges to a soffit above standing head height. The stair entrance stays open.
    folded=s.mesh('Shop43_OccupiedGalleryReturn')
    for idx in range(4,len(gallery)-1):
        l,r=spans[idx];nl,nr=spans[idx+1]
        sides=np.asarray((r-l,nr-nl))
        sides/=np.linalg.norm(sides,axis=1)[:,None]
        fa=l-sides[0]*.102;fb=nl-sides[1]*.102
        ring=[fa,fb,nl+.027*sides[1],l+.027*sides[0]]
        slab(folded,ring,UPPER_HEIGHT-.115,UPPER_HEIGHT+.705,m['tile'])
        slab(folded,ring,UPPER_HEIGHT+.705,UPPER_HEIGHT+.774,m['stone'])
        slab(folded,[fa,fb,nr,r],UPPER_HEIGHT+2.31,UPPER_HEIGHT+2.46,m['concrete'])
        count=max(1,ceil(np.linalg.norm(fb-fa)/.84))
        for i in range(count):
            f=i/count;t=(i+1)/count
            a0=fa+(fb-fa)*f;a1=fa+(fb-fa)*t
            post(folded,(*a0,UPPER_HEIGHT+.74),(*a0,UPPER_HEIGHT+2.34),.031,m['rail'])
            if idx==6 and i%2==0:
                p0=a0+sides[0]*.08;p1=a1+sides[1]*.08
                ring=[p0,p1,p1+.032*sides[1],p0+.032*sides[0]]
                slab(folded,ring,UPPER_HEIGHT+1.43,UPPER_HEIGHT+2.29,m['glass'])
            post(folded,(*a0,UPPER_HEIGHT+1.45),(*a1,UPPER_HEIGHT+1.45),.017,m['rail'])
    route=[(*p,UPPER_HEIGHT) for p in gallery]
    top_faces=0
    for i,count,z0,z1 in [(len(gallery)-1,6,UPPER_HEIGHT,TURN_HEIGHT),
                           (len(gallery)+1,14,TURN_HEIGHT,bottom)]:
        l,r=spans[i];nl,nr=spans[i+1]
        for k in range(count):
            t=k/count;t1=(k+1)/count
            left=l+t*(nl-l);right=r+t*(nr-r);next_l=l+t1*(nl-l);next_r=r+t1*(nr-r)
            h=z0+(z1-z0)*t
            slab(stair,[left,next_l,next_r,right],h-.265,h,m['stone'])
            top_faces+=1
        for edge,edge2 in [(l,nl),(r,nr)]:deck_rail(hand,edge,edge2,z0,z1,m['rail'])
        if i==len(gallery)-1:
            l,r=spans[i+1];nl,nr=spans[i+2]
            slab(stair,[l,nl,nr,r],TURN_HEIGHT-.235,TURN_HEIGHT,m['stone'])
            deck_rail(hand,r,nr,TURN_HEIGHT,TURN_HEIGHT,m['rail'])
            route.extend([(*b,TURN_HEIGHT),(*c,TURN_HEIGHT)])
        else:
            for t in (.40,.75,.94):
                p=c+(low-c)*t;route.append((*p,TURN_HEIGHT+(bottom-TURN_HEIGHT)*t))
    for u,v,z in [(5.15,.69,UPPER_HEIGHT),(8.35,.85,UPPER_HEIGHT),(11.39,.62,UPPER_HEIGHT),(12.49,3.4,TURN_HEIGHT)]:
        base=s.grade(u,v)-.12
        box(piers,point,u-.15,u+.15,v-.16,v+.16,base,z-.18,m['concrete'])
        if u<10:
            # A transverse corbel bears against the load-bearing street return and its head.
            edge=u*(-.27)+.98-1.70
            interval(piers,u-.11,u+.11,edge,v+.15,z-.44,z-.209,m['concrete'])
            # The backspan seats into the masonry; the street face stays free of a diagonal post.
            interval(piers,u-.12,u+.12,v-.68,v+.17,z-.61,z-.435,m['concrete'])
    result=dict(original)
    result['path_east_north_up']=[list(door),*[list(point(*p)) for p in route[1:]],foot.tolist()]
    result['source']='Public shop gallery, east gable and two game flights'
    result['original_lower_threshold_enu']=foot.tolist()
    result['original_rear_door_enu']=list(door)
    result['tread_tops']=top_faces
    result['old_toe_base_enu']=list(point(*low,bottom))
    return result
