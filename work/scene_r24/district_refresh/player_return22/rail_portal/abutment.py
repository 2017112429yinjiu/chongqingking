"""Finish the two-track bridge at its registered uphill tunnel transition."""
from pathlib import Path
import sys,json,math
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parent/'rooms'),str(here.parent/'north_lane')]
from build_rooms import Region,SCENE,G,UVSurface,coordinates
from connect_yards import orient
def build(out):
    ctl=json.loads((here/'join.json').read_text());x0=np.array(ctl['original_centreline_terminal_enu'])
    tangent=np.array(ctl['former_bridge_direction']);bore=np.array(ctl['mapped_bore_direction']);right=np.array(ctl['section_right'])
    group=Region('north-rail-transition')
    bank=group.mesh('COL_Player17_NorthPortalEarthAndMasonry',UVSurface);face=group.mesh('Player17_RailPortalLiningAndCoping',UVSurface)
    deck=group.mesh('Player17_ContinuationOfSteelBoxAndScreen',UVSurface);metal=group.mesh('Player17_BearingsAndFrameDivisions',UVSurface)
    scope=SCENE/'district_500/outer_district.blend'
    with bpy.data.libraries.load(str(scope)) as (available,imports):
        imports.objects=[n for n in available.objects if n.startswith('COL_Outer500_Surface_') and n.split('_')[-2] in ('01','02','03') and n.split('_')[-1] in ('03','04','05')]
    bv=[]
    for obj in imports.objects:
        bpy.context.collection.objects.link(obj);xyz=coordinates(obj);bv.append(BVHTree.FromPolygons(xyz.tolist(),[p.vertices[:] for p in obj.data.polygons]))
    def en(s,v):
        # Blend the small change of tunnel bearing before the covered part vanishes into the hill.
        f=max(0.,min(1.,s/12.));return x0[:2]+s*tangent+max(0.,s-5.)*(bore-tangent)*f+v*right
    def floor(s,v):
        p=en(s,v)
        h=next((res.z for b in bv if (res:=b.ray_cast(Vector((*p,105)),Vector((0,0,-1)),200)[0]) is not None),None)
        if h is None:raise ValueError(('missing live ground',s,v,p))
        return h
    def p(s,v,z):return (*en(s,v),z)
    base=x0[2]
    stock='chongqing_district_'
    rock=group.mossy_wall('rough-cut stone wings',(.65,.64,.56))
    concrete=group.pbr('mineral concrete arch',(.71,.73,.71),stock+'concrete_wall_006_diff_2k.jpg',stock+'concrete_wall_006_nor_gl_2k.jpg',stock+'concrete_wall_006_rough_2k.png',ambient=.17)
    steel=group.finish('galvanised bearing plates',(.48,.51,.52),'district_500/acceptance_textures/repair-workshop-steel-albedo.jpg',.14,metal=.45,rough=.51)
    grass=group.pbr('vegetated bank shoulder',(.58,.64,.49),'district_500/acceptance_textures/turf-albedo.jpg','district_500/acceptance_textures/turf-normal.jpg','district_500/acceptance_textures/turf-rough.jpg',ambient=.18)
    gravel=group.pbr('free-draining ballast',(.60,.61,.55),stock+'leaf_scattered_gravel_diff_2k.jpg',stock+'leaf_scattered_gravel_nor_gl_2k.jpg',stock+'leaf_scattered_gravel_rough_2k.png',ambient=.15)
    def panel(obj,poly,mat,normal):
        xyz=np.asarray(poly);u=xyz[1]-xyz[0]
        if np.linalg.norm(u)<.0001:return
        u=u/np.linalg.norm(u);v=np.cross(u,normal);v/=max(np.linalg.norm(v),.001)
        uv=[(float((q-xyz[0])@u)/2.,float((q-xyz[0])@v)/2.) for q in xyz]
        orient(obj,poly,mat,uv,normal)
    forward=(*tangent,0);toward=tuple(-x for x in forward)
    def sweep(obj,stations,profile,mat):
        for s,t in zip(stations,stations[1:]):
            for (l,z),(r,h) in zip(profile,profile[1:]):
                q=[p(s,l,base+z),p(t,l,base+z),p(t,r,base+h),p(s,r,base+h)]
                normal=np.cross(np.subtract(q[1],q[0]),np.subtract(q[2],q[0]));normal/=max(.001,np.linalg.norm(normal))
                panel(obj,q,mat,normal)
    # Complete the short gap between the original 23 m box/hood and the recessed portal.
    sweep(deck,[0.,1.4,3.7,6.5], [(-11.5,2.95),(-11.5,2.05),(-8.1,0),(8.1,0),(11.5,2.05),(11.5,2.95)],concrete)
    sweep(deck,[-1.45,.04,2.,4.1,6.6],[(-10.72,2.78),(-10.72,4.70),(-10.15,5.68),(-8.92,6.43),(-6.50,6.7),(6.5,6.7),(8.92,6.43),(10.15,5.68),(10.72,4.7),(10.72,2.78)],concrete)
    # Old piers remain visible in front of the grounded backwall. Extend both ends down to real terrain.
    for side in [-1,1]:
        for l,r in [(0.,2.1),(2.1,5.6),(5.6,9.1),(9.1,12.46)]:
            a,b=side*l,side*r
            panel(bank,[p(4.94,a,floor(4.94,a)-.16),p(4.94,b,floor(4.94,b)-.16),p(4.94,b,base+.20),p(4.94,a,base+.20)],rock,toward)
        end=side*12.46
        panel(bank,[p(4.94,end,floor(4.94,end)-.16),p(5.38,end,floor(5.38,end)-.16),
                    p(5.38,end,base+.20),p(4.94,end,base+.20)],rock,(*list(side*right),0.))
        sweep(metal,[1.3,1.61,4.90],[(side*5.95,-.13),(side*5.95,.018),(side*6.35,.018)],steel)
    for vi in range(-12,13):
        lo,hi=vi-.25,vi+.75
        if hi<-12.4 or lo>12.4:continue
        lo=max(lo,-12.4);hi=min(hi,12.4)
        panel(face,[p(4.88,lo,base+.20),p(4.88,hi,base+.20),p(4.88,hi,base+.65),p(4.88,lo,base+.65)],concrete,toward)
    protected=json.loads((here/'protected-walks.json').read_text())['ways']
    lines=[np.array(q['en']) for q in protected]
    ends=np.concatenate([q[:-1] for q in lines]);vectors=np.concatenate([np.diff(q,axis=0) for q in lines])
    lens2=np.einsum('ij,ij->i',vectors,vectors)
    def road_distance(s,v):
        delta=en(s,v)-ends
        fraction=np.clip(np.einsum('ij,ij->i',delta,vectors)/np.maximum(lens2,.000001),0,1)
        return float(np.linalg.norm(delta-fraction[:,None]*vectors,axis=1).min())
    def roof(s,v):
        land=floor(s,v)
        along=np.clip((s-12.)/39.,0.,1.);along=along*along*(3.-2.*along)
        cross=np.clip((abs(v)-10.5)/7.2,0,1)
        crown=base+7.65-.033*abs(v)-.08*np.maximum(s-7.,0)
        r=np.clip((road_distance(s,v)-4.65)/5.30,0.,1.)
        return land+.018+r*r*(3.-2.*r)*(1.-along)*(1.-cross)*max(0.,crown-land)
    spans=np.array([5.,7.8,10.7,14.,18.,22.,27.,32.,38.,44.,51.]);across=np.array([-17.7,-15.4,-12.4,-10.5,-8.,-5.,-2.,0.,2.,5.,8.,10.5,12.4,15.4,17.7])
    band_s=np.unique(np.r_[spans,np.arange(5.,51.01,.85)])
    band_v=np.unique(np.r_[across,np.arange(-17.7,17.71,.85)])
    min_kept=float('inf')
    for a,b in zip(band_s,band_s[1:]):
        for l,r in zip(band_v,band_v[1:]):
            dist=road_distance((a+b)/2,(l+r)/2)
            # The half-diagonal is less than 0.65 m. Keep the full width of the existing lane open.
            if dist<4.05:continue
            min_kept=min(min_kept,dist)
            pnt=[p(s,v,roof(s,v)) for s,v in [(a,l),(b,l),(b,r),(a,r)]]
            # Only shallow ground carries turf. Steeper cuts beside the preserved paths
            # expose dressed rock and ballast with continuous world-scale UVs across faces.
            xyz=np.asarray(pnt)
            surface_normal=np.cross(xyz[1]-xyz[0],xyz[2]-xyz[0])
            surface_normal/=max(.000001,np.linalg.norm(surface_normal))
            if surface_normal[2]<0:surface_normal=-surface_normal
            if surface_normal[2]<.72:
                material=rock
                along=right if abs(surface_normal[:2]@tangent)>abs(surface_normal[:2]@right) else tangent
                uv=[(float(q[:2]@along)/2.4,float(q[2])/2.4) for q in xyz]
            else:
                material=gravel if surface_normal[2]<.87 or abs((l+r)*.5)>15.2 else grass
                uv=[(float(q[0])/2.2,float(q[1])/2.2) for q in xyz]
            orient(bank,pnt,material,uv,surface_normal)
    for l,r in zip(across,across[1:]):
        if min(abs(l),abs(r))>=12.4:
            panel(bank,[p(5,l,floor(5,l)-.15),p(5,r,floor(5,r)-.15),p(5,r,roof(5,r)),p(5,l,roof(5,l))],rock,toward)
        elif max(abs(l),abs(r))>10.5:
            panel(face,[p(5,l,base+.60),p(5,r,base+.60),p(5,r,roof(5,r)),p(5,l,roof(5,l))],concrete,toward)
        else:
            panel(face,[p(5,l,base+6.5),p(5,r,base+6.5),p(5,r,roof(5,r)),p(5,l,roof(5,l))],concrete,toward)
    # A shaded inner face belongs to the rail bore, 5 m past the front reveal.
    panel(face,[p(10.2,-10.5,base+.45),p(10.2,10.5,base+.45),p(10.2,10.5,base+6.60),p(10.2,-10.5,base+6.60)],rock,toward)
    for v in [-9.,-4.5,0.,4.5,9.]:
        pnt=[p(s,v,base+z) for s,z in [(5.02,6.51),(10.2,6.51),(10.2,6.65),(5.02,6.65)]]
        panel(metal,pnt,steel,(*right,0))
    group.save(out)
    ctl['front_sections_enu']=[{'v':float(v),'toe':p(4.94,v,floor(4.94,v)),'bearing':p(4.94,v,base+.2)} for v in across if abs(v)<=12.4]
    ctl['approach_ground_enu']=[p(s,-15.1,floor(s,-15.1)) for s in [-14.,-10.,-7.,-4.,-1.,1.8,3.85]]
    ctl['protected_ways']=[q['way'] for q in protected]
    ctl['minimum_kept_face_center_to_public_centerline_m']=min_kept
    ctl['alignment_limit']='The plan and the original decks constrain this portal. The width of the vegetated shoulders and the stone finish are gameplay fits.'
    (out/'portal-sections.json').write_text(json.dumps(ctl,indent=1,ensure_ascii=False)+'\n')
if __name__=='__main__':build(Path(sys.argv[sys.argv.index('--')+1]).resolve())
