"""Complete the backs of the authored R066 buildings and reconnect its adjacent street sections."""
import json, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"matijie_r066"))
from roadbed import coords,Ground

def finished_houses(s):
    parent_ground=Ground(HERE.parent/"matijie_r066/parent-ground.json")
    # (north limits, side of street, setback behind kerb, floors, updated total depth).
    blocks=[(174.3,188.2,1,2.18,5,6.9),(158.,173.15,1,3.1,5,7.4),(142.3,156.65,1,3.32,5,6.7),
            (142.,157.5,-1,4.67,5,6.8),(173.,184.9,-1,4.3,4,6.35)]
    trim=s.part("Dec03_MatiRearWindowsAndServices")
    records=[]
    for number,(a,b,side,setback,stories,depth) in enumerate(blocks,1):
        shell=s.part("COL_Dec03_MatiHousing%02d"%number)
        def front(n):
            track,west,east=coords(n)
            return track+side*((east if side==1 else west)+setback)
        def en(n,d):
            u=(n-a)/(b-a);return np.array([(1-u)*front(a)+u*front(b)+side*d,n])
        def prism(n0,n1,d0,d1,z0,z1,mat,mesh=shell):
            ring=[en(n0,d0),en(n1,d0),en(n1,d1),en(n0,d1)]
            s.prism(mesh,ring,[z0]*4,[z1]*4,mat)
        mid=(a+b)/2
        z=parent_ground.h(front(mid),mid)-.43;roof=z+stories*2.68
        # The existing outside returns and roof lip finish at d=3.05 / 3.12.
        # Mate on the inside of the return and continue its exact roof elevation.
        prism(a,b,3.08,depth+.14,roof+.002,roof+.18,"cap")
        for n0,n1 in ((a,a+.24),(b-.24,b)):
            prism(n0,n1,3.01,depth,z+.30,roof,"plaster")
        ring=[en(a,2.96),en(b,2.96),en(b,depth),en(a,depth)]
        low=min(s.h(p) for p in ring)-.27
        prism(a,b,2.96,depth,low,z+.44,"stone")
        # Connect the entire rear face to its actual terrain, including each individual bay.
        bays=max(3,round((b-a)/3.2))
        for floor in range(stories):
            bz=z+floor*2.68; top=bz+2.68
            for j in range(bays):
                l=a+(b-a)*j/bays;r=a+(b-a)*(j+1)/bays
                lo=l+.54;hi=r-.53
                sill=bz+(.98 if (number+j)%3 else 1.14);lintel=bz+2.20
                prism(l,lo,depth-.25,depth,bz,top,"plaster")
                prism(hi,r,depth-.25,depth,bz,top,"plaster")
                prism(lo,hi,depth-.25,depth,bz,sill,"plaster")
                prism(lo,hi,depth-.25,depth,lintel,top,"plaster")
                prism(lo,hi,depth-.18,depth-.13,sill,lintel,"glass",trim)
                prism((lo+hi)/2-.025,(lo+hi)/2+.025,depth-.13,depth-.08,sill,lintel,"steel",trim)
                prism(lo,hi,depth-.13,depth-.08,lintel-.30,lintel-.265,"steel",trim)
                prism(lo-.07,hi+.07,depth-.18,depth+.10,sill-.075,sill+.008,"cap",trim)
            if floor in (0,stories-1):prism(a,b,depth-.03,depth+.052,top-.09,top-.018,"cap",trim)
        for n in (a+.30,b-.30):
            foot=en(n,depth+.082);trim.tube((*foot,s.h(foot)-.04),(*foot,roof+.10),.052,"steel",10)
        # Apron and drip at the old gable avoid a flush, single-colour seam.
        for n in (a-.031,b-.015):
            prism(n,n+.046,3.01,depth+.03,roof-.09,roof+.06,"cap",trim)
        records.append({"id":number,"north_span":[a,b],"side":side,"original_return":3.05,"finished_depth":depth,"base":z,"roof":roof,
                        "rear_mid_enu":[*en(mid,depth),z+3.5],"foot_embed":.27})
    # Sixth, lower end wall has a distinct bearing and an original return of just 1.10 m.
    corner=np.array([-59.22,134.92]);u=np.array([.949,-.316]);u/=np.linalg.norm(u);v=np.array([u[1],-u[0]])
    def en(x,t):return corner+u*x+v*t
    length=9.45;depth=5.55
    level=min(parent_ground.h(*en(x,0)) for x in np.linspace(0,length,16))+.01
    roof=level+5*2.69
    shell=s.part("COL_Dec03_MatiHousing06")
    def block(l,r,a,b,z0,z1,mat,mesh=shell):
        ring=[en(l,a),en(r,a),en(r,b),en(l,b)]
        s.prism(mesh,ring,[z0]*4,[z1]*4,mat)
    foot=min(s.h(en(x,y)) for x in (0,length) for y in (1,depth))-.28
    block(0,length,1.07,depth,foot,level+.4,"stone")
    block(0,.22,1.08,depth,level+.36,roof,"plaster");block(length-.22,length,1.08,depth,level+.36,roof,"plaster")
    block(0,length,depth-.25,depth,level+.36,roof,"plaster")
    block(-.04,length+.04,1.18,depth+.13,roof+.003,roof+.14,"cap")
    for k in range(5):
        for j in (1.45,4.6,7.9):
            z=level+k*2.69
            block(j-.67,j+.67,depth,depth+.04,z+.85,z+2.17,"steel",trim)
            block(j-.61,j+.61,depth+.035,depth+.055,z+.93,z+2.08,"glass",trim)
            block(j-.024,j+.024,depth+.054,depth+.075,z+.93,z+2.08,"steel",trim)
            block(j-.72,j+.72,depth-.03,depth+.17,z+.77,z+.87,"cap",trim)
    records.append({"id":6,"original_return":1.10,"finished_depth":depth,"roof":roof,"rear_mid_enu":[*en(4.7,depth),level+3.6]})
    s.sections["closed_residential_shells"]=records

