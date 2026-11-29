"""Open the independent .blend, inspect the source meshes, scale and relative image files."""
from pathlib import Path
import sys,json
import bpy
source=Path(bpy.data.filepath)
folder=Path(__file__).resolve().parent
meshes={o.name:o for o in bpy.context.scene.objects if o.type=='MESH'}
entries={}
for name,ob in meshes.items():
    verts=[ob.matrix_world@v.co for v in ob.data.vertices]
    entries[name]={'bounds_enu_m':[[min(v[i] for v in verts) for i in range(3)],[max(v[i] for v in verts) for i in range(3)]],
                   'vertices':len(verts),'faces':len(ob.data.polygons),'uv_layers':len(ob.data.uv_layers)}
paths={i.name:{'path':i.filepath,'relative':i.filepath.startswith('//'),'present':Path(bpy.path.abspath(i.filepath)).is_file()} for i in bpy.data.images if i.source=='FILE'}
controls={o.name:list(o.location) for o in bpy.context.scene.objects if o.type=='EMPTY'}
checks={'version_4_3_2':bpy.app.version[:3]==(4,3,2),'road_mouth_and_footway':all('COL_Residential734_'+n in meshes for n in ('Road','Mouth','Flags','Kerb','Bank')),
        'only_affected_terrain':sorted(n for n in meshes if n.startswith('COL_Outer500_Surface'))==['COL_Outer500_Surface_07_04'],
        'all_meshes_have_uv':all(row['uv_layers'] for row in entries.values()),'three_map_controls':len(controls)==3,
        'all_relative_maps_readable':bool(paths) and all(v['relative'] and v['present'] for v in paths.values()),'metric':bpy.context.scene.unit_settings.system=='METRIC'}
out={'source':source.name,'blender':bpy.app.version_string,'checks':checks,'objects':entries,'controls_enu':controls,'images':paths}
Path(sys.argv[sys.argv.index('--')+1]).write_text(json.dumps(out,indent=1)+'\n')
print('RESIDENTIAL_REOPEN',checks)
assert all(checks.values())
