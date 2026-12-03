"""Build the only playing court, teaching wing and enclosed approach, plus the district's grading delta."""
import json, math, sys
from pathlib import Path
import bpy
from mathutils import Matrix, Vector

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'school_court')]
from site_plan import BOUNDARY,CANONICAL,court_point,AXIS,LONG,GROUND,LINK,WIDTH,PLAYER,GATE,RETIRED,boundary_base,grade,plan,slope_height
from mesh import Batch,MATERIALS
from earth import build as earthwork,donor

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
    # A one-piece runout with a stone toe and a single registered playing surface.
    b=Batch('CourtSurfaces',None);z=GROUND
    b.box(61.38,72.02,185.88,209.68,z-.48,z-.025,'Flags')
    b.box(61.56,71.86,188.23,209.47,z-.026,z-.009,'Runoff')
    (x0,y0),_,(x1,y1),_=CANONICAL
    b.box(x0,x1,y0,y1,z-.012,z,'Court')
    def line(a,c,w=.096):
        dx=c[0]-a[0];dy=c[1]-a[1];l=math.hypot(dx,dy);u=-dy*w/(2*l);v=dx*w/(2*l)
        b.face([(a[0]-u,a[1]-v,z+.008),(c[0]-u,c[1]-v,z+.008),
                (c[0]+u,c[1]+v,z+.008),(a[0]+u,a[1]+v,z+.008)],'Paint')
    def arc(x,y,r,start,end,n):
        for k in range(n):
            aa=start+(end-start)*k/n;bb=start+(end-start)*(k+1)/n
            line((x+r*math.cos(aa),y+r*math.sin(aa)),(x+r*math.cos(bb),y+r*math.sin(bb)))
    cx=(x0+x1)/2;cy=(y0+y1)/2
    for y in (y0+.13,cy,y1-.13):line((x0+.13,y),(x1-.13,y))
    for x in (x0+.13,x1-.13):line((x,y0+.13),(x,y1-.13))
    arc(cx,cy,1.38,0,2*math.pi,56)
    for y,k in [(y0+.13,1),(y1-.13,-1)]:
        f=y+k*3.8
        for x in (cx-1.46,cx+1.46):line((x,y),(x,f))
        line((cx-1.46,f),(cx+1.46,f))
        arc(cx,f,1.46,0 if k>0 else math.pi, math.pi if k>0 else 2*math.pi,32)
        arc(cx,y,4.1,0 if k>0 else math.pi,math.pi if k>0 else 2*math.pi,40)
    for i,p in enumerate(b.verts):
        x,y=court_point(p.x,p.y)
        b.verts[i]=Vector((x,y,p.z))
    b.build()
    paving=Batch('COL_TeachingCourtFlags',None)
    prism(paving,[court_point(61.38,206.6),court_point(72.02,206.6),(80.1,209.48),
                  (80.1,221.6),(53.05,221.6),(53.05,209.34)],z-.52,z-.038,'Flags')
    paving.build()
    baskets=donor(PLAYER/'school_court/school-court.blend','BasketballHoopsAndNets')
    # Two opposed regulation-height rims. Rigid rotation preserves rim and net proportions.
    for v in baskets.data.vertices:
        x,y,h=v.co
        end=1 if x>0 else -1
        pole=court_point(cx,cy-end*10.60*1.085)
        u=y-13.1;vlong=-(x-end*10.60)
        v.co=(pole[0]+AXIS[0]*u+LONG[0]*vlong,pole[1]+AXIS[1]*u+LONG[1]*vlong,z+h)
    baskets.parent=None;baskets.matrix_world=Matrix.Identity(4)
    wing=donor(PLAYER/'school_court/school-court.blend','ClassroomWing')
    for v in wing.data.vertices:
        x,y,h=v.co;v.co=(66.64+x,209.82+(y-23.76)*1.22,z+h*1.28)
    wing.parent=None;wing.matrix_world=Matrix.Identity(4)
    for obj in (baskets,wing):
        for slot in obj.material_slots:
            slot.material=MATERIALS[slot.material.name.split('.')[0]]
    # Brick and coping of the rear roof add depth from the pitched street without masking the galleries.
    b=Batch('AcademicRoofAndRainwater',None)
    for a,c in [(54.0,79.25)]:
        b.box(a,c,212.91,219.36,z+12.80,z+13.01,'Cap')
        for y in (212.94,219.12):
            b.box(a,c,y,y+.21,z+12.95,z+13.34,'Sage')
    for x in (54.04,79.02):
        b.box(x,x+.20,213.1,219.28,z+12.91,z+13.37,'Sage')
        b.tube((x,219.4,z+.18),(x,219.4,z+12.8),.071,'Rail')
    b.build()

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
    for x,y in ((54.40,210.15),(78.88,210.16)):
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
    school(out);earth(out)