def planting(s):
    earth=s.part("COL_Dec03_MatiRootBeds"); stone=s.part("Dec03_MatiPlanterCoping")
    old=Ground(HERE.parent/"matijie_r066/parent-ground.json")
    def west(n):
        e,w,_=coords(n);return e-w-.52
    for start,end in ((140,160.60),(169,194.0)):
        for a,b in zip(np.linspace(start,end,math.ceil(end-start)+1)[:-1],np.linspace(start,end,math.ceil(end-start)+1)[1:]):
            ring=[(west(a)-2.91,a),(west(b)-2.91,b),(west(b)-.62,b),(west(a)-.62,a)]
            upper=[old.h(*p)+.64 for p in ring]
            s.prism(earth,ring,[min(s.h(p)-.17,h-.31) for p,h in zip(ring,upper)],upper,"soil")
            kerb=[(west(a)-3.02,a),(west(b)-3.02,b),(west(b)-2.87,b),(west(a)-2.87,a)]
            s.prism(stone,kerb,[s.h(p)-.12 for p in kerb],[old.h(*p)+.67 for p in kerb],"stone")
    s.retire += ["R066_PlantedShelf","Mati35_LaneFenceIron","Review35_FineBlackRails","Review35_StoneRailFeetAndFixings"]
    s.sections["rail35"]={"kept":"R066_CourtyardFenceAndBrick","retired":s.retire[1:],"existing_approach":"COL_Mati35_PublicApproach"}
    s.sections["root_support"]={"count":8,"actual_mesh_root_above_original_ground_m":[.556,.558],"new_bed_height_m":.64,"new_outer_offset_m":2.91}

