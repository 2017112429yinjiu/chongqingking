"""Inspect the editable composition after reopening it with the project's pinned Blender."""
from pathlib import Path
import json,sys
import bpy
out=Path(sys.argv[sys.argv.index('--')+1])
scene=bpy.context.scene
libraries=[]
for lib in bpy.data.libraries:
    path=Path(bpy.path.abspath(lib.filepath))
    libraries.append({'source':lib.filepath,'available':path.is_file()})
assert len(libraries)==3 and all(row['available'] for row in libraries),libraries
required=['COL_R002_Carriageway','COL_R002_PublicFootway','COL_Huihuigou_SharedPodium',
          'Context COL_Huihuigou_HighStreetHall','Context COL_Zhongxing10_PublicStopShelter',
          'Context Huihuigou_Registered_Tower_Outlines','Context COL_Huihuigou_MarketFurnishings']
for name in required:assert scene.objects.get(name) is not None,name
materials={}
for name in ('COL_R002_Carriageway','COL_R002_PublicFootway','COL_R002_Kerb'):
    part=scene.objects[name]
    assert part.data.uv_layers.active
    for slot in part.material_slots:
        finish=slot.material
        imgs=[node.image for node in finish.node_tree.nodes if node.type=='TEX_IMAGE']
        assert len(imgs)==3 and all(Path(bpy.path.abspath(im.filepath)).is_file() for im in imgs),(finish.name,[im.filepath for im in imgs])
        materials[finish.name]=[im.name for im in imgs]
report={'blender':bpy.app.version_string,'libraries':libraries,'required_parts':required,'collections':{c.name:len(c.objects) for c in scene.collection.children},'road_materials_uv_and_three_maps':materials}
out.write_text(json.dumps(report,indent=1)+'\n');print('CQ_R002_REOPEN',report)
