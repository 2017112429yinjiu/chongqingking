"""Pack editor previews of the three linked project PBR finishes into the editable grading source."""
from pathlib import Path
import sys,json,bpy

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parents[3]/'project/chongqing_godot_v05'
LABELS=('R066 damp ashlar','R066 light cut stone','R066 grey flags')

def bind_source(out):
    spec=json.loads((PROJECT/'assets/district_500/dec03-campus.json').read_bytes())
    previews=out/'source-materials'
    previews.mkdir(exist_ok=True)
    def image_for(path,channel):
        actual=PROJECT/path.removeprefix('res://')
        prev=previews/(actual.stem+'-editor.png')
        image=bpy.data.images.load(str(actual),check_existing=False)
        if channel!='color':image.colorspace_settings.name='Non-Color'
        image.scale(384,384)
        image.filepath_raw=str(prev)
        image.file_format='PNG'
        image.save()
        image.pack()
        return image
    for label in LABELS:
        material=bpy.data.materials[label]
        material.use_nodes=True
        graph=material.node_tree;shader=graph.nodes.get('Principled BSDF')
        color=graph.nodes.new('ShaderNodeTexImage')
        color.image=image_for(spec['surface_textures'][label],'color')
        tint=graph.nodes.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1.
        tint.inputs[2].default_value=(*spec['surface_tints'][label],1)
        graph.links.new(color.outputs['Color'],tint.inputs[1])
        graph.links.new(tint.outputs[0],shader.inputs['Base Color'])
        normal_path,rough_path,_,strength,*extra=spec['pbr_maps'][label]
        normal=graph.nodes.new('ShaderNodeTexImage');normal.image=image_for(normal_path,'normal')
        decoder=graph.nodes.new('ShaderNodeNormalMap');decoder.inputs['Strength'].default_value=strength
        graph.links.new(normal.outputs['Color'],decoder.inputs['Color']);graph.links.new(decoder.outputs['Normal'],shader.inputs['Normal'])
        rough=graph.nodes.new('ShaderNodeTexImage');rough.image=image_for(rough_path,'rough')
        graph.links.new(rough.outputs['Color'],shader.inputs['Roughness'])
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'one-campus-grade.blend'),compress=True)

if __name__=='__main__':
    bind_source(Path(sys.argv[-1]).resolve())
