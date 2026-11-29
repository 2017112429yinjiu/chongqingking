"""Blender 4.3.2. Editable measured residential road and its local terrain cut, in metres."""
from pathlib import Path
import sys, json, gzip
import bpy
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'east_road_seam'))
from build import make_object, texture

STEM='residential-734116595'
def main(folder):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system='METRIC'
    data=json.loads(gzip.decompress((folder/'formation.json.gz').read_bytes()))
    notes=json.loads((folder/'formation-report.json').read_bytes())
    control=json.loads((HERE/'controls.json').read_bytes())
    profile=notes['profile']
    rows=profile['centres_and_edges']
    sources={'COL_Residential734_Road':'COL_Road_734116595_0_asphalt','COL_Residential734_Flags':'COL_Road_734116595_0_pavement',
             'COL_Residential734_Kerb':'COL_Road_734116595_0_curb_concrete'}
    for name,geometry in data.items():make_object(name,geometry)
    controls=bpy.data.collections.new('Measured road and footpath junctions')
    bpy.context.scene.collection.children.link(controls)
    for name,pos in [('Eastern original section',control['old_road_centre_enu']),('Footpath node 6875055527',min(rows,key=lambda r:abs(r['s']-profile['mapped_footpath_station_m']))['axis_enu']),('Zhongxing node 6875055485',rows[-1]['axis_enu'])]:
        ob=bpy.data.objects.new(name,None);controls.objects.link(ob)
        ob.location=pos;ob.empty_display_type='CIRCLE';ob.empty_display_size=.45
    for img in bpy.data.images:
        if img.filepath and img.source=='FILE':img.filepath=bpy.path.relpath(img.filepath,start=str(HERE))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(folder/(STEM+'.blend')),compress=True,relative_remap=False)
    bpy.ops.export_scene.gltf(filepath=str(folder/(STEM+'.glb')),export_format='GLB',export_image_format='NONE',export_lights=False,export_cameras=False)
    def station(m):return min(rows,key=lambda r:abs(r['s']-m))['axis_enu']
    def look(p):return [p[0],p[1],p[2]+1.43]
    foot=profile['public_crossing']
    shoulder='East seam Shoulder';ground='leaf_scattered_gravel'
    plan={'new_meshes':[name for name in data if name not in notes['replacements']],'replacement_meshes':list(notes['replacements']),
          'retired_objects':[],'material_donors':sources,'receiving_ground_material':'COL_Residential734_Mouth',
          'surface_textures':{shoulder:'res://assets/'+texture(ground,'diff').name},
          'pbr_maps':{shoulder:['res://assets/'+texture(ground,'nor_gl').name,'res://assets/'+texture(ground,'rough').name,False,.78]},
          'footpath_crossing':foot,'player_points':{'residential734':[station(1.),look(station(14.))],'residential734-return':[station(28.),look(station(15.))],
               'residential734-footpath':[foot[0],look(foot[4])]}}
    (folder/(STEM+'.json')).write_text(json.dumps(plan,indent=1)+'\n')
    print('RESIDENTIAL_734_EXPORTED',list(data),profile['length_m'])
if __name__=='__main__':main(Path(sys.argv[sys.argv.index('--')+1]).resolve())
