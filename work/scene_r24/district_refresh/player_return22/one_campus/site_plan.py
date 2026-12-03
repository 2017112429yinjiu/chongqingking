"""One fictional school parcel in the game's ENU frame. All measurements are metres."""
from math import hypot,cos,sin,radians
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
PLAYER = HERE.parent
SCENE = PLAYER.parents[1]
GROUND = 37.78
ANGLE=radians(20.)
AXIS=(cos(ANGLE),sin(ANGLE));LONG=(-AXIS[1],AXIS[0])
TIP=(68.10,185.45)
def court_axes(x,y):
    return ((x-TIP[0])*AXIS[0]+(y-TIP[1])*AXIS[1],(x-TIP[0])*LONG[0]+(y-TIP[1])*LONG[1])
def court_point(x,y):
    u=(x-66.645)*1.35
    v=(y-188.57)*1.03+1.65
    return (TIP[0]+u*AXIS[0]+v*LONG[0],TIP[1]+u*AXIS[1]+v*LONG[1])
GATE = (84.0409616, 187.605244, 43.456869)
# The first and last corners meet the existing jambs. Leave precisely one break in the fence.
BOUNDARY = [(84.998,186.413),(83.10,184.94),(81.10,184.90),(77.1,185.45),
            (74.88,185.55),court_point(66.8,185.62),court_point(61.35,185.62),
            court_point(61.35,209.05),(52.96,209.60),(52.96,221.65),(80.18,221.65),
            (80.18,209.36),court_point(72.10,207.30),(73.217,192.922),(73.704,190.435),(73.794,189.974),
            (74.635,190.138),(75.04,189.46),(78.95,189.56),(81.42,189.40),(83.084,188.798)]
LINK = [GATE,(82.80,186.61,43.45),(81.80,186.63,43.40),(79.46,186.86,42.56),
        (77.03,187.06,41.61),(74.88,187.05,40.79),(72.91,186.57,40.01),
        (71.27,186.03,39.32),(69.55,185.71,38.60),(67.84,185.60,37.94),(67.04,186.10,37.792)]
WIDTH = 1.72
# The numbered homes retain their original complete footprints, door landings and elevations.
FINISH = (*court_point(66.645,198.925),GROUND)
GALLERY = (66.50,212.92,GROUND)
CANONICAL = [(61.94,188.57),(71.35,188.57),(71.35,209.28),(61.94,209.28)]
COURT = [court_point(*p) for p in CANONICAL]
STREET = [(70,166.6),(74.1,167.05),(78.9,169.20),(83.15,171.37),
          (87.85,175.17),(90.85,179.64),(92.63,183.56),(92.48,187.068)]
RETIRED = ['COL_Dec03_SchoolLinkFlags','COL_Dec03_SchoolTerraceMasonry','Dec03_SchoolWalkRailsAndWeeps']

def smooth(x):
    t = max(0., min(1., x))
    return t*t*(3-2*t)

def band(x, lo, hi, fade_left, fade_right):
    return smooth((x-lo+fade_left)/fade_left)*smooth((hi+fade_right-x)/fade_right)

def road_cut(x,y):
    # Broad shallow saddle through the game carriageway. Keep its original alignment and width.
    return band(x,62.2,72.10,7.8,10.5)*band(y,174.2,187.0,5.2,3.8)

def slope_height(x,y):
    if x < LINK[-1][0]:return GROUND+.012
    for a,b in zip(LINK,LINK[1:]):
        if x >= b[0]:
            f=max(0.,min(1.,(x-a[0])/(b[0]-a[0])))
            return a[2]+(b[2]-a[2])*f
    return LINK[-1][2]

def home_frames():
    data=PLAYER.parents[2]/"project/chongqing_godot_v05/assets/district_500/layout.json"
    rows=[]
    for p in json.loads(data.read_bytes())["plots"]:
        if p["plot_id"] in (41,42):
            a=p["bearing"]
            rows.append((p["east_north"],cos(a),sin(a),p["width"]/2,p["depth"]/2,p["door_u"]))
    return rows

