"""Measure the hard paving clearance from the retained trunk using the final GLB triangles."""
from pathlib import Path
import argparse
import json
import sys

import numpy as np
from shapely import union_all
from shapely.geometry import LineString, Point, Polygon

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent / "east_road_seam"))
from source_mesh import Glb


def measure(model, plan):
    tree = plan["retained_tree"]
    root = Point(tree["trunk_en"])
    route = LineString(plan["walk_route_en"][2:5])
    center = route.interpolate(route.project(root))
    across = np.array([root.x-center.x,root.y-center.y]) / root.distance(center)
    axis = np.array(root.coords[0])
    section = LineString([axis-across*3,axis+across*3])
    surfaces = {}
    for name,vertices,ids,_ in Glb(model).surfaces("COL_GuocoLow_PublicReturnFlags"):
        faces = [Polygon(tri[:,:2]) for tri in vertices[ids] if abs(np.cross(tri[1]-tri[0],tri[2]-tri[0])[2])>.0000002]
        if faces:
            surfaces[name] = union_all(faces,grid_size=.00001)
    soil = next(p for name,p in surfaces.items() if name.endswith("permeable tree bed"))
    flags = next(p for name,p in surfaces.items() if name.endswith("jointed grey street flags"))
    lip = next(p for name,p in surfaces.items() if name.endswith("sawn grey edging"))
    stone = flags.union(lip)
    lines = stone.intersection(section)
    pieces = list(lines.geoms) if hasattr(lines,"geoms") else [lines]
    clear = max(part.length for part in pieces)
    bark_gap = root.distance(stone) - tree["trunk_radius_m"]
    assert not stone.covers(root) and root.distance(soil)>tree["trunk_radius_m"]+.05
    assert bark_gap>.22 and abs(clear-tree["level_clear_path_width_m"])<.015
    return {"mesh":tree["name"],"trunk_en":tree["trunk_en"],"runtime_cylinder_radius_m":tree["trunk_radius_m"],
            "axis_to_stone_m":root.distance(stone),"bark_clearance_to_stone_m":bark_gap,
            "axis_to_first_soil_triangle_m":root.distance(soil),"through_trunk_clear_paved_width_m":clear,
            "centerline_offset_from_trunk_m":root.distance(route),"source_opening_m":tree["soil_opening_m"]}

if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("model",type=Path)
    cli.add_argument("plan",type=Path)
    cli.add_argument("report",type=Path)
    args=cli.parse_args()
    args.report.write_text(json.dumps(measure(args.model,json.loads(args.plan.read_bytes())),indent=1)+"\n")
