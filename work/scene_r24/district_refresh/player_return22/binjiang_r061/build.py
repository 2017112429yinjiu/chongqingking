"""Build the independent, editable R061 layer. Run in Blender 4.3.2 with -- OUTPUT."""
from pathlib import Path
import json
import importlib.util
import math
import sys
import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parents[1]/'acceptance')]
from alignment import WEST,EAST,SOUTH,NORTH,SERVICE_WEST,SERVICE_EAST,Grades,en,centre,ease
from ground import ParentGround,ASSETS
authoring = importlib.util.spec_from_file_location('district_authoring', HERE.parents[1]/'acceptance/build.py')
common = importlib.util.module_from_spec(authoring)
authoring.loader.exec_module(common)


class Region(common.Region):
    def use_existing_donor_images(self):
        for asset, image in self.images.items():
            image.filepath = '//../../../../project/chongqing_godot_v05/assets/' + asset


def stations(start,end,spacing):
    count=math.ceil((end-start)/spacing)
    return [start+(end-start)*i/count for i in range(count+1)]


def ribbon(mesh, heights, xs, offsets, mat):
    for a,b in zip(xs,xs[1:]):
        for left,right in zip(offsets,offsets[1:]):
            mesh.face([(*en(e,t),heights(e,t)) for e,t in ((a,left),(b,left),(b,right),(a,right))],mat)


def prism(mesh, a,b,t0,t1, low,high,mat):
    ring=((a,t0),(b,t0),(b,t1),(a,t1))
    mesh.solid([(*en(e,t),low(e,t)) for e,t in ring], [(*en(e,t),high(e,t)) for e,t in ring],mat)


def tube(mesh,start,end,radius,mat,sides=12):
    a,b=Vector(start),Vector(end)
    axis=(b-a).normalized()
    x=axis.cross(Vector((0,0,1)))
    if x.length<.02:
        x=axis.cross(Vector((1,0,0)))
    x.normalize()
    y=axis.cross(x).normalized()
    offset=[radius*(x*math.cos(i*math.tau/sides)+y*math.sin(i*math.tau/sides)) for i in range(sides)]
    mesh.solid([a+p for p in offset],[b+p for p in offset],mat)


def finish(region, name, base, size, tint, *, ambient=.14, metal=False):
    prefix='chongqing_district_'+base+'_'
    mat=region.pbr(name,(.85,.85,.85),prefix+'diff_'+size+'.jpg', prefix+'nor_gl_'+size+'.jpg',
                   prefix+'rough_'+size+'.png',ambient=ambient,tint=tint,normal_strength=.60 if metal else .72)
    if metal:
        mat.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.48
    return mat


