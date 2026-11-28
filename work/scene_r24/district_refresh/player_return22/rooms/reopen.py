"""Audit the saved standalone room scene independently from the authoring process."""
from pathlib import Path
import bpy,sys,json
objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
books=[o for o in objects if o.name.endswith('_BoundBooks')]
beds=[o for o in objects if o.name.endswith('_Bedding')]
assert len(books)==len(beds)==5
for part in beds+books:assert part.data.uv_layers.active and len(part.data.polygons)>140
images=[image for image in bpy.data.images if image.source=='FILE' and image.users]
missing=[image.filepath for image in images if not image.packed_file and not Path(bpy.path.abspath(image.filepath)).is_file()]
record={'blender':bpy.app.version_string,'file':Path(bpy.data.filepath).name,'meshes':len(objects),
        'beds':len(beds),'printed_volumes':sum(b['volumes'] for b in books),'referenced_images':len(images),
        'missing_files':missing,'occupied_volume_m2':'see source-measurements.json'}
Path(sys.argv[sys.argv.index('--')+1]).write_text(json.dumps(record,indent=2)+'\n')
assert not missing,missing
print('HOUSEHOLD_REOPEN',record)
