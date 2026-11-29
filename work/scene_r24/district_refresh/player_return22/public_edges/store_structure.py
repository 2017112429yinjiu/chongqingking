"""Liangtingzi's three observed public bays meet the retained plot 43 shell.
Coordinates are in the measured sign frame. The private rear stair is a game connection.
"""
from collections import defaultdict
from math import sin, cos
import bpy
import numpy as np
from build import box


def gallery(scope, edge, plot):
    # The rear plane of the existing house crosses the sign obliquely. Set the
    # inner edge of every slab, jamb and return from this actual plane.
    along = np.array((cos(plot['bearing']), sin(plot['bearing'])))
    rear = np.array((-along[1], along[0]))
    ends = [edge.local(*(np.array(plot['east_north']) + u*along + plot['depth']/2*rear))
            for u in (-plot['width']/2,plot['width']/2)]
    slope = (ends[1][1]-ends[0][1])/(ends[1][0]-ends[0][0])
    def shell(u):return ends[0][1]+(u-ends[0][0])*slope
    stone = scope.finish('cast concrete edges and soffits',(.62,.62,.56),'concrete_wall_006_diff_2k.jpg',.22)
    brick = scope.finish('grey fitted street piers',(.51,.51,.49),'brick_wall_08_diff_2k.jpg',.21)
    tile = scope.finish('celadon glazed mosaic',(.59,.74,.68),'district_500/acceptance_textures/north-celadon-mosaic.jpg',.21)
    rim = scope.finish('mosaic edge flashing',(.47,.48,.43),'rusty_painted_metal_diff_2k.jpg',.19,metal=.42)
    window = scope.finish('shaded courtyard glass',(.17,.24,.23),metal=.40,rough=.30)
    iron = scope.finish('weathered window frames',(.29,.30,.26),'rusty_painted_metal_diff_2k.jpg',.12,metal=.45)
    main = scope.mesh('Player43_JoinedMosaicStreetElevation')
    cg = scope.mesh('COL_Player43_ArcadeLoadBearingReturns')
    windows = scope.mesh('Player43_RecessedCasementsAndGuards')
    scope.retired.append('Review43_MosaicReturnBalconiesAndWindowGuards')
    def band(mesh,l,r,front,back,z0,z1,mat):
        ring=[(l,front(l)),(r,front(r)),(r,back(r)),(l,back(l))]
        mesh.solid([edge.world(u,v,z0) for u,v in ring],[edge.world(u,v,z1) for u,v in ring],mat)
    def shift(fn,k):return lambda u:fn(u)+k
    def fixed(v):return lambda u:v
    # Plinth, the actual 3.67 m sign, the recessed paired gate and three threshold
    # treads are retained. Its cap ties both neighbouring street bays into the shell.
    for l,r in [(-5.6,-5.32),(-2.19,-1.91),(-.18,.015),(3.63,3.83),(5.92,6.17)]:
        back = lambda u:max(.56,shell(u)+.16)
        band(cg,l,r,fixed(.27),back,-.24,2.55,brick)
    band(main,-5.58,6.17,fixed(.03),lambda u:max(.52,shell(u)+.16),2.49,2.65,stone)
    # Real wings fold in plan. Keep the measured 1.72 m game stair open up to
    # the rear threshold. The more easterly return stops short of its long flight.
    bays=[(-5.58,-3.25,-1.03,-1.37),(-3.25,-.82,-1.37,-1.22),(-.82,1.52,-1.22,-.92),
          (4.56,6.36,-.83,-1.05),(6.36,8.62,-1.05,-1.19)]
    levels=[(2.65,4.88),(4.90,7.83),(7.85,10.54)]
    for l,r,fl,fr in bays:
        def nose(u):return fl+(fr-fl)*(u-l)/(r-l)
        # Faces facing the street are forward of the shell, the hidden tail is
        # set into it. No open slot is left between the apartment and the shop.
        def facade(u):return min(shell(u)-.18,nose(u)+.87)
        for idx,(floor,ceiling) in enumerate(levels):
            band(main,l,r,nose,shift(shell,.17),floor-.13,floor+.09,stone)
            band(main,l,r,nose,shift(nose,.12),floor+.085,floor+.70,tile)
            band(main,l,r,shift(nose,-.025),shift(nose,.15),floor+.70,floor+.755,rim)
            band(main,l,l+.14,shift(nose,.11),shift(shell,.16),floor+.09,floor+.70,tile)
            # Recessed sashes sit in a framed aperture with actual reveals on
            # all four edges. Avoid coplanar plates in front of the old wall.
            band(main,l,r,facade,shift(shell,.15),floor+.08,floor+.87,tile)
            for u0,u1 in ((l,l+.28),(r-.30,r)):
                band(main,u0,u1,facade,shift(shell,.15),floor+.87,ceiling,brick)
            band(main,l,r,facade,shift(shell,.15),ceiling-.35,ceiling,tile)
            a,b=l+.27,r-.29
            band(windows,a,b,shift(facade,.085),shift(facade,.102),floor+.855,ceiling-.33,window)
            for u in (a,(2*a+b)/3,(a+2*b)/3,b-.035):
                band(windows,u,u+.034,shift(facade,.018),shift(facade,.090),floor+.87,ceiling-.34,iron)
            band(windows,a,b,shift(facade,.008),shift(facade,.089),ceiling-.79,ceiling-.752,iron)
            for i in range(1,10):
                u=a+(b-a)*i/10
                band(windows,u,u+.018,shift(nose,.075),shift(nose,.104),floor+.745,floor+1.04,iron)
            band(windows,a,b,shift(nose,.060),shift(nose,.116),floor+1.03,floor+1.066,iron)
        for u0,u1 in ((l,l+.105),(r-.105,r)):
            band(main,u0,u1,facade,shift(shell,.17),2.62,10.54,tile)
    # Inside the stair notch the original upstairs door opens directly onto the
    # upper landing. A high connecting lintel clears both the head and the turn.
    band(main,1.52,4.56,shift(shell,-.08),shift(shell,.16),7.78,8.16,tile)
    for l,r in [(1.52,1.70),(4.34,4.56)]:
        band(main,l,r,shift(shell,-.09),shift(shell,.16),4.89,7.79,tile)
    return {'house_plane_local_uv':ends,'stair_well_u':[1.52,4.56], 'sign_length_m':3.667,
            'wing_intervals_u':[list(b) for b in bays], 'highest_door_tread_local_z':4.91004}


