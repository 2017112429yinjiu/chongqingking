"""Build the only playing court, teaching wing and enclosed approach, plus the district's grading delta."""
import json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'school_court')]
from site_plan import BOUNDARY,GROUND,LINK,WIDTH,PLAYER,RETIRED,boundary_base,plan
from mesh import Batch,MATERIALS
from earth import build as earthwork

def save_json(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=1)+'\n')

def packed(out,name):
    bpy.context.view_layer.update()
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(name+'.blend')),compress=True)
    bpy.ops.export_scene.gltf(filepath=str(out/(name+'.glb')),export_format='GLB',
        export_yup=True,export_tangents=True,export_animations=False,export_cameras=False,export_lights=False)

def prism(batch,ring,bottom,top,mat,side_mat=None):
    if isinstance(bottom,(int,float)):bottom=[bottom]*len(ring)
    if isinstance(top,(int,float)):top=[top]*len(ring)
    a=[(*p,h) for p,h in zip(ring,bottom)];b=[(*p,h) for p,h in zip(ring,top)]
    batch.face(a[::-1],mat);batch.face(b,mat)
    for i in range(len(ring)):
        j=(i+1)%len(ring);batch.face([a[i],a[j],b[j],b[i]],side_mat or mat)

def plan_strip(batch,a,b,width,lower,upper,mat):
    x,y=a[:2];u,v=b[:2];ln=math.hypot(u-x,v-y);dx=-(v-y)*width/(2*ln);dy=(u-x)*width/(2*ln)
    r=[(x-dx,y-dy),(u-dx,v-dy),(u+dx,v+dy),(x+dx,y+dy)]
    prism(batch,r,[a[2]+lower,b[2]+lower,b[2]+lower,a[2]+lower],[a[2]+upper,b[2]+upper,b[2]+upper,a[2]+upper],mat)

def courtyard():
    from cross_court import build as playing_field
    from teaching_wing import build as teaching_wing
    playing_field(prism)
    teaching_wing(GROUND)

def approach():
    b=Batch('COL_InsideGateWalk',None);rail=Batch('InsideGateRails',None)
    dirs=[Vector((b[0]-a[0],b[1]-a[1])).normalized() for a,b in zip(LINK,LINK[1:])]
    perp=[Vector((-v.y,v.x)) for v in dirs]
    widths=[perp[0]]+[(a+b).normalized()/max(.53,(a+b).normalized().dot(b)) for a,b in zip(perp,perp[1:])]+[perp[-1]]
    def row(i,s):
        x,y,h=LINK[i];p=Vector((x,y))+widths[i]*s
        return (p.x,p.y,h)
    for i in range(len(LINK)-1):
        for a,c,mat in [(-WIDTH/2,-WIDTH/2+.115,'Cap'),(-WIDTH/2+.115,WIDTH/2-.115,'Flags'),(WIDTH/2-.115,WIDTH/2,'Cap')]:
            q=[row(i,a),row(i+1,a),row(i+1,c),row(i,c)]
            prism(b,[p[:2] for p in q],[min(GROUND-.44,p[2]-.18) for p in q],[p[2] for p in q],mat)
        if 2<=i<=7:
            a=row(i,WIDTH/2-.055);c=row(i+1,WIDTH/2-.055)
            for u in (.51,.86):rail.tube((*a[:2],a[2]+u),(*c[:2],c[2]+u),.027,'Iron')
            rail.tube(a,(*a[:2],a[2]+.86),.03,'Rail')
    b.build();rail.build()

