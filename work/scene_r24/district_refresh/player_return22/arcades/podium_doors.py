"""Player-facing window sections for the existing Guoco passage and four measured arcade bays."""
from math import ceil,pi,cos,sin
from pathlib import Path
import sys,json,re
import bpy
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'rooms'))
from build_rooms import Region,SCENE,G,coordinates,face_extents,delete_faces,box,read,UVSurface

class Frame:
    def __init__(self,a,b,outside_right=True):
        self.a=np.array(a);b=np.array(b);self.t=(b-self.a)/np.linalg.norm(b-self.a)
        self.n=np.array([self.t[1],-self.t[0]])*(1 if outside_right else -1)
        self.length=np.linalg.norm(b-self.a)
    def point(self,s,v,h):
        x,y=self.a+self.t*s+self.n*v
        return [float(x),float(y),float(h)]
    def local(self,pts):
        delta=pts[:,:2]-self.a
        return np.column_stack((delta@self.t,delta@self.n,pts[:,2]))
    def solid(self,m,s0,s1,v0,v1,z0,z1,mat):
        box(m,self.point,s0,s1,v0,v1,z0,z1,mat)

def materials(scope):
    base='chongqing_district_'
    rocks=scope.mossy_wall('grey mineral plinth',(.69,.64,.56))
    stone=scope.pbr('honed flagstone',(.80,.76,.67),base+'stone_floor_diff_2k.jpg',base+'stone_floor_nor_gl_2k.jpg',base+'stone_floor_rough_2k.png',tint=(.86,.84,.77))
    steel=scope.finish('brushed metal edge',(.65,.64,.61),'district_500/acceptance_textures/repair-workshop-steel-albedo.jpg',.12,metal=.65,rough=.36)
    bronze=scope.finish('anodised bronze extrusion',(.35,.29,.17),'district_500/acceptance_textures/repair-workshop-steel-albedo.jpg',.12,metal=.67,rough=.43)
    scope.tints[bronze.name]=(.64,.44,.23)
    black=scope.finish('mullion gasket and drainage reveal',(.052,.062,.063),metal=.16,rough=.64)
    tile=scope.pbr('brown weathered sill tile',(.74,.60,.48),base+'brick_wall_08_diff_2k.jpg',base+'brick_wall_08_nor_gl_2k.jpg',base+'brick_wall_08_rough_2k.png',tint=(.69,.54,.43))
    ceiling=scope.finish('board formed soffit',(.66,.63,.57),'concrete_wall_006_diff_2k.jpg',.19)
    glass=[]
    for i,tone in enumerate([(.83,.91,.92),(.73,.84,.88),(.94,.93,.83)]):
        gl=scope.finish('coated architectural glass '+str(i),tone,'district_500/return22_textures/patinated-glass.jpg',.23,metal=.37,rough=.28)
        scope.tints[gl.name]=tone;g=gl.node_tree.nodes.get('Principled BSDF')
        gl.diffuse_color=(*tone,1);g.inputs['Coat Weight'].default_value=.70
        scope.map_pbr(gl, 'district_500/return22_textures/glass-normal.png',
                      'district_500/return22_textures/glass-roughness.png', normal_strength=.20,specular=.55)
        glass.append(gl)
    return rocks,stone,steel,bronze,black,tile,ceiling,glass
def panel(mesh,f,s0,s1,v,z0,z1,mat):
    q=[f.point(s0,v,z0),f.point(s1,v,z0),f.point(s1,v,z1),f.point(s0,v,z1)]
    # Both masks are opaque, physically recessed glass sheets. Orient towards the street.
    tex=[(0,0),(1,0),(1,1),(0,1)]
    n=np.cross(np.subtract(q[1],q[0]),np.subtract(q[2],q[0]))
    if n[:2]@f.n<0:q.reverse();tex.reverse()
    mesh.face(q,mat,tex)
