"""Give the editable road increment its registered position and linked, already-published market context."""
from pathlib import Path
import json,sys
import bpy
from mathutils import Matrix,Vector
HERE=Path(__file__).resolve().parent
STREETS=HERE.parents[1]/'street_groups'
ASSETS=HERE.parents[3]/'project/chongqing_godot_v05/assets/district_500'
MARKET=STREETS/'zhongxing/collectibles/collectibles-market.blend'
def read(path):return json.loads(path.read_bytes())
def link_objects(library,names):
    with bpy.data.libraries.load(str(library),link=True) as (available,requested):
        missing=set(names)-set(available.objects)
        if missing:raise ValueError((library,missing))
        requested.objects=list(names)
    return requested.objects
def main():
    out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
    p=read(ASSETS/'zhongxing-r002.json')
    x,y=p['facade_axis_en']
    transform=Matrix(((y,x,0),(-x,y,0),(0,0,1))).to_4x4()
    transform.translation=Vector((*p['join_to_arcade_en'],p['hall_vertical_offset_m']))-transform.to_3x3()@Vector((*p['original_bay_en'],0))
    trimmed=p['borrowed_materials']
    names=sorted({name for slots in trimmed.values() for name in slots.values()})
    with bpy.data.libraries.load(str(MARKET),link=True) as (src,dst):dst.materials=names
    originals={mat.name:mat for mat in dst.materials}
    for name,aliases in trimmed.items():
        obj=bpy.data.objects[name];obj.matrix_world=transform@obj.matrix_world
        for slot in obj.material_slots:slot.material=originals[aliases[slot.material.name]]
    base=read(ASSETS/'collectibles-market.json');stalls=read(ASSETS/'market-stall-row.json');arcade=read(ASSETS/'zhongxing-arcade10.json')
    groups=[
        ('Registered housing',MARKET,[s for s in base['new_meshes'] if s in ('Huihuigou_Registered_Tower_Outlines','Huihuigou_Recessed_Balconies')],Matrix.Identity(4)),
        ('Repositioned hall',MARKET,[s for s in base['new_meshes'] if s not in trimmed and s not in ('Huihuigou_Registered_Tower_Outlines','Huihuigou_Recessed_Balconies','COL_Huihuigou_MarketFurnishings')],transform),
        ('Current market stock',STREETS/'zhongxing/collectibles/stall_row/stall-row.blend',stalls['replacement_meshes']+stalls['new_meshes'],transform),
        ('Registered arcade and stop',STREETS/'zhongxing_arcade10/zhongxing-arcade10.blend',arcade['new_meshes'],Matrix.Identity(4))]
    for label,library,names,delta in groups:
        collection=bpy.data.collections.new(label);bpy.context.scene.collection.children.link(collection)
        for linked in link_objects(library,names):
            obj=bpy.data.objects.new('Context '+linked.name,linked.data)
            collection.objects.link(obj);obj.matrix_world=delta@linked.matrix_world
    for library in bpy.data.libraries:
        library.filepath=bpy.path.relpath(bpy.path.abspath(library.filepath),start=str(HERE))
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active;space.region_3d.view_distance=56;space.region_3d.view_location=(233,176,52)
    bpy.data.orphans_purge(do_recursive=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
    print('CQ_R002_EDITABLE',sum(len(c.objects) for c in bpy.context.scene.collection.children),'objects,',len(bpy.data.libraries),'libraries')
if __name__=='__main__':main()
