"""Street-visible shop, paired yard gate and the upper folded arcade."""
from math import ceil
import numpy as np
from site_frame import UVSurface,box,interval,panel,point,post,shell

def front_plane(u):
    # The two panorama shots independently put the plaza-side return at v=.50–.55.
    if u<-.2:return .33+max(0.,-u-6.)*.09
    if u<10.8:return .52
    return .52-(u-10.8)*.55

def ground_floor(s,m):
    wall=s.mesh('COL_Shop43_GreyBrickStreetReturns')
    trim=s.mesh('Shop43_RecessedGateAndStoneCaps')
    door=s.mesh('Shop43_ShadowedShopJoinery')
    sign=s.mesh('Review43_RegisteredGreenFascia',UVSurface)
    def pier(a,b,v,z):
        low=min(s.grade(a,v),s.grade(b,v))-.15
        box(wall,point,a,b,v,v+.42,low,z,m['brick'])
        box(trim,point,a-.045,b+.045,v-.065,v+.48,z-.01,z+.087,m['stone'])
        box(trim,point,a-.022,b+.022,v-.032,v+.45,z+.084,z+.134,m['concrete'])
    # The two photographed sides share a grey brick street boundary. Joints close into actual terrain.
    for a,b in [(-14.6,-10.65),(-10.65,-7.52),(-7.52,-4.23),(-4.23,-1.78),(5.35,7.72),(7.72,10.8),(10.8,13.02),(13.02,15.55)]:
        def ztop(u):return s.grade(u,front_plane(u))+(2.53 if u<5 else 2.17)
        interval(wall,a,b,front_plane,lambda u:front_plane(u)+.37,lambda u:s.grade(u,front_plane(u))-.20,ztop,m['brick'])
        interval(trim,a,b,lambda u:front_plane(u)-.038,lambda u:front_plane(u)+.40,ztop,lambda u:ztop(u)+.077,m['stone'])
        if a<-8.0 or a>=7.72:
            # The upper rendered side panels are distinct from the patterned brick base.
            off=.012 if a>=10.8 else .29
            height=2.90 if a>=10.8 else (1.18 if a<0 else 1.08)
            interval(trim,a,b,lambda u:front_plane(u)+off,lambda u:front_plane(u)+off+.12,
                     lambda u:ztop(u)+.042,lambda u:ztop(u)+height,m['plaster'])
    for a,b,v,z in [(-1.8,-1.49,.22,2.63),(-.33,.08,.095,2.58),(3.44,3.74,.24,2.65),(5.06,5.42,.48,2.81)]:
        pier(a,b,v,z)
    for a in [-10.67,-7.53,-4.24,7.69,10.77,13.0,15.46]:
        v=front_plane(a);pier(a-.11,a+.12,v-.07,s.grade(a,v)+2.33)
    # Public threshold is kept; the quiet, dark interior stops a full bay behind its original treads.
    for a,b in [(.055,.14),(3.39,3.49)]:
        box(wall,point,a,b,.23,2.40,-.15,2.46,m['brick'])
    box(trim,point,.05,3.50,-.005,2.50,2.395,2.565,m['concrete'])
    box(door,point,.1,3.40,2.28,2.38,.34,2.39,m['recess'])
    for a,b in [(.15,.61),(.68,1.40),(1.49,2.22),(2.29,3.35)]:
        box(door,point,a,b,2.16,2.21,.49,2.16,m['glass'])
        box(door,point,a+.024,b-.024,2.125,2.165,.46,.71,m['wood'])
        for height in (.75,1.89):
            box(door,point,a,b,2.12,2.17,height,height+.033,m['rail'])
        box(door,point,a,a+.034,2.125,2.18,.43,2.20,m['rail'])
    for u in (1.35,1.52):
        post(door,(u,2.065,1.02),(u,2.065,1.35),.014,m['rail'])
    # Dark two-leaf courtyard gate in the adjoining bay to the right, with jambs and a deep head.
    for a,b in [(3.77,4.375),(4.398,5.03),(-1.44,-.91),(-.88,-.35)]:
        v=.59 if a>0 else .48
        base=s.grade((a+b)/2,v)
        box(trim,point,a,b,v,v+.105,base+.028,2.40,m['iron'])
        box(trim,point,a+.065,b-.065,v-.035,v+.003,base+.23,1.27,m['recess'])
        for u in np.arange(a+.07,b-.035,.103):
            box(trim,point,u,u+.018,v-.052,v+.001,1.30,2.25,m['rail'])
        box(trim,point,a+.018,b-.018,v-.062,v+.01,1.30,1.344,m['iron'])
        box(trim,point,a+.018,b-.018,v-.052,v+.006,2.23,2.28,m['iron'])
    box(trim,point,3.72,5.07,.33,.89,2.40,2.58,m['concrete'])
    # A folded, original enamel board retains the field-registered 3.667 m span and face plane.
    box(trim,point,-.04,3.707,.004,.105,2.025,2.668,m['iron'])
    panel(sign,[(0,-.022,2.047),(3.667,-.022,2.047),(3.667,-.022,2.640),(0,-.022,2.640)],m['sign'])
    for u in (.10,3.54):
        box(trim,point,u,u+.05,.10,.39,2.52,2.59,m['iron'])
    # Mortared jambs, offset coping and the foot of the brick boundary remain legible at grazing angles.
    for u in (-12.2,-6.5,6.55,8.3):
        v=front_plane(u)
        for z in (.28,.58):
            box(trim,point,u-.14,u+.14,v-.018,v+.045,s.grade(u,v)+z,s.grade(u,v)+z+.065,m['stone'])

