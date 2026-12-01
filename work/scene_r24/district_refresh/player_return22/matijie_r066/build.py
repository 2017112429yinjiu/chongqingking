"""Build the observed street edges of R066. All elevations and material coordinates are in metres."""
from math import ceil, sin, cos, pi
from pathlib import Path
import json, runpy, sys
import bpy
import numpy as np
from mathutils import Vector
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parents[1]/'street_groups')]
from factory import Mesh
from retaining import build_cut, remove_lane_lamp
from lower_front import cladding, opposite_gable
from roadbed import CONTROLS,Ground,coords,xy,surface,register_player_eyes
ASSETS=HERE.parents[3]/'project/chongqing_godot_v05/assets'
OUT=Path(sys.argv[sys.argv.index('--')+1]).resolve()
OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
ground=Ground(HERE/'parent-ground.json')
textures={};pbr={};tints={}
def finish(label,source,tint,res='2k',rough=.73,arm=False):
    name='R066 '+label
    mat=bpy.data.materials.new(name);mat.diffuse_color=(*tint,1);mat.use_nodes=True
    tree=mat.node_tree; shader=tree.nodes.get('Principled BSDF')
    names=[]
    for kind,extension in [('diff','jpg'),('nor_gl','jpg'),('arm','jpg') if arm else ('rough','png')]:
        file=f'chongqing_district_{source}_{kind}_{res}.{extension}'; names.append('res://assets/'+file)
        img=bpy.data.images.load(str(ASSETS/file),check_existing=True)
        img.filepath='//../../../../project/chongqing_godot_v05/assets/'+file
        image=tree.nodes.new('ShaderNodeTexImage');image.image=img
        if kind=='diff':
            mix=tree.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1.;mix.inputs[2].default_value=(*tint,1)
            tree.links.new(image.outputs['Color'],mix.inputs[1]);tree.links.new(mix.outputs[0],shader.inputs['Base Color'])
        elif kind=='nor_gl':
            img.colorspace_settings.name='Non-Color'
            normal=tree.nodes.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=rough
            tree.links.new(image.outputs['Color'],normal.inputs['Color']);tree.links.new(normal.outputs[0],shader.inputs['Normal'])
        else:
            img.colorspace_settings.name='Non-Color'
            channel=image.outputs['Color']
            if arm:
                split=tree.nodes.new('ShaderNodeSeparateColor');tree.links.new(channel,split.inputs[0]);channel=split.outputs['Green']
            tree.links.new(channel,shader.inputs['Roughness'])
    textures[name]=names[0];pbr[name]=[names[1],names[2],arm,rough,.34];tints[name]=tint
    return mat
asphalt=finish('worn lane','asphalt_02',(.83,.83,.82),'1k')
flags=finish('grey flags','stone_floor',(.83,.85,.83))
stone=finish('light cut stone','concrete_wall_006',(.85,.85,.81))
ashlar=finish('blue grey ashlar','concrete_wall_006',(.71,.75,.76))
weather=finish('damp ashlar','stone_wall_05',(.72,.72,.66))
brick=finish('dark courtyard brick','brick_wall_08',(.61,.64,.65))
redbrick=finish('old red brick','brick_wall_09',(.76,.61,.53),'1k')
render=finish('street plaster','plastered_wall_04',(.82,.80,.74))
tile=finish('stairwell tile','rounded_square_tiled_wall',(.74,.80,.76))
steel=finish('painted iron','rusty_painted_metal',(.34,.36,.36))
oxide=finish('rail oxblood','rusty_painted_metal',(.58,.34,.29))
glaze=finish('shaded glass','concrete_wall_006',(.26,.34,.36),rough=.13)
canvas=finish('weathered blue awning','plastered_wall_04',(.26,.40,.50))
soil=finish('planted ledge','leaf_scattered_gravel',(.69,.73,.60))
ochre=finish('pole safety yellow','concrete_floor_worn_001',(.92,.73,.31))
leaf=finish('scanned broadleaf','island_tree_01_leaves',(.66,.82,.53),rough=.36,arm=True)
objects={}
def obj(name):
    if name not in objects:objects[name]=Mesh(name)
    return objects[name]