def podium(scope,m):
    rock,stone,steel,bronze,black,tile,ceilmat,glass=m
    plan=read(G/'guoco-frontages.json')['podium'];h=plan['soffit_game_m']
    name='COL_Guoco_PodiumPublicPassage';dec='Guoco_PodiumScreenAndGalleries'
    scope.retired.extend([name,dec])
    body=scope.mesh(name);trim=scope.mesh(dec,UVSurface)
    for x0,x1,rise in [(169.,188.,.60),(197.,211.,.22)]:
        ring=[[x0,-83.],[x1,-83.],[x1,-67.],[x0,-67.]]
        # Same registered storey and roof; inset the continuous backing to create real 26cm reveals.
        top=h+3.2+rise;bottom=min(scope.floor(*p) for p in ring)-.30
        inner=[[x0+.28,-82.72],[x1-.28,-82.72],[x1-.28,-67.28],[x0+.28,-67.28]]
        body.solid([(*p,bottom) for p in inner],[(*p,top) for p in inner],ceilmat)
        for edge,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
            f=Frame(a,b);count=ceil(f.length/2.4)
            for i in range(count):
                s0,s1=f.length*i/count,f.length*(i+1)/count
                foot= min(scope.floor(*f.point(s,0,0)[:2]) for s in (s0,s1))-.25
                g=h-2.26
                f.solid(body,s0,s1,-.32,.015,min(foot,g-.25),g-.05,rock)
                for z in (g,h+.14):
                    f.solid(body,s0,s0+.21,-.31,.028,z-.06,z+2.04,stone)
                    f.solid(body,s1-.10,s1,-.31,.028,z-.06,z+2.04,stone)
                    f.solid(body,s0,s1,-.30,.03,z-.09,z+.07,stone)
                    f.solid(body,s0,s1,-.31,.038,z+1.88,z+2.38,rock)
                    f.solid(trim,s0+.20,s1-.09,-.265,-.145,z+.07,z+1.88,black)
                    for k in range(3):
                        p=s0+.235+(s1-s0-.36)*k/3; q=s0+.235+(s1-s0-.36)*(k+1)/3
                        panel(trim,f,p+.019,q-.018,-.125,z+.12,z+1.82,glass[(i+k+edge)%len(glass)])
                        f.solid(trim,p-.023,p+.020,-.15,-.08,z+.08,z+1.87,bronze)
                    f.solid(trim,s0+.17,s1-.064,-.24,.115,z+.019,z+.088,bronze)
                f.solid(body,s0,s1,-.30,.02,h+2.10,top,rock)
                f.solid(trim,s0,s1,-.31,.09,top,top+.11,bronze)
                # Keep the two floors' grade joints distinct even where the public street slopes.
                f.solid(trim,s0+.018,s1-.018,-.03,.044,g-.49,g-.456,steel)
    # The link has an independent ceiling and two floor/roof slabs. All projections stay above the original walking clearance.
    ring=plan['span_east_north']
    for z,thick,finish in [(h,.46,stone),(h+2.67,.24,bronze)]:
        body.solid([(*p,z) for p in ring],[(*p,z+thick) for p in ring],finish)
    for a,b in [(ring[0],ring[1]),(ring[2],ring[3])]:
        f=Frame(a,b);count=9
        for i in range(count):
            l0,r0=f.length*i/count,f.length*(i+1)/count
            f.solid(trim,l0,l0+.102,-.15,.065,h+.43,h+2.70,bronze)
            panel(trim,f,l0+.109,r0-.016,-.093,h+.53,h+2.57,glass[i%3])
            for z in (h+.48,h+2.57):f.solid(trim,l0,r0,-.15,.052,z,z+.075,bronze)
            f.solid(trim,l0+.13,r0-.045,-.112,-.089,h+1.30,h+1.33,steel)
    for x in (188.42,190.23,192.08,193.96,195.83):
        f=Frame([x,-77.74],[x,-68.06])
        f.solid(trim,0,f.length,-.055,.061,h-.035,h+.02,bronze)
    return {'podium_soffit_m':h,'window_reveal_m':.125,'bridge_bays_per_side':9,'recorded_game_approach':'Original ground_walks between_towers and registered lower and upper public streets.'}

