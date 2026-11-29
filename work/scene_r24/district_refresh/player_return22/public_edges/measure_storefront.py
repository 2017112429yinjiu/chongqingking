"""Cast measured lines through the assembled storefront and rear stair in Blender 4.3.2."""
from pathlib import Path
import bpy,sys,json,math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
r=Path(__file__).resolve().parents[1]
w=r.parents[3]
g=w/'work/project/chongqing_godot_v05/assets/district_500'
q=Path(sys.argv[-3]);guide=Path(sys.argv[-2]);tag=sys.argv[-1]
assert tag in ('before','after')
plan=json.load(open(g/'return22-fronts.json')) if tag=='after' else {'retired_objects':[]}
# All retained north street decorations originate in this library. Duplicated donor
# shells in older layers are omitted, following the normal runtime replacement table.
with bpy.data.libraries.load(str(w/'work/scene_r24/district_refresh/acceptance/acceptance-north.blend'),link=False) as (src,dest):
 dest.objects=[n for n in src.objects if n.startswith('Review43_') and n not in plan['retired_objects']]
for ob in dest.objects:bpy.context.collection.objects.link(ob)
bpy.context.view_layer.update();trees={}
for ob in bpy.context.scene.objects:
 if ob.type!='MESH' or not ('43' in ob.name or ob.name=='COL_Outer500_Building_envelopes'):continue
 verts=[ob.matrix_world@p.co for p in ob.data.vertices];trees[ob.name]=BVHTree.FromPolygons(verts,[p.vertices[:] for p in ob.data.polygons])
def hit(o,vec,dist=100,names=None):
 out=[]
 for name in (trees if names is None else names):
  p,n,idx,d=trees[name].ray_cast(Vector(o),Vector(vec).normalized(),dist)
  if p is not None:out.append({'mesh':name,'distance_m':round(float(d),5),'enu':[round(v,4)for v in p],'face':idx})
 return sorted(out,key=lambda k:k['distance_m'])
route=json.load(open(g/'matix_streets.json'))['rear_stair'];st=bpy.data.objects['COL_Liangtingzi_RearStair_43'];tops=[p for p in st.data.polygons if p.normal.z>.95];sections=[]
for poly in tops:
 pts=np.array([list(st.matrix_world@st.data.vertices[i].co) for i in poly.vertices]);mid=pts.mean(axis=0);row=[]
 for v in [mid,*[mid+.70*(x-mid) for x in pts]]:
  scans=hit(v+[0,0,.035],[0,0,1],3.0,[n for n in trees if n!=st.name and ('43' in n or 'Building_envelopes' in n)])
  row.append({'foot_enu':v.round(5).tolist(),'first_overhead_within_3m':scans[:1]})
 sections.append(row)
shots=[]
for v in json.load(open(guide))['views']:
 if v['id'].startswith('07'):continue
 eye=np.array(v['eye_enu']);fw=np.array(v['target_enu'])-eye;fw/=np.linalg.norm(fw);side=np.cross(fw,[0.,0.,1.]);side/=np.linalg.norm(side);up=np.cross(side,fw);wid,hei=v['resolution'];fl=.5*hei/math.tan(math.radians(v['fov_deg']/2));sample=[]
 for x,y in [(wid*.43,hei*.37),(wid*.50,hei*.44),(wid*.55,hei*.51),(wid*.58,hei*.54),(wid*.62,hei*.56),(wid*.51,hei*.65),(wid*.47,hei*.7)]:
  rays=hit(eye,fw+side*((x-wid*.5)/fl)+up*((hei*.5-y)/fl),45);sample.append({'pixel':[round(x,2),round(y,2)],'surface_order':rays[:3]})
 shots.append({'view':v['id'],'rays':sample})
near=[t['first_overhead_within_3m'][0] for row in sections for t in row if t['first_overhead_within_3m'] and t['first_overhead_within_3m'][0]['distance_m']<1.8]
# Measure the painted plane used in the game, not a guessed local sign height.
sign=bpy.data.objects['Review43_RegisteredGreenFascia']
vertices=np.array([list(sign.matrix_world @ v.co) for v in sign.data.vertices])
u=np.array([3.29,1.62]);u/=np.linalg.norm(u);v=np.array([-u[1],u[0]]);origin=np.array([105.56,164.43]);en=(vertices[:,:2]-origin)@np.column_stack((u,v))
eye=next(v['eye_enu'] for v in json.load(open(guide))['views'] if v['id']=='43-field-329')
sign_rays=[]
for height in (.23,.5,.77):
 for fraction in (.06,.25,.5,.75,.94):
  # Front face of the observed, game-lettered placard.
  position=origin+u*(en[:,0].min()+fraction*np.ptp(en[:,0]))+v*en[:,1].min()
  target=np.array([*position,vertices[:,2].min()+height*np.ptp(vertices[:,2])]);direction=target-eye
  surfaces=hit(eye,direction,np.linalg.norm(direction)+.075)
  sign_rays.append({'fraction':fraction,'height_fraction':height,'target_enu':target.tolist(),'front':surfaces[:1]})
result={'mode':'Editable source and installed north street decorations. Report authored opaque geometry along each ray, independent of physics. Separate screenshots include the entire normal game.','meshes':list(trees),'top_faces':len(tops),'sampled_feet':sum(map(len,sections)),'within_player_headroom':near,'treads':sections,'rays':shots,'banner_rays':sign_rays};(q/(tag+'-stair-surfaces.json')).write_text(json.dumps(result,indent=1)+'\n');print('STAIR_SURFACES',len(tops),sum(map(len,sections)),len(near))
