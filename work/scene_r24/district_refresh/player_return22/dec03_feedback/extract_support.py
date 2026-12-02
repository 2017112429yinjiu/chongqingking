"""Recover the build controls from a full-detail measurement of parent 2467cc84."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "east_road_seam"))
from source_mesh import Glb

REGIONS = ((-98, 123, -38, 201), (9, 145, 101, 245), (-167, 140, -122, 193),
           (70, 92, 134, 156), (-222, 119, -193, 153))
WEST = ((-222, 119, -193, 153), (-167, 140, -149.5, 193))


def triangles(owner, buffer):
    for surface in owner["surfaces"]:
        if "offset" not in surface:
            continue
        count = surface["vertices"]
        offset = surface["offset"]
        points = np.ndarray((count, 3), "<f4", buffer, offset)
        count_indices = surface["tri_indices"]
        if count_indices:
            indices = np.ndarray((count_indices // 3, 3), "<i4", buffer, offset + count * 12)
        else:
            indices = np.arange(count).reshape(-1, 3)
        enu = points[:, [0, 2, 1]].copy()
        enu[:, 1] *= -1
        yield surface["mat"], enu, indices


def select(vertices, indices, regions):
    faces = vertices[indices]
    lo = faces[:, :, :2].min(axis=1)
    hi = faces[:, :, :2].max(axis=1)
    overlaps = np.zeros(len(faces), dtype=bool)
    for west, south, east, north in regions:
        overlaps |= (lo[:, 0] < east) & (lo[:, 1] < north) & (hi[:, 0] > west) & (hi[:, 1] > south)
    return faces[overlaps].tolist()


def recover(measured, project):
    owners = json.loads((measured / "owners.json").read_bytes())
    buffer = np.memmap(measured / "geometry.bin", dtype="u1", mode="r")
    ground = []
    footprints = {}
    wall_edges = []
    for owner in owners:
        name = owner["path"].split("/")[-1]
        if name.startswith("COL_Outer500_Surface_"):
            for _, vertices, indices in triangles(owner, buffer):
                ground.extend(select(vertices, indices, REGIONS))
        elif name.startswith("COL_Terrain_200m_"):
            # The southern tip of the measured eastern house crosses the original 200 m boundary.
            for _, vertices, indices in triangles(owner, buffer):
                ground.extend(select(vertices, indices, ((85.0, 96.0, 98.0, 100.02),)))
        elif name in ("Context_809889603_plaster_ochre", "Context_authored_4_2_plaster_grey"):
            for _, vertices, indices in triangles(owner, buffer):
                faces = vertices[indices]
                floor = float(vertices[:, 2].min())
                flat = faces[(abs(faces[:, :, 2] - floor) < .002).all(axis=1)]
                if len(flat):
                    plan = unary_union([Polygon(face[:, :2]) for face in flat])
                    footprints[name] = {"base": round(floor, 5),
                                        "en": np.array(plan.exterior.coords).round(4).tolist()}
        elif name.endswith("Retaining_and_boundaries"):
            for material, vertices, indices in triangles(owner, buffer):
                if "Coursed" not in material:
                    continue
                for face in vertices[indices]:
                    xy, index = np.unique(np.round(face[:, :2], 4), axis=0, return_inverse=True)
                    if len(xy) != 2:
                        continue
                    a, b = xy
                    if not (16 < a[0] < 81 and 160 < a[1] < 191 and np.linalg.norm(b - a) > .28):
                        continue
                    levels = [[round(float(z), 4) for z in face[index == i, 2]] for i in (0, 1)]
                    wall_edges.append([a.tolist(), b.tolist(), *levels])

    district = project / "assets/district_500"
    base = Glb(district / "outer_district.glb")
    interior = Glb(district / "interior_terrain.glb")
    for tile in ("COL_Outer500_Surface_00_07", "COL_Outer500_Surface_00_08",
                 "COL_Outer500_Surface_01_07", "COL_Outer500_Surface_01_08"):
        source = interior if tile in interior.nodes else base
        for _, vertices, indices, _ in source.surfaces(tile):
            ground.extend(select(vertices, indices, WEST))
    vertices, index = np.unique(np.round(np.array(ground), 4).reshape(-1, 3), axis=0, return_inverse=True)
    return {"source": "2467cc84 normal assembled terrain, west outside inventory uses installed interior_terrain.glb replacements and original outer_district.glb surface triangles",
            "vertices_enu": vertices.tolist(), "faces": index.reshape(-1, 3).tolist(),
            "footprints": footprints, "wall_edges": wall_edges}


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    for field in ("measurement", "project", "output"):
        args.add_argument(field, type=Path)
    args = args.parse_args()
    controls = recover(args.measurement, args.project)
    args.output.write_text(json.dumps(controls, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"{len(controls['faces'])} triangles, {len(controls['wall_edges'])} wall edges")
