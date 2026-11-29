"""Measure the old and new exposed soil footprint against the upper envelope of the actual Nanqu asphalt."""
import argparse
import json
from pathlib import Path

import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

from build import ASSETS, TILE, Glb

AREA = box(99.75, -89.15, 100.65, -88.12)


def faces(mesh, name):
    rows = []
    for _, vertices, indices, _ in mesh.surfaces(name):
        tris = vertices[indices]
        for tri in tris:
            if tri[:,0].max() < AREA.bounds[0] or tri[:,0].min() > AREA.bounds[2]:
                continue
            if tri[:,1].max() < AREA.bounds[1] or tri[:,1].min() > AREA.bounds[3]:
                continue
            poly = Polygon(tri[:,:2])
            if poly.area < 1.e-10 or not poly.intersects(AREA):
                continue
            plane = np.linalg.solve(np.column_stack((tri[:,:2],np.ones(3))), tri[:,2])
            rows.append((poly,plane))
    return rows


def above_plane(polygon, plane):
    points = np.array(polygon.exterior.coords)[:-1]
    values = np.column_stack((points, np.ones(len(points)))) @ plane
    result = []
    for i, level in enumerate(values):
        prev = values[i-1]
        if (level>0)!=(prev>0):
            result.append(points[i-1]+(points[i]-points[i-1])*(-prev/(level-prev)))
        if level>0:
            result.append(points[i])
    return Polygon(result) if len(result)>=3 else Polygon()


def exposed(terrain, roads):
    result = []
    for soil, heights in terrain:
        covered, protruding = [], []
        for road, surface in roads:
            shared = soil.intersection(road)
            if shared.area > 1.e-10:
                covered.append(above_plane(shared, surface-heights))
                protruding.append(above_plane(shared, heights-surface))
        visible = unary_union(protruding).intersection(AREA).difference(unary_union(covered))
        for piece in getattr(visible, "geoms", (visible,)):
            if piece.geom_type in ("Polygon","MultiPolygon") and piece.area > 1.e-10:
                result.append(piece)
    united = unary_union(result)
    return {"m2": united.area, "en_bounds":list(united.bounds) if not united.is_empty else []}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    folder=parser.parse_args().folder
    earth=Glb(ASSETS/"district_500/east-road-seam-09b.glb")
    road=Glb(ASSETS/"chongqing_district.glb")
    lanes=faces(road,"COL_Road_1189963547_0_asphalt")+faces(earth,"COL_EastSeam_Nanqu")
    measurements={"audit_bounds_en":list(AREA.bounds),"before":exposed(faces(earth,TILE),lanes),
                  "after":exposed(faces(Glb(folder/"nanqu-wall-soil.glb"),TILE),lanes)}
    assert 0.15 < measurements["before"]["m2"] < .19 and measurements["after"]["m2"] < 1.e-8
    (folder/"visible-soil-area.json").write_text(json.dumps(measurements,indent=1)+"\n")
    print(measurements)
