"""Verify the published glTF buffers directly against the two unmodified signed donors."""
import argparse
import json
from pathlib import Path

import numpy as np
from build import ASSETS, TILE, BANK, Glb, forms


def audit(folder):
    plan=json.loads((folder/"construction.json").read_bytes())
    proof={}
    for label,owner,donor in [("soil",TILE,ASSETS/"district_500/east-road-seam-09b.glb"),
                             ("bank",BANK,ASSETS/"river_r22/river_context.glb")]:
        before=forms(Glb(donor),owner)
        after=forms(Glb(folder/("nanqu-wall-"+label+".glb")),owner)
        assert len(before)==len(after)
        slots=[]
        for s,((name,old,itr),(new_name,new,jtr)) in enumerate(zip(before,after)):
            assert name==new_name
            size=len(old["POSITION"])
            assert all(old[key].tobytes()==new[key][:size].tobytes() for key in ("NORMAL","TEXCOORD_0"))
            if label=="soil":
                assert np.array_equal(itr,jtr)
                assert np.array_equal(old["POSITION"][:,[0,2]],new["POSITION"][:,[0,2]])
                changed=np.flatnonzero(old["POSITION"][:,1]!=new["POSITION"][:,1]).tolist()
                expected=[row["vertex"] for row in plan["colliding_soil"]["changed"] if row["surface"]==s]
                assert changed==expected and len(new["POSITION"])==size
                active=np.isin(itr,changed).any(axis=1)
                slots.append({"surface":s,"original_vertices":size,"changed_only_in_up":changed,
                              "untouched_triangles":int((~active).sum()),"same_indices":True,"original_uv_and_normals_exact":True})
            else:
                assert np.array_equal(old["POSITION"],new["POSITION"][:size])
                cut=[q["original_face"] for q in plan["render_only_bank"]["modified"]]
                mask=np.ones(len(itr),dtype=bool);mask[cut]=False
                remaining=jtr[(jtr<size).all(axis=1)]
                assert np.array_equal(remaining,itr[mask])
                slots.append({"surface":s,"all_original_vertex_channels_exact":True,
                              "original_vertices":size,"original_faces":len(itr),"untouched_triangles":len(remaining),
                              "reworked_original_faces":cut, "newly_indexed_triangles":len(jtr)-len(remaining)})
        proof[label]=slots
    (folder/"protected-source-arrays.json").write_text(json.dumps(proof,indent=1)+"\n")
    print({key:sum(s["untouched_triangles"] for s in slots) for key,slots in proof.items()})


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    audit(parser.parse_args().folder)
