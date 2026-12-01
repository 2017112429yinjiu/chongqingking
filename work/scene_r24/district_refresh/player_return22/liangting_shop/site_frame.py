"""Metric shop frame and closed UV-mapped solids for the public frontage."""
from math import ceil, cos, sin, tau
from pathlib import Path
import sys
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE=Path(__file__).resolve().parent
SCENE=HERE.parents[2]
ASSETS=SCENE.parent/'project/chongqing_godot_v05/assets'
sys.path[:0]=[str(HERE.parent/'public_edges'),str(HERE.parents[1]/'acceptance')]
from build import Region,box,read
from east.textured_goods import UVSurface
from recess import subtract_faces
ORIGIN=np.array([105.56,164.43])
ALONG=np.array([3.29,1.62]); ALONG/=np.linalg.norm(ALONG)
INWARD=np.array([-ALONG[1],ALONG[0]])
LEVEL=36.355399

def point(u,v,h):
    en=ORIGIN+u*ALONG+v*INWARD
    return (float(en[0]),float(en[1]),float(LEVEL+h))
def local(e,n):
    pos=np.array([e,n])-ORIGIN
    return float(pos@ALONG),float(pos@INWARD)
def shell(u): return -1.62724359+(9.63240532-u)*.27067
class Frame:
    height=LEVEL
    local=staticmethod(local)

def interval(mesh,a,b,front,back,low,high,mat):
    def val(f,u):return f(u) if callable(f) else f
    ring=[(a,val(front,a)),(b,val(front,b)),(b,val(back,b)),(a,val(back,a))]
    mesh.solid([point(u,v,val(low,u)) for u,v in ring],[point(u,v,val(high,u)) for u,v in ring],mat)

def panel(mesh,coords,mat):
    mesh.face([point(*p) for p in coords],mat,[(0,0),(1,0),(1,1),(0,1)])

def post(mesh,a,b,r0,mat,r1=None,sides=10):
    a,b=Vector(point(*a)),Vector(point(*b))
    axis=(b-a).normalized();ref=Vector((0,0,1)) if abs(axis.z)<.94 else Vector((1,0,0))
    x=axis.cross(ref).normalized();y=axis.cross(x)
    circles=[]
    for p,r in ((a,r0),(b,r0 if r1 is None else r1)):
        circles.append([p+r*(x*cos(tau*i/sides)+y*sin(tau*i/sides)) for i in range(sides)])
    mesh.solid(*circles,mat)

class Shop(Region):
    def __init__(self):
        super().__init__('liangting-shop')
        name='COL_Outer500_Surface_'
        with bpy.data.libraries.load(str(HERE.parent/'public-fronts.blend')) as (src,dst):
            dst.objects=[name+'06_08',name+'07_08']
        self.tiles=[]
        for ob in dst.objects:
            bpy.context.collection.objects.link(ob)
        bpy.context.view_layer.update()
        for ob in dst.objects:
            tree=BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],[f.vertices[:] for f in ob.data.polygons])
            self.tiles.append(tree)
    def grade(self,u,v):
        e,n,_=point(u,v,0)
        hits=[t.ray_cast(Vector((e,n,90)),Vector((0,0,-1)),140)[0] for t in self.tiles]
        return max(h.z for h in hits if h is not None)-LEVEL
    def use_existing_donor_images(self):
        super().use_existing_donor_images()
        for image in bpy.data.images:
            marker='chongqing_godot_v05/assets/'
            if marker in image.filepath:
                image.filepath='//../../../../project/'+marker+image.filepath.split(marker)[-1]
        from mathutils import Vector
        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type=='VIEW_3D':
                    region=area.spaces.active.region_3d
                    centre=Vector(point(2,.1,3.25));eye=Vector(point(8,-17,7))
                    region.view_rotation=(centre-eye).to_track_quat('-Z','Y')
                    region.view_location=centre;region.view_distance=(centre-eye).length
                    area.spaces.active.shading.color_type='MATERIAL'

def materials(s):
    prefix='district_500/liangting_shop/'
    def drawn(label,name,tint):
        return s.pbr(label,tint,*(prefix+name+'-'+kind+'.jpg' for kind in ('albedo','normal','rough')),
                     tint=tint,ambient=.14,normal_strength=.48)
    def stock(label,name,tint,res='2k',arm=False):
        base='chongqing_district_'+name+'_'
        return s.pbr(label,tint,base+'diff_'+res+'.jpg',base+'nor_gl_'+res+'.jpg',
                     base+('arm_'+res+'.jpg' if arm else 'rough_'+res+'.png'),tint=tint,
                     ambient=.13,packed_roughness=arm,normal_strength=.58,specular=.34)
    m={'brick':drawn('coursed grey street brick','grey-brick',(.86,.88,.88)),
       'tile':drawn('weathered celadon mosaic','celadon',(.91,.94,.91)),
       'stone':stock('worn step and coping','stone_floor',(.73,.74,.72)),
       'plaster':stock('grey cream plaster','plastered_wall_04',(.81,.81,.75)),
       'concrete':stock('cast slab and reveals','concrete_wall_006',(.74,.75,.72)),
       'iron':stock('dark enamelled gate','rusty_painted_metal',(.25,.29,.28)),
       'rail':stock('weathered steel rails','rusty_painted_metal',(.61,.62,.59)),
       'road':stock('lane asphalt','asphalt_02',(.72,.74,.72),'1k'),
       'flags':drawn('grey street paving','grey-flags',(.91,.94,.94)),
       'glass':stock('smoked glass reflections','concrete_wall_006',(.28,.34,.35)),
       'recess':stock('soot-dark recess','plastered_wall_04',(.27,.29,.28)),
       'wood':stock('painted old window wood','wood_table_worn',(.53,.45,.36)),
       'bark':stock('street tree bark','island_tree_01',(.72,.68,.61),arm=True),
       'leaf':stock('broadleaf canopy','island_tree_01_leaves',(.76,.80,.67),arm=True)}
    cloth='characters/shopkeeper_r18_cotton_jersey_'
    m['curtain']=s.pbr('soft woven window shade',(.79,.78,.67),cloth+'diff_1k.jpg',cloth+'nor_gl_1k.jpg',cloth+'rough_1k.png',tint=(.80,.77,.69),ambient=.21,normal_strength=.31)
    glass=m['glass'].node_tree.nodes.get('Principled BSDF')
    glass.inputs['Metallic'].default_value=.37
    # Keep the letter strokes in the original UV frame and use the enamelled metal channels for surface relief.
    m['sign']=s.pbr('hand-lettered enamel board',(1,1,1),prefix+'enamel-shop.jpg',
       'chongqing_district_rusty_painted_metal_nor_gl_2k.jpg','chongqing_district_rusty_painted_metal_rough_2k.png',
       tint=(.97,.97,.91),normal_strength=.17,ambient=.15)
    return m