HOMES=home_frames()

def foundation_weight(x,y):
    weight=1.
    for (ex,ny),ca,sa,w,d,door in HOMES:
        dx=x-ex;dy=y-ny
        u=dx*ca+dy*sa
        v=-dx*sa+dy*ca
        clearance=hypot(max(0.,abs(u)-w),max(0.,abs(v)-d))
        # The surviving homes keep the entire existing bearing surface and both door landings.
        # The newly built stone footings enclose the short transition outside three public walls.
        near_court=(ex<60 and u>w-1.25) or (ex>70 and u<-w+1.15)
        front_strip=ex<60 and u>2.65 and v<-d+1.
        if (near_court or front_strip) and hypot(u-door,v+d)>2.80:
            weight=min(weight,smooth(clearance/.145))
        else:
            weight=min(weight,smooth((clearance-.08)/.64))
    return weight

def street_foundation_toe(x,y):
    (ex,ny),ca,sa,w,d,_=HOMES[0]
    u=(x-ex)*ca+(y-ny)*sa
    v=-(x-ex)*sa+(y-ny)*ca
    # The published street and the door stay outside this measured plinth apron.
    return band(u,3.65,w+.15,1.0,.88)*band(-v-d,.04,1.48,.24,.92)

EDGE_SEGMENTS=[(a[0],a[1],b[0]-a[0],b[1]-a[1],(b[0]-a[0])**2+(b[1]-a[1])**2)
               for a,b in zip(BOUNDARY,BOUNDARY[1:]+BOUNDARY[:1])]

def campus_weight(x,y):
    if not(51.0<x<86.8 and 180.0<y<223.4):return 0.
    inside=False
    nearest=1.e6
    for px,py,dx,dy,ds in EDGE_SEGMENTS:
        if (py>y)!=(py+dy>y) and x<px+dx*(y-py)/dy:inside=not inside
        t=min(1.,max(0.,((x-px)*dx+(y-py)*dy)/ds))
        nearest=min(nearest,(px+t*dx-x)**2+(py+t*dy-y)**2)
    if inside:return 1.
    fade=.38 if x>74.0 and y>188.40 else 1.48
    return 1.-smooth(nearest**.5/fade)

def grade(x,y,z):
    u,v=court_axes(x,y)
    yard=band(u,-7.10,7.32,1.28,1.18)*band(v,-1.15,24.0,1.10,2.20)
    rear = band(x,53.0,80.10,2.0,2.0)*band(y,207.75,221.65,2.15,2.0)
    nose = band(x,68.15,81.9,1.2,1.3)*band(y,186.08,189.60,.92,.58)
    road = road_cut(x,y)
    level = z-min(max(0,z-(37.99+.016*(y-180))),6.0)*road
    level = min(level,z-max(0,z-(slope_height(x,y)-.26))*nose)
    excavated=min(level,z-max(0,z-(GROUND-.26))*max(yard,rear))
    collar=slope_height(x,y)-.30 if (x>74.65 and y<190.1) or (x>68.05 and v<.80) else GROUND-.27
    excavated=min(excavated,z-max(0.,z-collar)*campus_weight(x,y))
    toe=street_foundation_toe(x,y)
    excavated=min(excavated,z-max(0.,z-(37.68+.032*(y-181.)))*toe)
    return z+(excavated-z)*foundation_weight(x,y)

def boundary_base(x,y):
    if x>69 and y<190.0 and court_axes(x,y)[1] < 2.0:
        return slope_height(x,y)
    return GROUND

def plan():
    return dict(description='One original game campus behind the left-hand gateway. Fictional site and building.',
                gate_enu=GATE,boundary_enu=BOUNDARY,link_enu=LINK,inside_clear_width_m=WIDTH,
                court_origin_enu=FINISH,goal_frame_enu=[66.64,186.0,GROUND],pitch_tip_en=TIP,transverse_axis_en=AXIS,court_en=COURT,teaching_gallery_enu=GALLERY,
                street_approach_en=STREET,retained_residences=[41,42],playing_floor_m=GROUND)