def arcade(scope,m):
    rock,stone,steel,bronze,black,tile,ceilmat,glass=m
    info=read(G/'zhongxing-arcade10.json');f=Frame(*info['pillar_caps_en'],outside_right=False)
    donor=SCENE/'district_refresh/street_groups/zhongxing_arcade10/zhongxing-arcade10.blend'
    bays=[(.82,4.42),(5.17,9.35),(10.15,14.27),(15.05,20.53)]
    d=-3.47
    def floor(s,v):return scope.floor(*f.point(s,v,0)[:2])
    # Use the retained existing slab beneath all four thresholds. The street itself keeps its longitudinal grade.

    removed={}
    for name in ('Zhongxing10_ContinuousUpperWindowAndTransoms','COL_Zhongxing10_RecessedThresholds'):
        ob=scope.donor(donor,name)
        loc=f.local(coordinates(ob));lo,hi=face_extents(ob,loc)
        mask=np.zeros(len(lo),dtype=bool)
        for i,(l,r) in enumerate(bays):
            # Remove the old door/sidelight and the overdoor panels. The full-width backing wall,
            # both registered curb-side pillars, stop shelter, lamps and continuous upper windows remain.
            mask|=(lo[:,0]>l-.012)&(hi[:,0]<r+.30)&(lo[:,1]>d-.345)&(hi[:,1]<d+.275)
        removed[name]=delete_faces(ob,mask)
        assert removed[name]>80,(name,removed[name])
        scope.borrowed[name]={mat.name:re.sub(r'\.\d{3}$','',mat.name) for mat in ob.data.materials if mat}
    reveal=scope.mesh('COL_Player21_RecessedBayJambs')
    skins=scope.mesh('Player21_FourAlignedGlazedScreens',UVSurface)
    rails=scope.mesh('Player21_SashReturnsAndHandles')
    thresholds=scope.mesh('COL_Player21_TaperedStoneLandings')
    rows=[]
    for idx,(l,r) in enumerate(bays):
        door=l+(1.18 if idx%2 else .84);end=door+(1.63 if idx%2 else 1.49)
        # Each set of leaves and its common sill share one level datum. Rise is taken in the depth of the apron.
        h=max(floor(s,d+.52) for s in (door,end))+.087
        axis=d+.18
        soffit=lambda s:53.16+.063*s
        for a,b in [(l,l+.18),(r-.12,r+.12)]:
            f.solid(reveal,a,b,d-.32,d+.36,h-.39,min(soffit(a),soffit(b))-.035,tile)
        for s in (door-.075,end-.005):
            f.solid(reveal,s,s+.082,axis-.18,axis+.066,h-.02,h+2.37,stone)
        f.solid(rails,door-.09,end+.09,axis-.17,axis+.071,h+2.29,h+2.40,steel)
        f.solid(rails,door-.082,end+.087,axis-.18,axis+.05,h+.006,h+.039,steel)
        for a,b in [(door+.015,(door+end)*.5-.012),((door+end)*.5+.012,end-.015)]:
            f.solid(rails,a,b,axis-.105,axis-.084,h+.042,h+2.285,black)
            panel(skins,f,a+.038,b-.038,axis-.079,h+.127,h+2.225,glass[(idx+1)%3])
            for u in [a,b-.041]:f.solid(rails,u,u+.041,axis-.088,axis-.030,h+.037,h+2.29,steel)
            for z0,z1 in [(.04,.124),(2.225,2.288)]:f.solid(rails,a,b,axis-.089,axis-.028,h+z0,h+z1,steel)
        for x in [(door+end)*.5-.105,(door+end)*.5+.105]:
            for z in (.90,1.24):f.solid(rails,x-.018,x+.018,axis-.075,axis+.066,h+z-.02,h+z+.02,bronze)
            ring=[f.point(x+.019*cos(2*pi*k/12),axis+.081+.019*sin(2*pi*k/12),h+.884) for k in range(12)]
            rails.solid(ring,[(a,b,c+.368) for a,b,c in ring],bronze)
        for a,b in [(l+.18,door-.077),(end+.076,r-.12)]:
            if b-a<.11:continue
            sill=.65 if idx%2 else .52
            f.solid(reveal,a,b,d-.29,axis+.008,h-.32,h+sill,tile)
            f.solid(rails,a-.012,b+.012,axis-.15,axis+.072,h+sill-.015,h+sill+.055,stone)
            for k in (0,1):
                u=a+(b-a)*k/2;v=a+(b-a)*(k+1)/2
                panel(skins,f,u+.028,v-.026,axis-.097,h+sill+.055,h+2.29,glass[(idx+k)%3])
                f.solid(rails,u-.022,u+.024,axis-.15,axis-.038,h+sill+.029,h+2.29,steel)
            f.solid(rails,a,b,axis-.12,axis-.046,h+1.72,h+1.766,steel)
        f.solid(rails,l+.16,r-.10,axis-.19,axis+.035,h+2.40,h+2.485,bronze)
        transom_top=min(soffit(l),soffit(r))-.21
        for i in range(4):
            a=l+.18+(r-l-.30)*i/4;b=l+.18+(r-l-.30)*(i+1)/4
            panel(skins,f,a+.024,b-.025,axis-.115,h+2.49,transom_top,glass[(idx+i+2)%3])
            f.solid(rails,a-.018,a+.020,axis-.151,axis-.037,h+2.48,transom_top+.014,bronze)
        for i in range(8):
            a=door-.12+(end-door+.24)*i/8;b=door-.12+(end-door+.24)*(i+1)/8
            quad=[(a,axis-.20),(b,axis-.20),(b,axis+.89),(a,axis+.89)]
            upper=[f.point(s,v,h if v<axis else floor(s,v)+.089) for s,v in quad]
            thresholds.solid([(x,y,z-.12) for x,y,z in upper],upper,stone)
        rows.append(dict(bay=idx,jamb_to_jamb_m=end-door,common_threshold_m=h,glazing_recess_m=.145,
                          upper_frame_above_threshold_m=2.40,sidewalk_m=floor((door+end)/2,axis+.89)+.08))
    # In the parent renderer the second and third visible door rays strike the exterior
    # of the existing Huihuigou podium first. Keep its outline, roof and other streets intact.
    sys.path.insert(0,str(here.parent/'public_edges'))
    from recess import subtract_faces
    tower=scope.donor(SCENE/'district_refresh/street_groups/zhongxing/collectibles/collectibles-market.blend','Huihuigou_Registered_Tower_Outlines')
    bpy.context.view_layer.update()
    class Plane:
        height=0.
        def local(self,e,n):
            delta=np.array([e,n])-f.a
            return delta@f.t,delta@f.n
    removed_front={}
    for idx in (2,3):
        l,r=bays[idx];h=rows[idx]['common_threshold_m']
        cuts=subtract_faces(tower,Plane(),np.array([l+.10,-4.23,h-.23]),np.array([r-.045,-1.82,53.16+.063*l-.145]))
        assert cuts,(idx,'no overlap cut in original market tower face')
        removed_front[str(idx)]=cuts
    scope.borrowed[tower.name]={mat.name:re.sub(r'\.\d{3}$','',mat.name) for mat in tower.data.materials if mat}
    return {'four_bays':rows,'removed_old_pieces':removed,'tower_facing_cut':removed_front,'site_control':'Prior surveyed 10 arcade pillars. The room use remains undetermined.'}

if __name__=='__main__':
    out=Path(sys.argv[sys.argv.index('--')+1])
    outer=SCENE/'district_500/outer_district.blend'
    arcade_source=SCENE/'district_refresh/street_groups/zhongxing_arcade10/zhongxing-arcade10.blend'
    # Load only the current supporting tiles under the two frontages.
    for file,tiles in [(outer,['08_03','09_03','09_08']), (arcade_source,['09_07','09_08'])]:
        with bpy.data.libraries.load(str(file)) as (lib,selected):
            selected.objects=[n for n in lib.objects if n in ['COL_Outer500_Surface_'+k for k in tiles]]
        for tile in selected.objects:
            original=bpy.data.objects.get(tile.name.rsplit('.',1)[0])
            if original and original!=tile:bpy.data.objects.remove(original,do_unlink=True)
            tile.name=tile.name.split('.')[0]
            bpy.context.collection.objects.link(tile)
    bpy.context.view_layer.update()
    scope=Region('glazed-fronts');m=materials(scope)
    result={'20':podium(scope,m),'21':arcade(scope,m)}
    scope.save(out);(out/'front-register.json').write_text(json.dumps(result,indent=2)+'\n')