def point(n,o,z):return (*xy(n,o),z)
def level(n,o):return ground.h(*xy(n,o))
def west(n):return -coords(n)[1]
def east(n):return coords(n)[2]
def xs(n,o):return xy(n,o(n))[0]
def solid(mesh,n0,n1,l0,r0,l1,r1,z0,z1,mat):
    ring=[(n0,l0),(n0,r0),(n1,r1),(n1,l1)]
    mesh.solid([point(n,o,z0(n,o)) for n,o in ring],[point(n,o,z1(n,o)) for n,o in ring],mat)
def block(mesh,n0,n1,l,r,b,t,mat):
    solid(mesh,n0,n1,l(n0),r(n0),l(n1),r(n1),b,t,mat)
def add(f,v):return lambda n:f(n)+v
def at(z):return lambda n,o:z
def bed(lift):return lambda n,o:level(n,o)+lift
def series(a,b,spacing):
    edges=np.linspace(a,b,max(1,ceil((b-a)/spacing))+1)
    return zip(edges[:-1],edges[1:])
def tube(mesh,a,b,r,mat,sides=8):
    a,b=Vector(a),Vector(b);axis=(b-a).normalized()
    u=axis.cross(Vector((0,0,1)) if abs(axis.z)<.9 else Vector((1,0,0))).normalized()
    v=axis.cross(u);off=[r*(cos(2*pi*i/sides)*u+sin(2*pi*i/sides)*v) for i in range(sides)]
    mesh.solid([a+p for p in off],[b+p for p in off],mat)
road=obj('COL_R066_BentCarriageway')
walk=obj('COL_R066_FlaggedFootway')
surface(road,ground,lambda n:xs(n,west)-.15,lambda n:xs(n,east)+.13,.027,asphalt)
surface(walk,ground,lambda n:xs(n,east)+.055,lambda n:xs(n,east)+1.25,.096,flags)
kerb=obj('COL_R066_KerbAndReturns');grates=obj('R066_DrainSlotsAndJoints')
for a,b in series(140,195,.96):
    block(kerb,a+.009,b-.009,add(east,-.03),add(east,.16),bed(-.045),bed(.108),stone)
for n in [143.5,151.4,159.2,168.5,175.9,184.2,190.6]:
    block(grates,n,n+.72,add(east,-.32),add(east,-.055),bed(.029),bed(.041),steel)
    for k in range(8):
        a=n+.037+k*.085
        block(grates,a,a+.033,add(east,-.303),add(east,-.067),bed(.041),bed(.053),ashlar)
# East street face. Each course has an independent joint line and projects from a backed parapet.
parapet=obj('COL_R066_EastMasonryAndCoping');dress=obj('R066_StaggeredAshlar');rails=obj('R066_RoundRailsAndDownpipes')
edge=add(east,1.17)
for a,b in series(140,195,1.0):
    block(parapet,a,b,edge,add(edge,.33),bed(-.27),bed(.82),weather)
for course in range(3):
    a=140.; k=0
    while a<194.999:
        span=(.55 if k==0 and course%2 else 1.01+.24*(.5+.5*sin(k*4.3+course)))
        b=min(195.,a+span)
        if b-a>.028:
            block(dress,a+.01,b-.01,add(edge,-.031),add(edge,.012),bed(.102+course*.237),bed(.329+course*.237),ashlar if (k+2*course)%7 else stone)
        a=b;k+=1
for a,b in series(140,195,1.26):
    block(parapet,a+.006,b-.006,add(edge,-.067),add(edge,.38),bed(.806),bed(.898),stone)
for a,b in series(140,195,1.72):
    o=edge(a)+.143;p=point(a,o,level(a,o)+.9)
    tube(rails,p,(*p[:2],p[2]+.39),.023,oxide)
    y=edge(b)+.143
    tube(rails,(*p[:2],p[2]+.39),point(b,y,level(b,y)+1.29),.044,oxide)