def waist(scope, part, edge, route, ground_at):
    """Refit the original 22 tread polygons. Close the underside, joint risers and flanks."""
    old=part.data
    top=[f for f in old.polygons if f.normal.z>.95]
    assert len(top)==22, len(top)
    mats=list(old.materials);layer=old.uv_layers.active
    rings=[[tuple(old.vertices[i].co) for i in f.vertices] for f in top]
    def xy(p):return tuple(round(float(v),4) for v in p[:2])
    def pair(a,b):return tuple(sorted((xy(a),xy(b))))
    levels=defaultdict(list);edges=defaultdict(list)
    for i,ring in enumerate(rings):
        for a,b in zip(ring,ring[1:]+ring[:1]):
            levels[xy(a)].append(a[2]);edges[pair(a,b)].append(i)
    def underside(p):return (*p[:2],min(levels[xy(p)])-.235)
    verts=[];faces=[];materials=[];uv=[]
    def add(points,mat,coords=None):
        pos=len(verts);verts.extend(points);faces.append(list(range(pos,pos+len(points))));materials.append(mat)
        if coords is None:
            normal=np.cross(np.subtract(points[1],points[0]),np.subtract(points[2],points[0]));axes=np.argsort(np.abs(normal))[:2]
            coords=[(p[axes[0]]*.72,p[axes[1]]*.72) for p in points]
        uv.append(coords)
    for i,(ring,f) in enumerate(zip(rings,top)):
        add(ring,f.material_index,[tuple(layer.data[k].uv) for k in f.loop_indices]);add([underside(p) for p in reversed(ring)],1)
        for a,b in zip(ring,ring[1:]+ring[:1]):
            neighbours=[j for j in edges[pair(a,b)] if j!=i]
            if neighbours:
                low=min(rings[j][0][2] for j in neighbours)
                if low>=a[2]-.0004:continue
                lower=[(*p[:2],low) for p in (a,b)]
            else:lower=[underside(a),underside(b)]
            add([*lower,b,a],1)
    mesh=bpy.data.meshes.new('Two flights and independent stair waist');mesh.from_pydata(verts,[],faces);mesh.update()
    for mat in mats:mesh.materials.append(mat)
    uvl=mesh.uv_layers.new(name='UVMap')
    for f,m,row in zip(mesh.polygons,materials,uv):
        f.material_index=m
        for k,v in zip(f.loop_indices,row):uvl.data[k].uv=v
    # Each parent's upward tread is the first polygon appended for its ring.
    expected={tuple(tuple(round(v,5) for v in pt) for pt in ring) for ring in rings}
    actual={tuple(tuple(round(v,5) for v in mesh.vertices[k].co) for k in f.vertices) for f in mesh.polygons if f.normal.z>.95}
    assert expected==actual,(len(expected),len(actual))
    part.data=mesh
    # The deck is borne at the existing house end, the actual turn, the long
    # flight and its lower toe. Put the turn pier outside the sign's street bay.
    pillars=scope.mesh('COL_Player43_StairLandingBearings')
    mat=scope.finish('stair bearing masonry',(.65,.64,.57),'stone_wall_05_diff_2k.jpg',.22)
    records=[]
    for u,v,up in [(4.02,-3.16,3.833),(9.00,-2.24,3.14),(15.45,-1.53,2.13)]:
        e,n,_=edge.world(u,v,0);ground=ground_at(e,n)-edge.height
        box(pillars,edge.world,u-.16,u+.16,v-.24,v+.24,ground-.18,up-.17,mat)
        box(pillars,edge.world,u-.24,u+.24,v-.32,v+.32,up-.23,up+.01,mat)
        records.append([float(e),float(n),float(ground+edge.height),float(up+edge.height)])
    return {'retained_top_polygons':len(top),'unchanged_top_vertices':sum(map(len,rings)),
            'slab_min_thickness_m':.235,'supports_en_base_top':records,'rise_m':route['rise_m'],'step_counts':route['steps']}
