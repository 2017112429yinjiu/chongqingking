"""Resolve both normal-player stalls against the retained physical gate triangles."""
import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import LineString, MultiPoint, Point

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "east_road_seam"))
from source_mesh import Glb

def closest(point, triangle):
    a,b,c = triangle
    n = np.cross(b-a,c-a)
    length_sq = n @ n
    options = []
    if length_sq > 1.e-15:
        foot = point - n * ((point-a) @ n / length_sq)
        if all(np.cross(y-x, foot-x) @ n >= -1.e-8 for x,y in ((a,b),(b,c),(c,a))):
            options.append(foot)
    for x,y in ((a,b),(b,c),(c,a)):
        v = y-x
        f = np.clip((point-x) @ v / max(1.e-15,v @ v),0,1)
        options.append(x+f*v)
    return min(options,key=lambda p:np.linalg.norm(p-point))

def analyse(report,output):
    plan = json.loads((HERE / "layout.json").read_text())
    gate = HERE.parents[3] / "project/chongqing_godot_v05/assets/district_500/jiefang-gate25-finish.glb"
    model = Glb(gate)
    basis = np.array(plan["gate_right"])-plan["gate_left"]
    basis /= np.linalg.norm(basis)
    normal = np.array([-basis[1],basis[0]])
    def st(enu):
        relative = np.array(enu[:2])-plan["gate_left"]
        return [float(relative @ basis),float(relative @ normal)]
    route = plan["original_route_en"].copy()
    route[3] = plan["public_turn_en"]
    centre = LineString(route)
    rows = json.loads(report.read_bytes())
    result = {}
    for check in rows["checks"]:
        name = check["name"]
        if name not in ("frontage_lower_out","frontage_lower_back"):
            continue
        contact = check["detail"]["stall_contacts"][0]
        east,up,z = map(float,re.findall(r"-?\d+(?:\.\d+)?",contact["position"]))
        hit = np.array([east,-z,up])
        candidates = []
        for material,vertices,indices,_ in model.surfaces(contact["mesh"]):
            for i,triangle in enumerate(vertices[indices]):
                foot = closest(hit,triangle)
                candidates.append((float(np.linalg.norm(foot-hit)),material,i,foot.tolist(),triangle.tolist()))
        err,material,i,foot,triangle = min(candidates,key=lambda item:item[0])
        assert err < .002
        result[name] = {"engine_contact": contact, "enu": hit.tolist(), "gate_st_m": st(hit), "material":material,
                        "primitive_triangle": i, "triangle_vertices_enu":triangle, "nearest_enu":foot,"residual_m":err,
                        "distance_to_public_route_m":centre.distance(Point(hit[:2]))}
    clearance = {}
    for mesh in ("COL_Jiefang25_StoneWingsAndHead","COL_Jiefang25_StreetEdgeIronRail"):
        nearest = float("inf")
        for _,vertices,indices,_ in model.surfaces(mesh):
            for tri in vertices[indices]:
                nearest = min(nearest,centre.distance(MultiPoint(tri[:,:2]).convex_hull))
        clearance[mesh] = nearest
    output.write_text(json.dumps({"contacts":result,"old_station_st":st(plan["original_route_en"][3]),
        "new_station_st":st(plan["public_turn_en"]),"entire_public_centerline_to_mesh_projection_m":clearance},
        indent=2)+"\n")

if __name__ == "__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("parent_public_streets",type=Path)
    cli.add_argument("output",type=Path)
    args=cli.parse_args()
    analyse(args.parent_public_streets,args.output)