# The surveyed side lane at 34, and the existing approach at 35, stay open.
westbase=obj('COL_R066_WestRetainingFoot'); fence=obj('R066_CourtyardFenceAndBrick'); ledge=obj('R066_PlantedShelf')
wall=add(west,-.52)
for lower,upper in [(140,160.6),(169.0,181.0),(181.0,194.0)]:
    for a,b in series(lower,upper,.93):
        block(westbase,a,b,add(wall,-.68),wall,bed(-.62),bed(.64),weather)
        block(westbase,a,b,add(wall,-.75),add(wall,.045),bed(.60),bed(.73),stone)
        block(ledge,a,b,add(wall,-2.2),add(wall,-.64),bed(.49),bed(.65),soil)
        if lower>=169:
            block(fence,a,b,add(wall,-.26),add(wall,-.035),bed(.725),bed(1.12),brick)
            if int(a*2)%7==0:
                block(fence,a+.08,a+.37,add(wall,-.045),add(wall,-.015),bed(.80),bed(.90),redbrick)
        foot=1.1 if lower>=169 else .72
        for p in np.linspace(a+.04,b-.07,5):
            o=wall(p)-.13; h=level(p,o)+foot
            tube(fence,point(p,o,h),point(p,o,h+.72),.016,steel,6)
        for dz in [.17,.70]:
            oa,ob=wall(a)-.13,wall(b)-.13
            tube(fence,point(a,oa,level(a,oa)+foot+dz),point(b,ob,level(b,ob)+foot+dz),.024,steel)
# Street-facing rooms and stairwell returns, with real recesses, floor slabs and shadowed reveals.
shell=obj('COL_R066_StreetFacingMasonry'); details=obj('R066_WindowRevealsAndBalconies')
def frontage(a,b,front,side,stories,bays,kind):
    # Positive side is east. The visible facade is cut into individual piers/spandrels.
    z=level((a+b)/2,front((a+b)/2))-.43
    def strip(m,n0,n1,depth0,depth1,z0,z1,mat):
        u,v=sorted((depth0*side,depth1*side))
        block(m,n0,n1,add(front,u),add(front,v),at(z0),at(z1),mat)
    # Embed each pier toe into the actual sloping surface.
    low=min(level(n,front(n)) for n in np.linspace(a,b,10))-.68
    strip(shell,a,b,0,3.0,low,z+.55,weather)
    span=(b-a)/bays
    for story in range(stories):
        h=z+story*2.68; top=h+2.68
        for k in range(bays):
            x=a+k*span;t=x+span
            balcony=kind=='gallery' and k%3!=2 and story>0
            low_sill=h+(.64 if balcony else .93); lintel=h+2.27
            left=x+span*(.13 if balcony else .22);right=t-span*(.13 if balcony else .20)
            skin=tile if kind=='stair' and k==0 else render
            strip(shell,x,left,0,.42,h,top,skin);strip(shell,right,t,0,.42,h,top,skin)
            strip(shell,left,right,0,.42,h,low_sill,skin);strip(shell,left,right,0,.42,lintel,top,skin)
            strip(details,left,right,.23,.29,low_sill,lintel,glaze)
            for p in (left+.025,(left+right)/2,right-.025):
                strip(details,p-.018,p+.018,.17,.225,low_sill,lintel,steel)
            strip(details,left,right,.17,.225,low_sill+.54,low_sill+.58,steel)
            strip(details,left-.05,right+.05,-.12,.32,low_sill-.08,low_sill,stone)
            if balcony:
                strip(details,x+.04,t-.06,-.71,.08,h+.39,h+.52,stone)
                strip(details,x+.04,t-.06,-.68,-.56,h+.50,h+.93,skin)
                for p in np.linspace(x+.12,t-.12,8):
                    strip(details,p-.013,p+.013,-.65,-.62,h+.92,h+1.30,steel)
                strip(details,x+.04,t-.06,-.69,-.60,h+1.28,h+1.315,steel)
            elif (k+story)%3==0:
                for p in np.linspace(left+.06,right-.06,6):strip(details,p-.012,p+.012,-.065,-.035,low_sill,lintel,steel)
                strip(details,left-.11,right+.10,-.39,.10,lintel+.08,lintel+.14,canvas if kind=='stair' else stone)
        strip(details,a,b,-.10,.27,top-.12,top-.035,stone)
    for end in [a,b-.22]:strip(shell,end,end+.22,0,3.05,low,z+stories*2.68,render)
    strip(shell,a,b,-.12,3.12,z+stories*2.68,z+stories*2.68+.18,stone)
    for p in (a+.21,b-.38):
        o=front(p)-side*.125
        tube(rails,point(p,o,level(p,o)-.12),point(p,o,z+stories*2.68-.15),.047,steel)
