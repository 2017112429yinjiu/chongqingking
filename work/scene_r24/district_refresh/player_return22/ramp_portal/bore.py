"""Tie both measured ramp decks through the bore along the continuous 1256840006 centreline."""
from pathlib import Path
import json,sys,math,os
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'rooms'))
from build_rooms import Region,SCENE,G,UVSurface,coordinates
sys.path.insert(0,str(here.parent/'north_lane'))
from connect_yards import orient

def save_linked_source(path):
    # The authored file is installed beside the other player-return Blender sources.
    # Linked donor images remain relative to their own library when the checkout moves.
    for library in bpy.data.libraries:
        if library.parent is None:
            resolved = bpy.path.abspath(library.filepath)
            library.filepath = '//' + Path(os.path.relpath(resolved, here.parent)).as_posix()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True, relative_remap=False)


def build(out):
    w=json.loads((here/'connected-ways.json').read_text())['ways']
    line=np.array(w['1256840006']['en'][::-1]);length=np.linalg.norm(np.diff(line,axis=0),axis=1);at=np.r_[0,length.cumsum()]
    tang=np.diff(line,axis=0)/length[:,None]
    side=np.c_[-tang[:,1],tang[:,0]]
    half=(side[:-1]+side[1:]);half/=np.einsum('ij,ij->i',half,side[1:])[:,None]
    miter=np.vstack((side[0],half,side[-1]))
    ramps=json.loads((G/'bridge-park.json').read_text())['modeled_vehicle_ramps']
    west=ramps['1256839997'][0];east=ramps['1324001438'][-1]
    assert np.linalg.norm(line[0]-west['east_north'])<.02 and np.linalg.norm(line[-1]-east['east_north'])<.02
    live_east=json.loads((G/'raijiapo-east-bend.json').read_text())['road_sections_enu_m']['1256840006']
    zw=west['road_game_m'];ze=live_east[0][2]
    seam=at[-1]-12.70
    # Fitted relative grades between the two retained game routes. OSM supplies plan and connectivity.
    # These streets cross the eastern bore on their original drivable levels. The samples
    # at s=228..247 are from the assembled core, including the low southern road shoulder.
    grade_s=[0.,8.,36.,92.,123.,160.,195.,219.,225.,231.,237.,242.,246.,249.,seam-4.,seam,at[-1]]
    grade_h=[zw,zw-.17,zw-2.70,6.22,4.35,3.53,3.12,2.42,2.10,1.80,1.55,1.35,1.26,1.93,ze-.92,ze,ze]
    # The local passenger-vehicle section fits below the retained pavement. Keep the
    # clearance of the original portals; the two lower shoulders use the same lining.
    clearance_s=[0.,213.,226.,237.,247.,260.,seam,at[-1]]
    crown_scale=[1.,1.,.81,.72,.70,.84,1.,1.]
    def at3(s,v,dz):
        i=np.clip(np.searchsorted(at,s,side='right')-1,0,len(length)-1);f=(s-at[i])/length[i]
        width=float(np.interp(s,[seam-15.,seam],[1.,.617]))
        en=line[i]+f*(line[i+1]-line[i])+v*width*((1-f)*miter[i]+f*miter[i+1])
        if dz>.14:
            dz=.14+(dz-.14)*float(np.interp(s,clearance_s,crown_scale))
        return (*en,float(np.interp(s,grade_s,grade_h))+dz)
    profile=json.loads((here/'parent-grade.json').read_text());valid=[q for q in profile if q['surface_z'] is not None]
    def parent(s):return float(np.interp(s,[q['s'] for q in valid],[q['surface_z'] for q in valid]))
    reg=Region('rayjiapo-tunnel')
    surf=reg.mesh('COL_Player16_TunnelCarriageway',UVSurface);shell=reg.mesh('COL_Player16_LinedTunnelWalls',UVSurface);trim=reg.mesh('Player16_PortalRibsAndDrain',UVSurface)
    emb=reg.mesh('COL_Player16_GroundedPortalAbutments',UVSurface)
    def pbr(label,root,color):
        prefix='chongqing_district_'+root
        return reg.pbr(label,color,prefix+'_diff_2k.jpg',prefix+'_nor_gl_2k.jpg',prefix+'_rough_2k.png',ambient=.16)
    concrete=pbr('weathered formed lining','concrete_wall_006',(.67,.67,.63));stone=reg.mossy_wall('grounded coursed abutment',(.62,.64,.57))
    asphalt=reg.finish('granular roadway',(.57,.56,.52),'chongqing_district_asphalt_02_diff_1k.jpg',.09,rough=.91)
    white=reg.finish('worn carriageway edge paint',(.77,.75,.63),'chongqing_district_plastered_wall_04_diff_1k.jpg',.11)
    iron=reg.finish('galvanised channels and fascia bolts',(.49,.53,.53),'district_500/acceptance_textures/repair-workshop-steel-albedo.jpg',.11,metal=.49,rough=.46)
    sts=np.unique(np.r_[np.arange(0,seam,1.7),at,grade_s,3.6,4.05,seam]);sts=sts[sts<=seam]
    def quad(obj,a,b,v0,h0,v1,h1,mat,normal):
        pts=[at3(a,v0,h0),at3(b,v0,h0),at3(b,v1,h1),at3(a,v1,h1)];d=math.hypot(v1-v0,h1-h0)
        orient(obj,pts,mat,[(a/2,0),(b/2,0),(b/2,d/2),(a/2,d/2)],normal)
    def cover(s):return s>=3.6
    for a,b in zip(sts,sts[1:]):
        if b-a<.0001:continue
        mid=(a+b)/2;hi=cover(mid)
        # Finish each live bridge at its own measured cross-section; the bore retains a 5.75 m clear road.
        quad(surf,a,b,-3.10,0,3.10,0,asphalt,(0,0,1))
        for sign in (-1,1):
            i=np.clip(np.searchsorted(at,mid)-1,0,len(side)-1)
            inside=tuple(-sign*side[i])+ (0.,)
            for l,h,r,j,mat in [(2.89,.003,2.97,.003,white),(3.,.015,3.09,.14,concrete),(3.09,.14,3.43,.14,concrete)]:
                quad(trim,a,b,sign*l,h,sign*r,j,mat,(0,0,1))
            if hi:
                for l,h,r,j in [(3.39,.12,3.39,3.64),(3.39,3.64,2.55,4.62),(2.55,4.62,1.14,4.98),(1.14,4.98,0,5.04)]:
                    normal=inside if h<3.65 else (0,0,-1)
                    quad(shell,a,b,sign*l,h,sign*r,j,concrete,normal)
                quad(shell,a,b,sign*3.79,-.24,sign*3.79,4.01,concrete,tuple(-k for k in inside))
                quad(shell,a,b,sign*3.79,4.01,sign*2.6,5.03,concrete,(0,0,1))
                quad(shell,a,b,sign*2.6,5.03,0,5.48,concrete,(0,0,1))
                if int(mid/1.7)%4==0:
                    quad(trim,a,min(a+.06,b),sign*3.375,.15,sign*3.375,3.6,iron,inside)
            if (mid<27 or mid>at[-1]-51) and parent(mid)<at3(mid,0,0)[2]-.5:
                low=[parent(s)-at3(s,0,0)[2]-.22 for s in (a,b)]
                pts=[at3(a,sign*3.57,low[0]),at3(b,sign*3.57,low[1]),at3(b,sign*3.57,-.10),at3(a,sign*3.57,-.10)]
                orient(emb,pts,stone,[(a/2,low[0]/2),(b/2,low[1]/2),(b/2,0),(a/2,0)],tuple(-k for k in inside))
                quad(emb,a,b,sign*3.57,-.10,sign*3.09,-.02,concrete,(0,0,1))
    # The registered player's eye is on the hillside beside the western mouth.
    # Face the exposed lining there with shallow courses, capping and actual panel joints.
    cladding=reg.mesh('Player16_WestPortalCoursedFacesAndCap',UVSurface)
    prefix='district_500/acceptance_textures/'
    face_stone=reg.pbr('weathered buff aggregate portal facing',(.85,.84,.79),prefix+'washed-stone-buff-albedo.jpg',
        prefix+'washed-stone-normal.jpg',prefix+'washed-stone-rough.jpg',ambient=.36,normal_strength=.64)
    pale=reg.pbr('washed grey portal coping',(.85,.84,.79),'chongqing_district_stone_floor_diff_2k.jpg',
        'chongqing_district_stone_floor_nor_gl_2k.jpg','chongqing_district_stone_floor_rough_2k.png',ambient=.27,normal_strength=.56)
    for sign in [-1,1]:
        for row in range(7):
            h=.055+row*.558
            start=3.60-(row%2)*.69
            for index in range(26):
                a=max(3.60,start+index*1.38)+.010
                b=min(35.,start+(index+1)*1.38)-.010
                if b<=a:continue
                proj=3.81+.011*((row*5+index*7)%4)
                pts=[at3(a,sign*proj,h),at3(b,sign*proj,h),at3(b,sign*proj,h+.532),at3(a,sign*proj,h+.532)]
                normal=(*list(sign*side[min(np.searchsorted(at,(a+b)*.5),len(side)-1)]),0.)
                u=index*.57+(row%3)*.31;v=row*.34+index*.19
                orient(cladding,pts,face_stone,[(u,v),(u+(b-a)/1.6,v),(u+(b-a)/1.6,v+.34),(u,v+.34)],normal)
                strip=[pts[3],pts[2],at3(b,sign*3.788,h+.542),at3(a,sign*3.788,h+.542)]
                orient(cladding,strip,pale,[(a,0),(b,0),(b,.10),(a,.10)],(0,0,1))
        for a,b in zip(np.linspace(3.60,35.,32)[:-1],np.linspace(3.60,35.,32)[1:]):
            outside=(*list(sign*side[min(np.searchsorted(at,(a+b)*.5),len(side)-1)]),0.)
            quad(cladding,a+.006,b-.006,sign*3.875,3.93,sign*3.875,4.085,pale,outside)
            quad(cladding,a+.006,b-.006,sign*3.875,4.085,sign*3.72,4.11,pale,(0,0,1))
    for s,j in [(3.6,1)]:
        inner=[(-3.39,.09),(-3.39,3.64),(-2.55,4.62),(-1.14,4.98),(0,5.04),(1.14,4.98),(2.55,4.62),(3.39,3.64),(3.39,.09)]
        outer=[(-3.88,.09),(-3.88,3.99),(-2.80,5.03),(-1.30,5.42),(0,5.53),(1.3,5.42),(2.80,5.03),(3.88,3.99),(3.88,.09)]
        d=np.array(at3(s,0,0))-np.array(at3(s+j*.05,0,0))
        for k in range(len(inner)-1):
            pts=[at3(s,*p) for p in [inner[k],inner[k+1],outer[k+1],outer[k]]]
            orient(shell,pts,concrete,[inner[k],inner[k+1],outer[k+1],outer[k]],d)
    # The existing east arch and its riding surface continue to serve the same portal.
    # Only the dark backdrop at the mouth used by the previous short demonstration is removed.
    reg.retired.append('EastPortal_Recess_1256840006')
    sys.path.insert(0,str(here.parent/'public_edges'))
    from recess import subtract_faces
    tile='COL_Outer500_Surface_01_03'
    ob=reg.donor(SCENE/'district_refresh/street_groups/nanqu_04_06_51/nanqu-04-06-51.blend',tile)
    reg.borrowed[tile]=json.loads((G/'nanqu-04-06-51.json').read_text())['borrowed_materials'][tile]
    class BoreFrame:
        height=0.
        def local(self,x,y):
            en=np.array([x,y])-line[0]
            return float(en@tang[0]),float(en@side[0])
    cuts=subtract_faces(ob,BoreFrame(),np.array([3.62,-3.43,9.4]),np.array([23.60,3.43,17.95]),vertical_only=False)
    assert cuts,'the original road threshold rises through the registered bore'
    retained='COL_Nanqu_HillsideRetaining'
    wall=reg.donor(SCENE/'district_refresh/street_groups/nanqu_04_06_51/nanqu-04-06-51.blend',retained)
    reg.preserve_finishes(wall)
    masonry=subtract_faces(wall,BoreFrame(),np.array([4.0,-3.41,11.6]),np.array([21.2,3.41,18.1]),vertical_only=False)
    assert masonry
    # Local aperture where the eastern game ramp emerges above the older outer ground.
    tile_east='COL_Outer500_Surface_04_02'
    soil=reg.donor(SCENE/'district_500/outer_district.blend',tile_east)
    class EasternMouth:
        height=0.
        def local(self,x,y):return -y,x+39.
    surface=BVHTree.FromPolygons(coordinates(soil).tolist(),[p.vertices[:] for p in soil.data.polygons])
    deposited=reg.mesh('COL_Player16_EastPortalShoulders',UVSurface)
    turf=reg.pbr('planting soil over east portal shoulders',(.64,.68,.59),'chongqing_district_leaf_scattered_gravel_diff_2k.jpg','chongqing_district_leaf_scattered_gravel_nor_gl_2k.jpg','chongqing_district_leaf_scattered_gravel_rough_2k.png',ambient=.14)
    def bank(en,h):
        hit=surface.ray_cast(Vector((*en,90)),Vector((0,0,-1)),160)[0]
        return float(hit.z) if hit else h
    # Continue the overburden across the old 200 m mesh boundary. Its east
    # portal ends at the retained arch; the road through the arch stays open.
    for ra,rb in zip(np.linspace(100.,125.3,35)[:-1],np.linspace(100.,125.3,35)[1:]):
        for va,vb in [(-10.8,-7.),(-7.,-3.88),(-3.88,0.),(0.,3.88),(3.88,7.),(7.,10.8)]:
            xyz=[]
            for v,north in [(va,-ra),(vb,-ra),(vb,-rb),(va,-rb)]:
                candidates=[i for i in range(len(line)-1) if line[i,0]>-55. and line[i,1]>=north>=line[i+1,1]]
                if not candidates:break
                i=candidates[-1];t=(north-line[i,1])/(line[i+1,1]-line[i,1])
                ss=at[i]+t*length[i];e=float(line[i,0]*(1-t)+line[i+1,0]*t)+v
                land=bank((e,north),parent(ss));top=at3(ss,0,5.56)[2]
                lateral=np.clip((abs(v)-3.88)/(10.8-3.88),0,1)
                beyond_core=float(np.clip((-north-100.)/8.,0.,1.))
                blend=(1.-lateral*lateral*(3.-2.*lateral))*beyond_core*beyond_core*(3.-2.*beyond_core)
                xyz.append((e,north,land+blend*(max(land,top)-land)+.001))
            if len(xyz)==4:orient(deposited,xyz,turf,[(q[0]/2.1,q[1]/2.1) for q in xyz],(0,0,1))
    east_cuts=subtract_faces(soil,EasternMouth(),np.array([99.97,-3.56,2.4]),np.array([118.,3.56,11.0]),vertical_only=False)
    assert east_cuts
    reg.save(out)
    save_linked_source(out/"acceptance-rayjiapo-tunnel.blend")
    (out/'original-cut.json').write_text(json.dumps({tile:cuts,retained:masonry,tile_east:east_cuts},indent=1)+'\n')
    test=[[*west['east_north'],zw]]
    for s in np.arange(1.,seam,3.):test.append(at3(s,0,0))
    test.extend([*q[0],q[2]] for q in live_east[::-1])

    approach=[[*q['east_north'],q['road_game_m']] for q in ramps['1256839997'][:4]][::-1]
    departure=[[*q['east_north'],q['road_game_m']-8.65] for q in ramps['1324001438'][-4:]][::-1]
    (out/'bore-route.json').write_text(json.dumps({'ways':['1256839997','1256840006','1324001438'],'centreline_enu':approach[:-1]+test+departure[1:],'bore_m':at[-1],'portal_clearance_m':5.04,'crossing_clearance_profile_m':[[float(ss),.14+(5.04-.14)*factor] for ss,factor in zip(clearance_s,crown_scale)],'inner_width_m':6.78,'grade_controls_m':list(zip(grade_s,grade_h))},indent=1)+'\n')
if __name__=='__main__':build(Path(sys.argv[sys.argv.index('--')+1]).resolve())
