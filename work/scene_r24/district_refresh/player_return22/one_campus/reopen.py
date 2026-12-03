"""Check the independently opened .blend, linked materials, two hoops, building, and earthwork."""
import bpy, json, sys
from pathlib import Path
from mathutils import Vector
p=Path(bpy.data.filepath)
entries={}
for o in bpy.context.scene.objects:
    if o.type!='MESH':continue
    pts=[o.matrix_world @ Vector(v) for v in o.bound_box]
    entries[o.name]={'low':[min(v[i] for v in pts) for i in range(3)],'high':[max(v[i] for v in pts) for i in range(3)],
            'faces':len(o.data.polygons),'uv':len(o.data.uv_layers)}
if p.stem=='one-campus':
    assert all(k in entries for k in ['CourtSurfaces','BasketballHoopsAndNets','ClassroomWing','COL_InsideGateWalk','COL_CourtyardEnclosure','COL_CourtyardOpenFence'])
    assert all(x['uv']>0 for x in entries.values())
    assert entries['ClassroomWing']['high'][2]-entries['ClassroomWing']['low'][2]>12
    assert all(im.packed_file for im in bpy.data.images if im.source=='FILE')
else:
    for label in ('R066 damp ashlar','R066 light cut stone','R066 grey flags'):
        maps=[n.image for n in bpy.data.materials[label].node_tree.nodes if n.type=='TEX_IMAGE']
        assert len(maps)==3 and all(im.packed_file for im in maps),label
    assert len(entries)==19 and 'COL_ResidentialCourtFacingFoundations' in entries and 'COL_Outer500_Surface_06_09' in entries
Path(sys.argv[-1]).write_text(json.dumps({'blender':bpy.app.version_string,'reopened':p.name,'meshes':entries},indent=1)+'\n')