# Changes in visible setbacks, rooflines and parcels follow the views; backs are cut off at shallow returns.
frontage(174.3,188.2,add(east,2.18),1,5,4,'stair')
frontage(158.0,173.15,add(east,3.1),1,5,5,'gallery')
frontage(142.3,156.65,add(east,3.32),1,5,4,'stair')
frontage(142.,157.5,add(west,-4.67),-1,5,4,'gallery')
frontage(173.0,184.9,add(west,-4.3),-1,4,3,'gallery')
# Two pole axes were intersected independently from three original street eyes.
poles=obj('R066_RegisteredUtilityPoles')
for e,n,r,h,mat in [(-67.7519,173.4845,.145,8.3,stone),(-68.4905,171.1686,.15,7.5,weather)]:
    z=ground.h(e,n)
    tube(poles,(e,n,z-.20),(e,n,z+h),r,mat,12)
    for k in range(8):tube(poles,(e,n,z+k*.18),(e,n,z+(k+1)*.18),r+.006,ochre if k%2 else steel,12)
    tube(rails,(e-.57,n,z+h-.54),(e+.57,n,z+h-.54),.044,steel)
trees=[];crowns=[];stock={}
foliage=runpy.run_path(str(HERE.parents[1]/'street_groups/nanqu_rail_grade/build_landside.py'))
for i,(n,o,scale,height,width) in enumerate([(142.8,-1.88,1.84,7.4,6.1),(147.9,-1.76,1.64,7.8,6.2),(153.3,-1.83,1.72,7.2,6.4),
        (158.9,-1.64,1.96,8.1,6.8),(160.3,-2.13,1.39,6.1,4.8),(173.6,-2.0,1.39,5.9,4.8),(179.9,-2.1,1.48,6.6,5.2),(191.3,-2.0,1.37,6.2,4.9)]):
    e,_=xy(n,wall(n)+o)
    trees.append({'name':f'R066_CourtyardTree_{i:02d}','donor':['Outer500_Plant_022','Outer500_Plant_031','Outer500_Plant_001'][i%3],
                  'enu':[e,n,ground.h(e,n)+.56],'scale':scale,'yaw':(1.83*i)%6.28})
    k=i%2
    if k not in stock:
        seed=6602+k*105
        stock[k]=foliage['canopy']('Matijie leaf sprays '+str(k),foliage['lower_lobes'](seed),seed,leaf,
                                   spread=1.10,leaf_size=(.047,.071),density=55)
    crown=bpy.data.objects.new('R066_LeafCrown_%02d'%i,stock[k])
    crown.location=(e,n,ground.h(e,n)+.58);crown.rotation_euler.z=i*1.83;crown.scale=(width,width*.94,height)
    bpy.context.collection.objects.link(crown);crowns.append(crown)
