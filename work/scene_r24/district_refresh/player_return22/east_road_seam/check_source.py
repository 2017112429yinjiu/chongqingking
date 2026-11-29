"""Validate the reopened incremental Blender file, its source texture paths and contact ends."""
import json
import sys
from pathlib import Path

import bpy

out = Path(sys.argv[sys.argv.index('--') + 1])
meshes = {obj.name: obj for obj in bpy.context.scene.objects if obj.type == 'MESH'}
tiles = sorted(name for name in meshes if name.startswith('COL_Outer500_Surface_'))
roads = ['COL_EastSeam_Nanqu', 'COL_EastSeam_ZhongxingSouth', 'COL_EastSeam_ZhongxingNorth', 'COL_EastSeam_Jiefang']
images = {img.name: {'relative': img.filepath, 'readable': Path(bpy.path.abspath(img.filepath)).is_file()}
          for img in bpy.data.images if img.source == 'FILE' and img.filepath}
bounds = {}
for name, obj in meshes.items():
    coords = [v.co for v in obj.data.vertices]
    bounds[name] = {'extent_enu_m': [[min(v[i] for v in coords), max(v[i] for v in coords)] for i in range(3)],
                    'vertices': len(coords), 'polygons': len(obj.data.polygons),
                    'uv_loops': len(obj.data.uv_layers.active.data) if obj.data.uv_layers.active else 0}
bases = {obj['existing_tree']:list(obj.location) for obj in bpy.context.scene.objects if 'existing_tree' in obj}
checks = {'version': bpy.app.version[:3] == (4,3,2), 'six_trimmed_tiles': len(tiles) == 6,
          'four_existing_tree_bases':set(bases)=={'Outer500_Plant_%03d'%i for i in (16,65,236,260)},
          'four_carriageways': all(name in meshes for name in roads),
          'original_upper_deck_separate': not any('59146775' in name or 'UpperDeck' in name for name in meshes),
          'all_named_meshes_have_uv': all(row['uv_loops'] > 0 for row in bounds.values()),
          'all_texture_files_open': bool(images) and all(v['readable'] and v['relative'].startswith('//') for v in images.values()),
          'east_edge_250': abs(bounds[roads[-1]]['extent_enu_m'][0][1]-250.) < .001}
out.write_text(json.dumps({'file': Path(bpy.data.filepath).name, 'version': bpy.app.version_string,
                           'checks': checks, 'mesh': bounds, 'images': images, 'tree_bases_enu':bases}, indent=1)+'\n')
print('EAST_SEAM_SOURCE', json.dumps(checks))
if not all(checks.values()): raise RuntimeError('Source check failed')
