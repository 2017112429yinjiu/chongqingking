"""Check the imported-format foundation against the house plan and the actual triangulated ground."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from shapely.geometry import Point, Polygon

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "east_road_seam"))
from source_mesh import Glb


def height(triangles, xy):
    xy = np.asarray(xy)
    points = triangles[:, :, :2]
    nearby = (points.min(axis=1) <= xy + .0002).all(axis=1) & (points.max(axis=1) >= xy - .0002).all(axis=1)
    faces = triangles[nearby]
    a = faces[:, 0]
    b, c = faces[:, 1] - a, faces[:, 2] - a
    d = xy - a[:, :2]
    det = b[:, 0] * c[:, 1] - b[:, 1] * c[:, 0]
    valid = np.abs(det) > 1e-8
    denom = np.where(valid, det, 1)
    u = (d[:, 0] * c[:, 1] - d[:, 1] * c[:, 0]) / denom
    v = (b[:, 0] * d[:, 1] - b[:, 1] * d[:, 0]) / denom
    valid &= (u >= -.0001) & (v >= -.0001) & (u + v <= 1.0001)
    assert valid.any(), xy
    return float((a[:, 2] + u * b[:, 2] + v * c[:, 2])[valid].max())


def signature(glb, node):
    rows = []
    for part in glb.model["meshes"][glb.nodes[node]["mesh"]]["primitives"]:
        slots = dict(part["attributes"], indices=part["indices"])
        rows.append([glb.model["materials"][part["material"]]["name"],
                     {name: sha256(glb.array(index).tobytes()).hexdigest() for name, index in slots.items()}])
    return rows


def compare(parent, exported, control):
    old, new = Glb(parent), Glb(exported)
    name = "COL_Dec03_EastOchrePlinth"
    assert new.nodes.keys() - old.nodes.keys() == {name}
    same = [n for n in old.nodes if "mesh" in old.nodes[n] and signature(old,n) == signature(new,n)]
    assert len(same) == sum("mesh" in node for node in old.nodes.values())
    data = json.loads(Path(control).read_bytes())
    house = data["footprints"]["Context_809889603_plaster_ochre"]
    footprint = Polygon(house["en"])
    ground = np.asarray(data["vertices_enu"])[np.asarray(data["faces"])]
    lo = np.array(footprint.bounds[:2]) - 1.
    hi = np.array(footprint.bounds[2:]) + 1.
    ground = ground[((ground[:,:,:2].max(axis=1) >= lo) & (ground[:,:,:2].min(axis=1) <= hi)).all(axis=1)]
    (mat, vertices, indices, uvs), = new.surfaces(name)
    assert uvs is not None and len(uvs) == len(vertices)
    unique, ids = np.unique(np.round(vertices, 4), axis=0,return_inverse=True)
    tris = ids[indices].reshape(-1,3)
    edges = Counter(tuple(sorted((int(a),int(b)))) for f in tris for a,b in zip(f,np.roll(f,-1)))
    assert set(edges.values()) == {2}
    cap = vertices[:,2].max()
    below = [height(ground,p[:2])-p[2] for p in unique if p[2]<cap-.05]
    # Mid-edge checks also test the interpolation across the original triangulation.
    for a,b in edges:
        p,q = unique[a], unique[b]
        if max(p[2],q[2]) < cap-.05:
            mid = (p+q)/2
            below.append(height(ground,mid[:2])-mid[2])
    contains = all(footprint.covers(Point(p[:2])) for p in unique)
    assert contains and min(below) > .17
    return {"old_mesh_count":len(same),"unchanged_original_meshes":same,"added":name,"triangle_count":len(tris),
            "mesh_edges":len(edges),"open_or_nonmanifold_edges":sum(n!=2 for n in edges.values()),
            "all_vertices_within_original_footprint":contains,"all_top_within_house_m":float(cap-house["base"]),
            "toe_vertices_and_edge_midpoints":len(below),"minimum_burial_m":float(min(below)),
            "maximum_burial_m":float(max(below)),"material":mat,"uv_bounds":[uvs.min(axis=0).tolist(),uvs.max(axis=0).tolist()],
            "controls":str(Path(control).name),"result_glb_sha256":sha256(Path(exported).read_bytes()).hexdigest()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent_glb","candidate_glb","support","output"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    result=compare(args.parent_glb,args.candidate_glb,args.support)
    args.output.write_text(json.dumps(result,indent=1,ensure_ascii=False)+"\n")
    print(result["unchanged_original_meshes"], result["minimum_burial_m"], result["open_or_nonmanifold_edges"])