def enclosure():
    base=Batch('COL_CourtyardEnclosure',None);rail=Batch('COL_CourtyardOpenFence',None)
    for a,c in zip(BOUNDARY,BOUNDARY[1:]):
        length=math.dist(a,c)
        div=math.ceil(length/1.68)
        for i in range(div):
            u=(a[0]+(c[0]-a[0])*i/div,a[1]+(c[1]-a[1])*i/div)
            v=(a[0]+(c[0]-a[0])*(i+1)/div,a[1]+(c[1]-a[1])*(i+1)/div)
            U=(*u,boundary_base(*u));V=(*v,boundary_base(*v))
            plan_strip(base,U,V,.26,-.73,.10,'Stone')
            plan_strip(base,U,V,.32,.098,.17,'Cap')
            for h in (.43,1.05):rail.tube((*u,U[2]+h),(*v,V[2]+h),.024,'Iron',8)
            for j in range(4):
                f=j/4;x=u[0]+(v[0]-u[0])*f;y=u[1]+(v[1]-u[1])*f;h=boundary_base(x,y)
                rail.tube((x,y,h+.14),(x,y,h+(1.13 if j==0 else 1.04)),.035 if j==0 else .013,'Iron',8)
    base.build();rail.build()
    b=Batch('CourtGardenAndBenches',None)
    for x,y in ((57.55,198.60),(72.75,213.40)):
        b.box(x-.56,x+.56,y-.38,y+.38,GROUND-.02,GROUND+.37,'Brick')
        b.box(x-.59,x+.59,y-.42,y+.42,GROUND+.37,GROUND+.42,'Cap')
        # Dense low planting, broad inclined leaves around woody stems.
        for i in range(58):
            a=i*2.39996;r=.35*math.sqrt((i+.5)/58)
            X=x+r*math.cos(a);Y=y+r*math.sin(a);z=GROUND+.47+(i%5)*.035
            b.tube((X,Y,GROUND+.38),(X+.055*math.cos(a),Y+.055*math.sin(a),z+.14),.015,'Timber',6)
            D=Vector((math.cos(a),math.sin(a),0));T=Vector((-D.y,D.x,0));P=Vector((X,Y,z))
            for v in (-1,1):
                q=[P,P+D*.15*v+T*.057+Vector((0,0,.09)),P+D*.28*v+Vector((0,0,.085)),P+D*.15*v-T*.057+Vector((0,0,.09))]
                b.face(q,'Leaves');b.face(q[::-1],'Leaves')
        for xx in (x-.53,x+.53):b.box(xx-.065,xx+.065,y+.61,y+.98,GROUND,GROUND+.42,'Iron')
        for j in range(3):b.box(x-.72,x+.72,y+.57+j*.14,y+.69+j*.14,GROUND+.42,GROUND+.48,'Timber')
    b.build()

def school(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(PLAYER/'school_court/school-court.blend')) as (src,dst):dst.materials=list(src.materials)
    for mat in dst.materials:
        if mat:MATERIALS[mat.name]=mat
    from street_edge import fill_entrance
    courtyard();approach();fill_entrance(prism);enclosure()
    bpy.ops.file.pack_all()
    packed(out,'one-campus')
    save_json(out/'one-campus.json',plan())

def earth(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    from street_edge import backfill_and_verge,street_walk,exposed_footings,court_side_walls
    with bpy.data.libraries.load(str(PLAYER/'school_court/school-court.blend')) as (src,dst):
        dst.materials=['Flags','Stone','Cap']
    for mat in dst.materials:MATERIALS[mat.name]=mat
    reference=PLAYER.parents[2]/"project/chongqing_godot_v05/assets/district_500/dec03-campus.json"
    spec=json.loads(reference.read_bytes())
    for key,label in [('Ashlar','R066 damp ashlar'),('Kerb','R066 light cut stone'),('StreetFlags','R066 grey flags')]:
        m=bpy.data.materials.new(label);m.use_nodes=True
        m.diffuse_color=(*spec['surface_tints'][label],1)
        MATERIALS[key]=m
    replacements,stats,borrow,parent_surface,surface=earthwork(out)
    backfill_and_verge(surface,prism,plan_strip)
    street_walk(surface,prism)
    exposed_footings(parent_surface,surface,prism,plan_strip)
    court_side_walls(surface,parent_surface,prism,plan_strip)
    bpy.ops.file.pack_all()
    save_json(out/'one-campus-grade.json',dict(replacement_meshes=replacements,retired_objects=RETIRED,borrowed_materials=borrow,
              surface_textures=spec['surface_textures'],pbr_maps=spec['pbr_maps'],surface_tints=spec['surface_tints'],
              shaded_surface_fill={'R066 damp ashlar':[.19,.72,.74,.73]},
              relocated_tree={'name':'Outer500_Plant_036','mesh_enu':[54.7,206.0,44.3763]},measurements=stats))
    packed(out,'one-campus-grade')
    from source_materials import bind_source
    bind_source(out)

if __name__=='__main__':
    out=Path(sys.argv[-1]).resolve()
    school(out)
    if "--campus-only" not in sys.argv:
        earth(out)
