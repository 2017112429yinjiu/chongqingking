"""Original shop-league scattergun and padded sparring mitt. Blender 4.3.2."""
from pathlib import Path
from math import sin,cos,tau,pi
import bpy
from mathutils import Vector

root=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
def paint(name,rgb,metal=0):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*rgb,1)
    m.metallic=metal
    m.roughness=.35 if metal else .53
    return m
jade=paint("Kiln green enamel",(.048,.16,.14),.43)
brass=paint("Warm brass edge",(.62,.36,.115),.66)
wood=paint("Bakelite oxblood",(.235,.055,.031))
ink=paint("Charcoal",(.025,.033,.029))
linen=paint("Cream canvas",(.75,.63,.40))
glove=paint("Oxblood leather",(.34,.072,.043))
def swell(name, sections, mat, x=0, segments=24):
    # Sections follow the silhouette in the viewmodel's forward direction.
    pts=[]; faces=[]
    for y,z,w,h in sections:
        for k in range(segments):
            a=tau*k/segments
            pts.append((x+w*cos(a),y,z+h*sin(a)))
    for j in range(len(sections)-1):
        for k in range(segments):
            a=j*segments+k; b=j*segments+(k+1)%segments
            faces.append((a,a+segments,b+segments,b))
    faces.extend([tuple(range(segments)),tuple(reversed(range(len(pts)-segments,len(pts))))])
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(pts,[],faces);mesh.update()
    o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o)
    mesh.materials.append(mat)
    for f in mesh.polygons:f.use_smooth=len(f.vertices)==4
    return o
swell("Carved shoulder stock",[(-.34,-.057,.043,.071),(-.325,-.056,.046,.071),(-.22,-.044,.042,.054),(-.145,-.022,.031,.037),(-.11,-.045,.025,.047),(-.067,-.031,.028,.030),(-.04,-.008,.032,.035)],wood)
swell("Butt pad",[(-.349,-.057,.041,.067),(-.342,-.057,.045,.072),(-.328,-.057,.046,.072)],ink)
swell("Enamel breech",[(-.09,0,.035,.036),(-.06,.009,.051,.040),(.092,.012,.052,.039),(.126,.014,.045,.030)],jade)
for side in (-1,1):
    x=side*.026
    swell("Twin barrel",[(.069,.026,.030,.031),(.15,.027,.028,.029),(.47,.027,.023,.024),(.48,.027,.024,.025)],jade,x)
    swell("Brass muzzle band",[(.464,.027,.024,.025),(.478,.027,.026,.027),(.484,.027,.025,.026)],brass,x)
    swell("Dark muzzle face",[(.4841,.027,.019,.020),(.4848,.027,.019,.020)],ink,x)
swell("Ribbed fore-end",[(.062,-.010,.039,.021),(.092,-.017,.055,.029),(.270,-.016,.050,.027),(.29,-.006,.037,.016)],wood)
for k in range(6):
    y=.116+k*.024
    swell("Fore-end rib",[(y,-.016,.054,.029),(y+.006,-.016,.054,.029)],brass if k==0 else wood)
swell("Stamped brass saddle",[(-.022,.010,.052,.041),(-.007,.010,.053,.042)],brass)
swell("Sight bead",[(.444,.052,.006,.005),(.453,.052,.007,.007),(.461,.052,.005,.005)],brass)
gun=list(bpy.context.scene.objects)
swell("Canvas cuff",[(-.16,-.015,.061,.052),(-.14,-.012,.065,.056),(-.077,0,.055,.048)],linen)
swell("Sparring mitt",[(-.11,-.006,.054,.048),(-.068,.008,.066,.065),(.005,.015,.078,.069),(.067,.012,.074,.063),(.094,.002,.060,.048),(.101,0,.044,.035)],glove)
swell("Folded thumb",[(-.049,-.013,.029,.035),(-.020,-.024,.039,.041),(.027,-.025,.038,.035),(.046,-.018,.020,.023)],wood,-.055)
for k in range(4):
    swell("Knuckle seam",[(.053,.047,.003,.009),(.077,.033,.004,.010),(.095,.012,.003,.008)],wood,(k-1.5)*.028)
mitt=[o for o in bpy.context.scene.objects if o not in gun]
# Store the glove beside the gun in the editable file; each export is in hand space.
for o in mitt:o.location.x+=.34
bpy.ops.wm.save_as_mainfile(filepath=str(root/'source/scattergun.blend'),compress=True)
for o in mitt:o.location.x-=.34
for name,objects in [('scattergun',gun),('sparring_mitt',mitt)]:
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(root/'game'/f'{name}.glb'),use_selection=True,export_format='GLB')
