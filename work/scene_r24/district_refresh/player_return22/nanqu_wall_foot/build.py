"""Retract the two measured bank surfaces into the Nanqu roadbed, retaining the signed road geometry."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "east_road_seam"))
from source_mesh import Glb
from mesh_delta import enu, fans, forms, partition, write_mesh

ASSETS = HERE.parents[3] / "project/chongqing_godot_v05/assets"
TILE = "COL_Outer500_Surface_07_03"
BANK = "R22_Bank_Outer"
BED = 9.125
# The vertical R22 seam lies at E100. Its north clipping edge is inside the measured divider.
BANK_BOX = [99.94, -89.27, 101.55, -87.95]
TILE_BOX = [99.99, -88.75, 100.47, -88.31]


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def road_cover(asset, seam):
    region = box(99.7, -89.6, 101.8, -87.6)
    road, divider = [], []
    for src, name, dest in [(asset, "COL_Road_1189963547_0_asphalt", road),
                            (seam, "COL_EastSeam_Nanqu", road), (seam, "COL_EastSeam_Splitter", divider)]:
        for _, v, ix, _ in src.surfaces(name):
            for tri in v[ix]:
                if tri[:, 2].min() < 8.8 or tri[:, 2].max() > 11.0:
                    continue
                shape = Polygon(tri[:, :2])
                if shape.area > 1e-10 and shape.intersects(region):
                    dest.append(shape)
    return unary_union(road), unary_union(road + divider)


def soil_mesh(rows, road):
    seen, triangles = set(), []
    report = {"surface_faces": {}, "changed": [], "original_local_faces": [], "whole_faces_beyond_asphalt_m2": 0}
    for slot, (_, attrs, index) in enumerate(rows):
        xyz = enu(attrs["POSITION"])
        e, n, h = xyz.T
        keep = ((e >= TILE_BOX[0]) & (e <= TILE_BOX[2]) & (n >= TILE_BOX[1]) &
                (n <= TILE_BOX[3]) & (h > BED) & (h < 9.65))
        face_ids = np.flatnonzero(keep[index].any(axis=1))
        report["surface_faces"][str(slot)] = {"total": len(index), "moved": face_ids.tolist()}
        for face in face_ids:
            tri = xyz[index[face]]
            report["original_local_faces"].append(tri.tolist())
            poly = Polygon(tri[:, :2])
            report["whole_faces_beyond_asphalt_m2"] += poly.difference(road).area
            triangles.append(poly)
        for k in np.flatnonzero(keep):
            pos = xyz[k].tolist()
            seen.add(tuple(pos))
            report["changed"].append({"surface": slot, "vertex": int(k), "before_enu": pos, "after_up": BED})
        attrs["POSITION"][keep, 1] = BED
    assert len(seen) == 5 and len(triangles) == 5, (seen, report)
    assert report["whole_faces_beyond_asphalt_m2"] < 1e-8, report
    report.update(unique_moved_positions=len(seen), moved_faces=len(triangles),
                  affected_plan_m2=unary_union(triangles).area)
    return report


def cut_bank(rows, cover):
    assert len(rows) == 1
    material, attrs, indices = rows[0]
    xyz = enu(attrs["POSITION"])
    tris = xyz[indices]
    west, south, east, north = BANK_BOX
    region = box(west, south, east, north)
    spill = region.difference(cover).area
    assert spill < 1e-6, ("cut outside the surveyed carriageway and divider", spill)
    possible = ((tris[:, :, 0].max(axis=1) >= west) & (tris[:, :, 0].min(axis=1) <= east) &
                (tris[:, :, 1].max(axis=1) >= south) & (tris[:, :, 1].min(axis=1) <= north) &
                (tris[:, :, 2].max(axis=1) > BED))
    changes, new_values = {}, {attr: [] for attr in attrs}
    first = len(xyz)
    stats = []
    for face in np.flatnonzero(possible):
        ix = indices[face]
        tri = xyz[ix]
        e, n, h = tri.T
        remaining = list(np.eye(3))
        outside = []
        for plane in [e-west, east-e, n-south, north-n, h-BED]:
            if not remaining:
                break
            remaining, cut = partition(remaining, plane)
            outside.extend(fans(cut, tri))
        inside = list(fans(remaining, tri))
        if not inside:
            continue
        replacement = []
        def add(weights, floor):
            raw = weights @ attrs["POSITION"][ix]
            if floor:
                raw[:, 1] = BED
            if np.linalg.norm(np.cross(raw[1]-raw[0], raw[2]-raw[0])) < 1e-9:
                return
            i = first + len(new_values["POSITION"])
            replacement.append([i, i+1, i+2])
            new_values["POSITION"].extend(raw)
            normals = weights @ attrs["NORMAL"][ix]
            if floor:
                normals[:] = [0., 1., 0.]
            else:
                normals /= np.maximum(np.linalg.norm(normals, axis=1)[:, None], 1.e-12)
            new_values["NORMAL"].extend(normals)
            new_values["TEXCOORD_0"].extend(weights @ attrs["TEXCOORD_0"][ix])
        for weights in outside:
            add(weights, False)
        for weights in inside:
            add(weights, True)
        changes[int(face)] = replacement
        xyz_inside = np.vstack([weights @ tri for weights in inside])
        stats.append({"original_face":int(face),"before_enu":tri.tolist(),"new_faces":len(replacement),
                      "retracted_bounds_enu":[xyz_inside.min(axis=0).tolist(),xyz_inside.max(axis=0).tolist()]})
    assert changes and len(changes) < 20
    new_attrs = {key: np.concatenate([old, np.asarray(new_values[key], dtype=old.dtype)], axis=0)
                 for key, old in attrs.items()}
    rebuilt = []
    for i, original in enumerate(indices):
        if i in changes:
            rebuilt.extend(changes[i])
        else:
            rebuilt.append(original)
    faces = np.asarray(rebuilt, dtype=np.uint32 if len(new_attrs["POSITION"]) > 65535 else indices.dtype)
    rows[0] = material, new_attrs, faces
    return {"original_faces":len(indices), "untouched_faces":len(indices)-len(changes),
            "result_faces":len(faces), "original_vertices":first, "added_vertices":len(new_values["POSITION"]),
            "retained_original_vertex_bytes":all(np.array_equal(a, new_attrs[k][:first]) for k,a in attrs.items()),
            "cut_footprint_outside_road_or_divider_m2":spill,"volume_bounds_en":BANK_BOX,
            "roadbed_up_m":BED,"modified":stats}


def build(folder):
    folder.mkdir(parents=True, exist_ok=True)
    assets = {"seam":ASSETS/"district_500/east-road-seam-09b.glb","core":ASSETS/"chongqing_district.glb",
              "river":ASSETS/"river_r22/river_context.glb"}
    seam, core, river = [Glb(assets[key]) for key in ("seam","core","river")]
    asphalt, cover = road_cover(core, seam)
    soil = forms(seam, TILE)
    visual_bank = forms(river, BANK)
    soil_report = soil_mesh(soil, asphalt)
    bank_report = cut_bank(visual_bank, cover)
    reference = {}
    footprint = box(99.65, -89.03, 100.65, -87.75)
    for src, name in [(core,"COL_Road_1189963547_0_asphalt"), (seam,"COL_EastSeam_SplitterWall")]:
        reference[name] = [tri.tolist() for _, v, ix, _ in src.surfaces(name) for tri in v[ix]
                           if Polygon(tri[:, :2]).intersects(footprint)]
    result = {"units":"metres, east / north / up","input_sha256":{k:digest(v) for k,v in assets.items()},
              "reference_faces_enu":reference,
              "roadbed_up_m":BED, "colliding_soil":soil_report, "render_only_bank":bank_report}
    for name, parts, stem in [(TILE,soil,"soil"),(BANK,visual_bank,"bank")]:
        path = folder/("nanqu-wall-"+stem+".glb")
        write_mesh(path,name,parts)
        reread = forms(Glb(path),name)
        assert len(reread) == len(parts)
        for (a,b,c),(x,y,z) in zip(parts,reread):
            assert a == x and np.array_equal(c,z) and all(np.array_equal(v,y[k]) for k,v in b.items())
        result[stem+"_glb"]={"bytes":path.stat().st_size,"sha256":digest(path)}
    (folder/"construction.json").write_text(json.dumps(result, indent=1)+"\n")
    print("measured soil",len(soil_report["changed"]),"vertex entries",soil_report["moved_faces"],"faces")
    print("bank",len(bank_report["modified"]),"local faces out of",bank_report["original_faces"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    build(parser.parse_args().output)