def turn34(s):
    bank=s.part("COL_Dec03_Mati34SupportedLanding")
    details=s.part("Dec03_Mati34LandingCoping")
    z=47.15
    # Match the raised side of the surveyed corner; the original lower walk passes south of N165.55.
    ring=[(-68.50,165.69),(-67.39,165.69),(-67.39,168.52),(-71.08,168.52),(-71.08,167.00),(-68.75,166.79)]
    s.prism(bank,ring,[s.h(p)-.23 for p in ring],[z-.12]*len(ring),"brick")
    s.prism(bank,ring,[z-.125]*len(ring),[z]*len(ring),"flags")
    start=-71.02;end=-77.76
    y0,y1=167.02,168.51
    lower=s.h((end,(y0+y1)/2))+.025
    count=math.ceil((z-lower)/.173);tread=(start-end)/count
    for j in range(count):
        x0=start-j*tread;x1=x0-tread
        top=z-(j+1)*(z-lower)/count
        q=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        s.prism(bank,q,[min(s.h(p)-.20,top-.16) for p in q],[top-.065]*4,"brick")
        s.prism(bank,q,[top-.067]*4,[top]*4,"flags")
        a=(x0,y1-.09,top+.94);b=(x1,y1-.09,top+.94-(z-lower)/count)
        details.tube(a,b,.032,"steel",10)
        if j%4==0:details.tube((a[0],a[1],top),a,.029,"steel",10)
    for i,j in ((1,2),(2,3)):
        a=np.array([*ring[i],z]);b=np.array([*ring[j],z])
        details.tube(a+[0,0,.93],b+[0,0,.93],.034,"steel")
        for f in np.linspace(0,1,math.ceil(np.linalg.norm(a-b)/.85)+1):
            p=a+(b-a)*f;details.tube(p,p+[0,0,.93],.026,"steel")
    s.sections["corner34"]={"top_enu":[-69.49,167.6,z],"lower_enu":[end,167.76,lower],"risers":count,"riser_m":(z-lower)/count,"step_m":tread,"min_foot_embed_m":.20}

def foundations(s):
    mesh=s.part("COL_Dec03_SlopedHouseFoundations")
    trim=s.part("Dec03_SlopedFoundationDrainVents")
    data=[]
    for name,rec in s.data["footprints"].items():
        if name!="Context_authored_4_2_plaster_grey":continue
        e=np.array(rec["en"]);top=rec["base"]+.035
        # The measured underside loops have clockwise winding. Remain within the original plan at every edge.
        winding=np.sign(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(e,e[1:])))
        samples=[]
        for a,b in zip(e,e[1:]):
            axis=b-a;l=np.linalg.norm(axis)
            if l<.01:continue
            axis/=l;inside=np.array([-axis[1],axis[0]])*winding
            count=math.ceil(l/1.20)
            for k in range(count):
                p=a+(b-a)*k/count;q=a+(b-a)*(k+1)/count
                ring=[p+.014*inside,q+.014*inside,q+.29*inside,p+.29*inside]
                vals=[s.h(x) for x in ring];samples.extend([top-v for v in vals])
                if min(vals)>top-.012:continue
                s.prism(mesh,ring,[min(h-.22,top-.12) for h in vals],[top]*4,"stone")
                if k%4==2 and max(vals)<top-.90:
                    mid=(p+q)/2
                    vv=mid+inside*.008
                    trim.tube((*vv,top-.43),(*(vv-inside*.062),top-.455),.048,"steel",10)
        data.append({"parent":name,"max_parent_gap":max(samples),"min_parent_gap":min(samples),"inset_from_house_plan":.014,"toe_embed":.22})
    s.sections["uphill_houses"]=data