def upper_floors(s,m):
    balcony=s.mesh('Shop43_FoldedCeladonLoggias')
    win=s.mesh('Shop43_RecessedSashesAndWindowGrilles')
    eave=s.mesh('Shop43_WeatheredEavesAndPlanters',UVSurface)
    # The centre of the courtyard is recessed. The two wings face it on different bearings.
    ends=[-9.1,-6.90,-4.16,-1.76,.58,2.96,5.35,7.71,10.08]
    lip=[-.12,-1.26,-1.67,-.93,-.37,-.42,-.91,-1.40,-1.68]
    levels=[(2.98,4.88),(4.91,7.77),(7.79,10.63),(10.65,13.32)]
    for i,(a,b) in enumerate(zip(ends,ends[1:])):
        for k,(h,ceil_h) in enumerate(levels):
            def front(u):
                fold=lip[i]+(lip[i+1]-lip[i])*(u-a)/(b-a)
                if k==0 and u>2.96:return .14-.055*(u-2.96)
                if u>=2.96 and k==1:return min(fold,shell(u)-1.71)
                if u>=2.96:return min(fold,shell(u)-1.19)
                return min(fold,shell(u)-.80)
            def back(u):
                if k==1 and u>=2.96:return max(front(u)+.73,shell(u)-.057)
                if k==0 and u>=2.96:return front(u)+.83
                return max(front(u)+.57,min(front(u)+.87,shell(u)-.055))
            def inside(u):return max(back(u)+.20,shell(u)+.18)
            def band(part,l,r,f,g,lo,hi,mat):interval(part,l,r,f,g,lo,hi,mat)
            # The functional upper gallery has its own continuous deck at this level.
            end=1.86 if k==1 and i==4 else b
            shared=(k==1 and a>=2.96)
            if not shared:
                band(balcony,a,end,front,inside,h-.128,h+.044,m['concrete'])
            band(balcony,a,end,front,lambda u:front(u)+.136,h+.038,h+.63,m['tile'])
            band(eave,a,end,lambda u:front(u)-.019,lambda u:front(u)+.157,h+.627,h+.677,m['stone'])
            if i==0 or (i==len(ends)-2 and k!=1):
                l,r=(a,a+.13) if i==0 else (b-.13,b)
                band(balcony,l,r,front,inside,h+.04,ceil_h,m['tile'])
            # An old door opens onto the centre at the height of the gallery. Keep the true opening.
            if k==1 and i in (4,5):
                continue
            cols=(.21,.27) if (i+k)%3 else (.32,.18)
            band(balcony,a,b,back,inside,h+.067,h+.82,m['tile'])
            for l,r in [(a,a+cols[0]),(b-cols[1],b)]:
                band(balcony,l,r,back,inside,h+.80,ceil_h-.09,m['plaster'])
            band(balcony,a,b,back,inside,ceil_h-.27,ceil_h,m['tile'])
            left,right=a+cols[0],b-cols[1]
            band(win,left,right,lambda u:back(u)+.009,lambda u:back(u)+.034,h+.83,ceil_h-.275,m['glass'])
            divisions=2+(i+k)%2
            for j in range(divisions+1):
                t=left+(right-left-.039)*j/divisions
                band(win,t,t+.039,lambda u:back(u)-.043,lambda u:back(u)+.022,h+.81,ceil_h-.28,m['wood'] if (i+k)%3==0 else m['rail'])
            band(win,left,right,lambda u:back(u)-.062,lambda u:back(u)+.028,ceil_h-.71,ceil_h-.674,m['rail'])
            # Recess the casements only as far as exposed bays in the linked views.
            # Folded curtains and occasional ajar leaves sit behind the guard, on the public-facing side.
            if (i+k)%3!=2 and not (k==1 and i>=4):
                start=left+.06
                width=(right-left)*(.31 if (i+k)%2 else .44)
                for p in range(12):
                    u0=start+width*p/12;u1=start+width*(p+1)/12
                    def cloth_v(u):return back(u)-.075+.021*np.cos((u-start)/width*np.pi*6)
                    low=h+1.05+.12*(i%3);top=ceil_h-.33
                    win.face([point(u0,cloth_v(u0),low),point(u1,cloth_v(u1),low+.015),
                              point(u1,cloth_v(u1),top),point(u0,cloth_v(u0),top)],m['curtain'])
            if (i,k) in [(1,1),(2,0),(6,2),(4,3)]:
                a0,b0=left+.11,left+.60
                window=lambda u:back(u)-.11-.31*(u-a0)/(b0-a0)
                band(win,a0,b0,window,lambda u:window(u)+.032,h+1.07,ceil_h-.43,m['glass'])
                for t in (a0,b0-.031):
                    band(win,t,t+.032,lambda u:window(u)-.018,lambda u:window(u)+.036,h+1.03,ceil_h-.39,m['rail'])
            if k==1 and i>=6:
                continue
            if (i+k)%3!=1:
                for t in np.arange(left+.10,right-.015,.125):
                    post(win,(t,front(t)+.111,h+.647),(t,front(t)+.111,h+1.35),.011,m['iron'],sides=6)
                for z in (h+.89,h+1.35):
                    post(win,(left,front(left)+.11,z),(right,front(right)+.11,z),.015,m['rail'],sides=7)
            if (i,k) in [(0,1),(2,2),(6,2),(7,0),(3,3)]:
                # Projected metal rain hoods carry a rolled edge, with two visible cantilever brackets.
                f=lambda u:back(u)-.51
                band(eave,left-.04,right+.04,f,lambda u:back(u)+.05,ceil_h-.285,ceil_h-.22,m['iron'])
                for t in (left+.065,right-.065):
                    post(eave,(t,back(t),ceil_h-.55),(t,f(t)+.035,ceil_h-.28),.016,m['rail'],sides=7)
            if (i,k) in [(1,0),(2,1),(3,2),(6,0),(7,2)]:
                u=(a+b)/2
                box(eave,point,u-.38,u+.38,front(u)+.03,front(u)+.30,h+.66,h+.90,m['brick'])
                for j in range(15):
                    t=u+.31*np.sin(j*1.57);v=front(u)+.16+.09*np.cos(j*1.23);z=h+.88
                    tip=(t+.17*np.sin(j*1.44),v-.15*np.cos(j*2.18),z+.11+.17*(j%4)/3)
                    crown=[(t-.026,v,z),(t+.035,v-.025,z+.065),tip,(t-.04,v+.035,z+.078)]
                    coords=[point(*p) for p in crown]
                    uv=[(.085,.827),(.107,.875),(.087,.935),(.063,.874)]
                    eave.face(coords,m['leaf'],uv);eave.face(coords[::-1],m['leaf'],uv[::-1])
