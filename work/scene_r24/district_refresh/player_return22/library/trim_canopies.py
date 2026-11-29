"""Reopen the original school trees and trim branches entering the occupied timber volume."""
from pathlib import Path
import sys
import json
import re
import bpy
import numpy as np

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'rooms'))
from build_rooms import G, SCENE, Region, coordinates, delete_faces, read


def run(dest):
    spec=next(b for b in read(G/'historic_courts.json')['buildings'] if b['id']=='jinma_classrooms')
    ring=np.array(spec['ring'])
    # Edge inward normals for the registered masonry perimeter; sign works in either winding.
    edge=np.roll(ring,-1,axis=0)-ring
    normal=np.stack((-edge[:,1],edge[:,0]),axis=1)
    normal/=np.linalg.norm(normal,axis=1)[:,None]
    center=ring.mean(axis=0)
    normal*=np.sign(((center-ring)*normal).sum(axis=1))[:,None]
    low=spec['floor']-.10
    high=spec['floor']+spec['height_to_eaves']+1.35
    scope=Region('school-canopies')
    audit={}
    for t in (1,2):
        for label,part in [('Tree',0),('Tree',1),('Tree',2),('Crown',1),('Crown',2)]:
            name=f'Court_Jinma_{label}_{t}_{part}'
            tree=scope.donor(SCENE/'shancheng_courts/delivery_courts.blend',name)
            tree.data=tree.data.copy()
            def mask():
                xyz=coordinates(tree)
                d=(xyz[:,:2,None]-ring.T[None,:,:])*normal.T[None,:,:]
                plane=np.column_stack((d.sum(axis=1)+.22,xyz[:,2]-low,high-xyz[:,2]))
                loops=np.empty(len(tree.data.loops),dtype=np.int32)
                tree.data.loops.foreach_get('vertex_index',loops)
                starts=np.empty(len(tree.data.polygons),dtype=np.int32)
                tree.data.polygons.foreach_get('loop_start',starts)
                # Reject disjoint leaf cards; leave every courtyard-facing root and exterior branch.
                return (np.maximum.reduceat(plane[loops],starts)>=0).all(axis=1)
            removed=delete_faces(tree,mask())
            audit[name]={'removed_faces':removed,'remaining_envelope_intersections':int(mask().sum())}
            assert not audit[name]['remaining_envelope_intersections']
            if removed:
                scope.borrowed[name]={mat.name: re.sub(r"\.\d{3}$","",mat.name) for mat in tree.data.materials}
            else:
                scope.replacement.remove(tree)
                bpy.data.objects.remove(tree,do_unlink=True)
    assert sum(n["removed_faces"] for n in audit.values()) > 0, "No canopy geometry intersected the school"
    scope.save(dest)
    (dest/'clearance.json').write_text(json.dumps({'ring_en':spec['ring'],'h_m':[low,high],'side_margin_m':.22,
        'source_roots':read(G/'historic_courts.json')['school_trees'],'objects':audit},indent=2)+'\n')


if __name__=='__main__':
    run(Path(sys.argv[sys.argv.index('--')+1]).resolve())