def east_house_foundation(s):
    """Close the downhill underside without extending masonry onto the player's walking surface."""
    house = "Context_809889603_plaster_ochre"
    footprint = s.data["footprints"][house]
    ring = np.asarray(footprint["en"][:-1], dtype=float)
    twice_area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, np.roll(ring, -1, axis=0)))
    if twice_area < 0:
        ring = ring[::-1]
    edges = np.roll(ring, -1, axis=0) - ring
    lengths = np.linalg.norm(edges, axis=1)
    inward = np.column_stack((-edges[:, 1], edges[:, 0])) / lengths[:, None]
    # Intersect the offset faces of both adjoining walls at each original corner.
    bisectors = np.roll(inward, 1, axis=0) + inward
    offsets = bisectors / np.sum(bisectors * inward, axis=1)[:, None]
    outside = ring + .014 * offsets
    inside = ring + .29 * offsets
    top = footprint["base"] + .035
    stations = []
    raw_ground = []
    for edge, length in enumerate(lengths):
        following = (edge + 1) % len(ring)
        divisions = math.ceil(length / .70)
        for index in range(divisions):
            t = index / divisions
            outer = (1 - t) * outside[edge] + t * outside[following]
            inner = (1 - t) * inside[edge] + t * inside[following]
            outer_z, inner_z = s.h(outer), s.h(inner)
            raw_ground.append(outer_z)
            stations.append(((*outer, min(outer_z - .22, top - .12)), (*inner, min(inner_z - .22, top - .12)),
                             (*outer, top), (*inner, top)))
    # One closed ring. Add each exposed face once, including roof and toe at all bends.
    mesh = s.part("COL_Dec03_EastOchrePlinth")
    for left, right in zip(stations, stations[1:] + stations[:1]):
        a, b, c, d = left
        e, f, g, h = right
        mesh.face([a, e, g, c], "stone")
        mesh.face([b, d, h, f], "stone")
        mesh.face([c, g, h, d], "stone")
        mesh.face([a, b, f, e], "stone")
    s.sections["east_house_foundation"] = {
        "parent": house, "mesh": mesh.name, "original_floor_m": footprint["base"],
        "original_loop_enu": footprint["en"], "perimeter_stations": len(stations),
        "terrain_min_max_m": [min(raw_ground), max(raw_ground)],
        "outside_face_inset_m": .014, "buried_toe_m": .22, "top_overlap_m": .035,
    }


def lane30(s):
    from mathutils import Vector
    sys.path.insert(0,str(HERE.parents[1]/"street_groups/north_edges"))
    # Reuse the original line register rather than projecting the columns by eye a second time.
    import runpy
    Edge=runpy.run_path(str(HERE.parents[1]/"street_groups/north_edges/build.py"))["Edge"]
    src=HERE.parents[1]/"street_groups/western_public_30_31_33_49/field.json"
    line=Edge([(-204.735,140.05),*json.loads(src.read_bytes())["public_lines"]["30"]],s.ground)
    masonry=s.part("COL_Dec03_West30JoinedLaneWalls"); finish=s.part("Dec03_West30CapsAndThreshold")
    def prism(part,a,b,x,y,low,high,mat):
        ring=[tuple(line.en(st,v)) for st,v in ((a,x),(b,x),(b,y),(a,y))]
        s.prism(part,ring,[s.h(p)+low for p in ring],[s.h(p)+high for p in ring],mat)
    # The two gate piers and the signed window face remain in their established positions.
    # Give the piers orthogonal returns, a continuous threshold and a small, backed planting bed.
    for a,b in ((1.08,3.96),(5.66,8.10)):
        prism(masonry,a,b,2.55,2.92,-.18,.92,"brick")
        prism(finish,a-.025,b+.025,2.515,2.955,.915,1.015,"cap")
        end=a if a<2 else b-.25
        prism(masonry,end,end+.25,2.63,3.94,-.18,.85,"brick")
    for a,b in ((1.25,3.69),(5.94,7.95)):
        prism(masonry,a,b,2.96,3.82,-.14,.51,"soil")
    prism(masonry,3.86,5.75,1.12,3.65,-.15,.032,"flags")
    for v in (1.24,1.65,2.07,2.50,2.96,3.39):
        prism(finish,3.88,5.73,v,v+.021,.032,.036,"cap")
    # Join the opposite jamb to both the window's backing and the retaining face.
    prism(masonry,.52,.78,-3.24,-1.90,-.20,1.86,"stone")
    prism(masonry,5.58,5.81,-3.22,-1.93,-.20,1.94,"stone")
    s.sections["west_lane30"]={"retained":"Review30_PublicWallWindowReturn","old_pier_stations":[3.92,5.41],
        "public_through_width_m":2.84,"new_threshold_enu":[*line.en(4.72,2.15),s.h(line.en(4.72,2.15))+.032]}

def build(s):
    finished_houses(s);planting(s);turn34(s);foundations(s);lane30(s)
    east_house_foundation(s)
