"""Ease the parent's abrupt apron-to-hill join into the adjoining street grade."""
import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from site_frame import HERE,LEVEL,local

def smooth(t):
    x=min(1.,max(0.,t));return x*x*(3-2*x)

def public_grade(s):
    name='COL_Outer500_Surface_07_08'
    ob=s.donor(HERE.parent/'public-fronts.blend',name)
    bpy.context.view_layer.update()
    bm=bmesh.new();bm.from_mesh(ob.data)
    transform=ob.matrix_world;inv=transform.inverted()
    def eased(u,v):
        a,b=3.70,10.85
        if not(a<u<b and -3.5<v<2.55):return None
        # The two ends stay on the measured native tile, with its one-sided tangent.
        h0,h1=s.grade(a,v),s.grade(b,v)
        d0=np.clip((s.grade(a,v)-s.grade(a-.24,v))/.24,-.22,.22)
        d1=np.clip((s.grade(b+.24,v)-s.grade(b,v))/.24,-.22,.22)
        t=(u-a)/(b-a);tt=t*t;ttt=tt*t
        target=(2*ttt-3*tt+1)*h0+(ttt-2*tt+t)*(b-a)*d0+(-2*ttt+3*tt)*h1+(ttt-tt)*(b-a)*d1
        w=smooth((v+3.5)/1.44)*smooth((2.55-v)/1.04)
        old=s.grade(u,v)
        return old+(target-old)*w
    selected=[]
    for edge in bm.edges:
        if edge.calc_length()<=.37:continue
        a,b=[transform@v.co for v in edge.verts]
        u,v=local((a.x+b.x)/2,(a.y+b.y)/2)
        if 2.9<u<11.7 and -4.1<v<3.3:selected.append(edge)
    if selected:bmesh.ops.subdivide_edges(bm,edges=selected,cuts=3,use_grid_fill=True)
    diffs=[]
    for vert in bm.verts:
        xyz=transform@vert.co
        u,v=local(xyz.x,xyz.y)
        z=eased(u,v)
        if z is None:continue
        delta=z+LEVEL-xyz.z
        if abs(delta)<.00001:continue
        vert.co=inv@Vector((xyz.x,xyz.y,LEVEL+z));diffs.append(float(delta))
    faces=[f for f in bm.faces if len(f.verts)>3]
    if faces:bmesh.ops.triangulate(bm,faces=faces)
    bm.to_mesh(ob.data);bm.free();ob.data.update()
    assert diffs
    def sample():
        return [[float(u),float(v),float(s.grade(u,v))] for u in np.arange(3.5,11.15,.15) for v in (-4.0,-2.5,-1.75,-.50,0.,.50,2.75)]
    before=sample()
    s.tiles[1]=BVHTree.FromPolygons([transform@v.co for v in ob.data.vertices],[f.vertices[:] for f in ob.data.polygons])
    return {'terrain':name,'local_along_bounds':[3.70,10.85],'local_depth_bounds':[-3.5,2.55],
            'changed_vertices':len(diffs),'delta_height_minmax_m':[min(diffs),max(diffs)],'parent_uvh':before,'revised_uvh':sample()}