def main(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    out.mkdir(parents=True,exist_ok=True)
    parent=ParentGround()
    g=Grades(parent)
    r=Region('r061')
    asphalt=finish(r,'upper aggregate', 'asphalt_02','1k',[.81,.82,.82],ambient=.07)
    service=finish(r,'loading street asphalt','asphalt_02','1k',[.68,.70,.71],ambient=.15)
    walkway=finish(r,'worn loading apron','concrete_floor_worn_001','2k',[.89,.87,.83],ambient=.16)
    slab=finish(r,'bridge concrete','concrete_wall_006','2k',[.78,.79,.78])
    cap=finish(r,'exposed coping','concrete_floor_worn_001','2k',[.78,.81,.82])
    dark=finish(r,'underside girders','concrete_wall_006','2k',[.49,.54,.58],ambient=.17)
    white=finish(r,'white enamel','concrete_floor_worn_001','2k',[1.,1.,.96],metal=True)
    blue=finish(r,'blue pipe collars','concrete_floor_worn_001','2k',[.09,.40,.79],metal=True)
    line=finish(r,'worn lane paint','concrete_floor_worn_001','2k',[1.,1.,.99],ambient=.26)
    bearing=finish(r,'steel bearings','rusty_painted_metal','2k',[.32,.36,.38],metal=True)
    top=r.mesh('COL_R061_RiversideUpper')
    structure=r.mesh('R061_FasciasAndGirders')
    parapet=r.mesh('COL_R061_DeckParapets')
    edging=r.mesh('R061_CopingAndBlueWhitePipe')
    stripes=r.mesh('R061_RoadPaint')
    piers=r.mesh('COL_R061_PiersAndCrossheads')
    lower=r.mesh('COL_R061_LoadingStreet')
    apron=r.mesh('COL_R061_LoadingApron')
    base=r.mesh('R061_EdgeFoundations')
    upperxs=stations(WEST,EAST,1.)
    lowerxs=stations(SERVICE_WEST,SERVICE_EAST,.8)
    ribbon(top,g.upper,upperxs,[SOUTH,-3.35,-1.75,.15,NORTH],asphalt)
    # The deck underside is physical for measuring clearance from the street below.
    for a,b in zip(upperxs,upperxs[1:]):
        for t0,t1 in [(SOUTH,NORTH)]:
            def rear(e,t):
                return g.upper(e,t)-(.52 if e>=-14 else .12+.40*ease((e+38)/24))
            pts=[(a,t0),(a,t1),(b,t1),(b,t0)]
            top.face([(*en(e,t),rear(e,t)) for e,t in pts],slab)
            for t,order in [(t0,(a,b)),(t1,(b,a))]:
                u,v=order
                top.face([(*en(u,t),rear(u,t)),(*en(v,t),rear(v,t)),
                          (*en(v,t),g.upper(v,t)),(*en(u,t),g.upper(u,t))],slab)
    for t in [-4.8,-1.8,1.04]:
        for a,b in zip(upperxs[::4], upperxs[4::4]):
            prism(structure,a,b,t-.24,t+.24,lambda e,q:g.upper(e,q)-.93,lambda e,q:g.upper(e,q)-.50,dark)
    # Parapet faces have a wide foot, sloped toe and narrow raised cap. Leave
    # hairline construction joints in the finish while the physical edges stay closed.
    edges=stations(-19.,EAST,3.35)
    for side,sign in [(NORTH,-1.),(SOUTH,1.)]:
        profile=[(0.,0.),(.53,0.),(.53,.09),(.30,.35),(.275,.57),(.055,.57),(0.,.47)]
        for i,(a,b) in enumerate(zip(edges,edges[1:])):
            def elevation(e,t):
                return g.upper(e,t)
            solid_rings=[]
            for e in (a,b):
                ramp=ease((e+19.)/9.)
                solid_rings.append([(*en(e,side+sign*t),elevation(e,side+sign*t)+z*ramp) for t,z in profile])
            first,last=solid_rings
            if sign>0: first,last=first[::-1],last[::-1]
            parapet.solid(first,last,slab)
            if a< -10.:continue
            prism(edging,a+.022,b-.022,min(side+sign*.02,side+sign*.29),max(side+sign*.02,side+sign*.29),
                  lambda e,t:g.upper(e,t)+.55,lambda e,t:g.upper(e,t)+.605,cap)
            axis=side+sign*.16
            def xyz(e,z):return (*en(e,axis),g.upper(e,axis)+z)
            tube(edging,xyz(a,.58),xyz(a,.87),.047,blue,10)
            middle=a+.62*(b-a)
            tube(edging,xyz(a,.86),xyz(middle,.86),.061,white)
            tube(edging,xyz(middle,.86),xyz(b,.86),.061,blue)
    for t in [NORTH-.80,SOUTH+.68]:
        ribbon(stripes,lambda e,q:g.upper(e,q)+.013,upperxs,[t-.057,t+.057],line)
    for e in range(-30,258,10):
        ribbon(stripes,lambda x,t:g.upper(x,t)+.015,stations(e,min(e+4.,EAST),1.15),[-2.57,-2.44],line)
    # Pillars bear on the underlying soil, even when the river context skin is higher.
    for e in range(-10,250,17):
        outside,inside=-5.42,1.67
        deck=g.upper(e,inside)
        ground_high=max(g.existing(e,t)[0] for t in (outside,inside))
        if deck-ground_high<2.2:continue
        for t in (outside,inside):
            h0=g.existing(e,t)[0]-.56
            prism(piers,e-.54,e+.54,t-.38,t+.38,lambda x,q:h0,lambda x,q:deck-1.16,slab)
            prism(piers,e-.79,e+.79,t-.62,t+.62,lambda x,q:deck-1.85,lambda x,q:deck-1.16,cap)
        prism(piers,e-.56,e+.56,SOUTH+.22,NORTH-.22,lambda x,t:deck-1.37,lambda x,t:deck-.92,slab)
        for t in [-4.8,-1.8,1.04]:
            prism(structure,e-.44,e+.44,t-.36,t+.36,lambda x,q:deck-.97,lambda x,q:deck-.85,bearing)
    # Near the joins the older lane ends across the transverse section. Keep its
    # raised edge out of the wheel track. Continue the same rings across the
    # transition so that a shared edge never ends halfway along another face.
    lane_offsets = [-4.8, -3., -1.8, -1.45, -1.15, -.8, -.45, -.15, .15, .4, .65, 1.15, 1.8, 2.75]
    ribbon(lower,g.lower,lowerxs,lane_offsets,service)
    ribbon(apron,g.lower,lowerxs,[-7.3,-6.25,-4.8],walkway)
    ribbon(apron,g.lower,lowerxs,[2.75,3.7,5.,6.5,8.,9.7],walkway)
    for a,b in zip(lowerxs,lowerxs[1:]):
        for t,eorder in [(-7.3,(a,b)),(9.7,(b,a))]:
            u,v=eorder
            base.face([(*en(u,t),g.existing(u,t)[0]-.20),(*en(v,t),g.existing(v,t)[0]-.20),
                       (*en(v,t),g.lower(v,t)),(*en(u,t),g.lower(u,t))],slab)
    # Runoff edge, spaced drainage grates and parking-bay markings on the loading side.
    for e in range(79,205,9):
        ribbon(stripes,lambda x,t:g.lower(x,t)+.014,[e,e+.09],[5.4,7.,8.7],line)
    for e in range(65,210,8):
        for k in range(6):
            ribbon(edging,lambda x,t:g.lower(x,t)+.016,[e+k*.085,e+k*.085+.026],[-5.19,-4.87],bearing)
    # The new lower street meets the unchanged surfaces at both ends. The optical
    # river skin is clipped only under the continuous asphalt and loading apron.
    guide=json.loads((HERE/'stations.json').read_bytes())
    tracks={}
    for tag,xs,lat,h in [('upper',stations(WEST+4,247.,3.6),-.25,g.upper),
                          ('lower',stations(65.,207.,2.6),-.80,g.lower)]:
        tracks[tag]=[[*en(e,lat),h(e,lat)] for e in xs]
    upper_eyes=[]
    for pose in guide['views']:
        x,n=pose['foot_enu'][:2]
        h=g.upper(x,n-centre(x))
        copy=dict(pose,foot_enu=[x,n,h],eye_enu=[x,n,h+guide['eye_height_m']],
                  target_enu=[*pose['target_enu'][:2],h+guide['eye_height_m']])
        upper_eyes.append(copy)
    r.points={'binjiang-r061':[upper_eyes[1]['foot_enu'],upper_eyes[1]['target_enu']],
              'binjiang-r061-lower':[[*en(74.,-.80),g.lower(74.,-.8)],[*en(87.,-.80),g.lower(87.,-.8)+1.55]]}
    layout=json.loads((ASSETS/'layout.json').read_bytes())
    relocated={}
    for i,tree in enumerate(layout['planting']):
        e,n,u=tree['east_north_up']
        if not WEST<e<249.:continue
        t=n-centre(e)
        # Never move an inland tree merely because it lies under the other flyover.
        if not (SOUTH-1.0<t<NORTH+.7 or (SERVICE_WEST<e<SERVICE_EAST and -7.5<t<9.8)):continue
        edge=-10.6-(i%3)*.73
        soil,bank,_=g.existing(e,edge)
        z=max(soil,bank)
        relocated['Outer500_Plant_%03d'%i]={'old_enu':[e,n,u],'mesh_enu':[*en(e,edge),z],'soil_up':z}
    for i,e in enumerate(range(54,249,11)):
        t=-11.9-((i*7)%5)*.86
        soil,bank,_=g.existing(e,t)
        r.trees.append({'name':'R061_ParkCanopy_%02d'%i,'donor':'Outer500_Plant_%03d'%[22,31,87,52,44][i%5],
                        'enu':[*en(e,t),max(soil,bank)],'yaw':(i*1.73)%6.28,'scale':1.85+(i%3)*.23})
    # Authoring and installed source both live four directories above the Godot project.
    r.save(out)
    path=out/'acceptance-r061.json'
    plan=json.loads(path.read_bytes())
    plan.update({'routes_enu':tracks,'verge_trees':relocated,'upper_registered_views':upper_eyes,
                 'walk_route_enu':[[*en(e,-.8),g.lower(e,-.8)] for e in stations(74.,157.,3.)],
                 'height_basis':'Game west road surface, preserved opposite carriageway and two-level clearance; the 2020 panorama Z is not an absolute elevation.'})
    path.write_text(json.dumps(plan,ensure_ascii=False,indent=1)+'\n')
    (out/'upper-stations.json').write_text(json.dumps(dict(guide,views=upper_eyes),ensure_ascii=False,indent=1)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[sys.argv.index('--')+1]).resolve())
