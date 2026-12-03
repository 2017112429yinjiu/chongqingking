"""Assemble an editable, linked world-space review of the original game campus and neighbouring repairs."""
from pathlib import Path
import math,json,sys
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent
ASSETS=HERE.parents[3]/'project/chongqing_godot_v05/assets/district_500'
site=json.loads((ASSETS/'dec03-school-site.json').read_bytes())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'

def placed(label,source,include,where=(0,0,0),rotation=0):
    group=bpy.data.collections.new(label+" authored meshes")
    with bpy.data.libraries.load(str(source),link=True,relative=True) as (block,used):
        used.objects=[n for n in block.objects if include(n)]
    assert used.objects,label
    for obj in used.objects:group.objects.link(obj)
    ref=bpy.data.objects.new(label,None)
    ref.instance_type='COLLECTION';ref.instance_collection=group
    ref.location=where;ref.rotation_euler.z=rotation
    scene.collection.objects.link(ref)
    return ref

court=HERE.parent/'school_court/school-court.blend'
axis=Vector((2.12,1.70)).normalized()
normal=Vector((-axis.y,axis.x))
xy=Vector((89.55,188.28))-4.72*axis+2.92*normal
placed("Street gate",court,lambda n:n in ("Gateway","GateMasonry","OpenedDoubleGate"),(*xy,43.456869),math.atan2(normal.y,normal.x))
placed("Original school on public-side terrace",court,lambda n:n in ("Campus","CourtSurfaces","BasketballHoopsAndNets","ClassroomWing","CourtyardEnclosure"),site["court_origin_enu"])
placed("Lower school court, teaching frontage and pedestrian bridge",HERE.parent/"school_street_side/street-side-campus.blend",lambda n:True)
placed("Terrace, footway and retaining repair",HERE/"dec03-campus.blend",lambda n:n.startswith(("COL_Dec03","Dec03")))
placed("Mati, lower housing and west lane",HERE/"dec03-streets.blend",lambda n:n.startswith(("COL_Dec03","Dec03")))
placed("Existing school forecourt",HERE.parent/"school_sidewalk/school-sidewalk.blend",lambda n:n.startswith(("Review42","COL_Player24")))
# Reference blocks retain the existing public housing doors and stair frame, without importing the entire district.
houses=HERE.parents[2]/"district_500/outer_district.blend"
placed("Existing houses 41 and 42",houses,lambda n:n in ("COL_Outer500_Frame_41","Outer500_Joinery_41","COL_Outer500_Frame_42","Outer500_Joinery_42"))
for scr in bpy.data.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            eye=Vector((108,152,76));target=Vector((67,211,49))
            region=area.spaces.active.region_3d
            region.view_location=target;region.view_distance=(eye-target).length
            region.view_rotation=(target-eye).to_track_quat('-Z','Y')
            area.spaces.active.shading.color_type='TEXTURE'
bpy.context.preferences.filepaths.save_version=0
dest=Path(sys.argv[-1]).resolve()
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=True)