# Recessed openings and services visible above the east parapet; open grille geometry casts its own shadows.
services=obj('R066_ExternalServicesAndAwning')
for n,front,dh in [(185.2,add(east,2.18),2.1),(180.1,add(east,2.18),4.8),(169.0,add(east,3.1),2.25),(151.7,add(east,3.32),3.35)]:
    o=front(n)
    h=level(n,o)+dh
    block(services,n-.39,n+.39,add(front,-.42),add(front,-.04),at(h),at(h+.50),stone)
    block(services,n-.34,n+.34,add(front,-.43),add(front,-.42),at(h+.055),at(h+.45),glaze)
    cx,cy=xy(n,o-.445)
    ring=[(cx,cy+.177*cos(2*pi*k/20),h+.25+.177*sin(2*pi*k/20)) for k in range(20)]
    for a,b in zip(ring,ring[1:]+ring[:1]):tube(services,a,b,.009,steel,5)
    for k in range(6):
        disp=(k-2.5)*.055; half=(.17**2-disp**2)**.5
        tube(services,(cx,cy-half,h+.25+disp),(cx,cy+half,h+.25+disp),.007,stone,5)
    for p in [n-.28,n+.27]:
        block(services,p-.022,p+.022,add(front,-.43),front,at(h-.052),at(h-.018),steel)
# The south-facing alley has a low shop awning behind the tree row, with side brackets and a rolled front.
for a,b in [(144.1,147.94),(148.2,151.1)]:
    face=add(west,-4.67)
    h=level((a+b)/2,face((a+b)/2))+2.48
    f=lambda n,o:h-.19*(o-face(n))
    block(services,a,b,face,add(face,1.12),f,lambda n,o:f(n,o)+.065,canvas)
    for n in [a+.075,b-.075]:
        tube(services,point(n,face(n),h-.62),point(n,face(n)+1.06,h-.22),.031,steel)
    tube(services,point(a,face(a)+1.12,h-.215),point(b,face(b)+1.12,h-.215),.052,canvas)
cladding(obj('R066_Stair34StreetSideCourses'),ground,ashlar,weather)
opposite_gable(obj('COL_R066_LowerFacingPublicFront'),details,ground,(ashlar,render,stone,steel,glaze),tube)
saved=[mesh.save() for mesh in objects.values()]+crowns
legacy_wall,wall_materials,cut=build_cut(HERE,ASSETS,ground)
furniture,furniture_materials,lamp=remove_lane_lamp(HERE,ASSETS)
(OUT/'retired-lamp.json').write_text(json.dumps(lamp,indent=1)+'\n')
(OUT/'retaining-cut.json').write_text(json.dumps(cut,indent=1)+'\n')
bpy.context.preferences.filepaths.save_version=0
# The retained citywide mesh extends far beyond this street. Open the editor on the actual bend.
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            centre=Vector((-62.7,168.5,46.0))
            eye=Vector((-42.,142.,69.))
            space.region_3d.view_rotation=(centre-eye).to_track_quat('-Z','Y')
            space.region_3d.view_location=centre
            space.region_3d.view_distance=(centre-eye).length
            space.shading.color_type='MATERIAL'
for o in [*saved,legacy_wall,furniture]:o.select_set(True)
def player(n,o):
    e,_=xy(n,o)
    return [e,n,ground.h(e,n)+.04]
plan={'new_meshes':[o.name for o in saved],'replacement_meshes':[legacy_wall.name,furniture.name],'borrowed_materials':{legacy_wall.name:wall_materials,furniture.name:furniture_materials},'retired_objects':[],'surface_textures':textures,
      'pbr_maps':pbr,'surface_tints':tints,'trees':trees,'player_points':{
      'matijie-r066':[player(192.063,0),player(185.13,0)],'matijie-r066-return':[player(146.945,0),player(154.554,0)],
      'matijie-r066-footway':[player(192.063,east(192.063)+.58),player(185.13,east(185.13)+.58)]}}
register_player_eyes(plan,json.loads((HERE/'stations.json').read_bytes()))
plan['shaded_surface_fill']={m.name:[v,.79,.81,.78] for m,v in [(render,.16),(ashlar,.15),(stone,.12),(flags,.13),(leaf,.21),(brick,.12)]}
(OUT/'matijie-r066.json').write_text(json.dumps(plan,indent=1)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'matijie-r066.blend'),compress=True,relative_remap=False)
bpy.ops.export_scene.gltf(filepath=str(OUT/'matijie-r066.glb'),use_selection=True,export_format='GLB',
                          export_image_format='NONE',export_lights=False,export_cameras=False)
print('R066_BUILD',[(o.name,len(o.data.polygons)) for o in saved])
