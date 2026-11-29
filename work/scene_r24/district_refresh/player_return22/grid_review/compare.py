"""Compare fixed native rays, matrices and continuous exterior walks at the three reported grid sites."""
import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image


def read(path):
    return json.loads(path.read_bytes())


def mesh_name(hit):
    parts = hit.get("owner", "").split("/")
    return parts[-2] if len(parts) > 1 and parts[-1] == "CQ_StaticCollision" else parts[-1]


def contains_roof(ray, bounds):
    if not ray["visible"]:
        return False
    hit = ray["visible"][0]
    return mesh_name(hit) == "Outer500_Facades_and_storefronts" and all(
        a-.005 <= v <= b+.005 for v, a, b in zip(hit["at_enu"], *bounds))


def pos_signature(view):
    return np.asarray([view["view_columns"], view["projection_columns"]], dtype=float)


def native_pixel_evidence(before, after):
    old = {r["id"]: r for r in read(before / "matrices.json")}
    records = {}
    for r in read(after / "matrices.json"):
        name = r["id"]
        parent = old[name]
        assert parent["pixels"] == r["pixels"] == [1280, 720]
        delta = float(np.max(np.abs(pos_signature(r) - pos_signature(parent))))
        assert delta < 1e-6, (name, delta)
        paths = [p / (name + ".png") for p in (before, after)]
        a, b = [np.asarray(Image.open(p).convert("RGB"), dtype=np.int16) for p in paths]
        diff = np.max(np.abs(b-a), axis=2)
        record = {"matrix_max_abs": delta, "changed_over_12": int((diff > 12).sum()),
                  "sha256": [hashlib.sha256(p.read_bytes()).hexdigest() for p in paths]}
        if name == "07-board-and-road":
            record["reported_pixel_xy"] = [557, 192]
            record["reported_pixel_before_after"] = [image[192,557].tolist() for image in (a,b)]
            patch = diff[173:207, 531:582]
            record["board_patch_xyxy"] = [531,173,582,207]
            record["board_patch_pixels_over_12"] = int((patch > 12).sum())
            # Bounds include the photographed right-hand gravel/paving edge and exclude the roof and sky.
            verge = diff[395:700, 670:1000]
            record["foreground_rectangle_xyxy"] = [670,395,1000,700]
            record["foreground_pixels_over_12"] = int((verge > 12).sum())
            record["foreground_rectangle_pixels"] = verge.size
            record["foreground_mean_channel_difference"] = float(np.abs(b[395:700,670:1000]-a[395:700,670:1000]).mean())

        records[name] = record
    return records


def route_summary(directory, polygon):
    routes = []
    for r in read(directory / "exterior-walks.json")["routes"]:
        row = dict(site=r["id"], start_available="start" in r)
        routes.append(row)
        if "start" not in r:
            continue
        row.update(out_complete=r["out_complete"], out_goals=r["out_goals"],
                   requested_goals=len(r["plan_en"])-1,
                   return_start_gap_m=r["return_start_gap_m"],
                   start_foot_enu=r["start"]["foot_enu"], turn_foot_enu=r["turn"]["foot_enu"])
        for key in ("outward","return"):
            row[key+"_m"] = sum(a["movement"]["distance_m"] for a in r[key])
            stops = [s for a in r[key] for s in a["movement"]["stall_contacts"]]
            if stops: row[key+"_contacts"] = stops
        if r["id"].startswith("05"):
            xy = row["turn_foot_enu"][:2]
            row["turn_signed_distance_to_osm704006725_m"] = boundary_distance(xy, polygon)
            row["min_signed_distance_over_samples_m"] = min(
                boundary_distance(s["foot_enu"][:2], polygon) for s in r["samples"])
    return routes


def boundary_distance(point, polygon):
    """Distance to the mapped podium boundary: negative only for interior points."""
    x, y = point
    inside = False
    distances = []
    for a, b in zip(polygon, polygon[1:] + polygon[:1]):
        dx, dy = b[0]-a[0], b[1]-a[1]
        t = max(0, min(1, ((x-a[0])*dx + (y-a[1])*dy)/(dx*dx + dy*dy)))
        distances.append(math.hypot(x-a[0]-t*dx, y-a[1]-t*dy))
        if (a[1]>y) != (b[1]>y) and x < a[0] + (y-a[1])*dx/dy:
            inside = not inside
    return min(distances)*(-1 if inside else 1)


def compare(args):
    before, after = [read(d / "grid-owner-and-contact.json") for d in (args.parent_rays,args.new_rays)]
    bounds = read(args.roof_record)["bounds_enu_m"]
    a, b = [docs["views"]["07-board-and-road"]["rays"] for docs in (before,after)]
    assert [r["pixel01"] for r in a] == [r["pixel01"] for r in b]
    old = [i for i,ray in enumerate(a) if contains_roof(ray,bounds)]
    new = [i for i,ray in enumerate(b) if contains_roof(ray,bounds)]
    assert 0 in old and not new, (old, new)
    foreground = []
    for n in (3,4,5):
        p, q = a[n], b[n]
        assert mesh_name(p["physical"]) == mesh_name(q["physical"]) == "COL_Terrain_200m_pavement"
        movement = math.dist(p["physical"]["at_enu"], q["physical"]["at_enu"])
        assert movement < .002
        foreground.append({"pixel01": q["pixel01"], "contact_enu": q["physical"]["at_enu"],
                           "normal_enu": q["physical"]["normal_enu"], "change_m": movement})
    reg = Path(__file__).resolve().parents[2] / "street_groups/xingchen/registration.json"
    polygon = read(reg)["ways"]["704006725"]["east_north"]
    result = {"section_counts": {k: len(v) for k,v in after["sections"].items()},
              "board": {"old_ray_hits":len(old), "new_ray_hits":len(new), "rays":len(a),
                        "marked_first_hit_old":a[0]["visible"][0],
                        "marked_first_hit_new":b[0]["visible"][:1], "foreground":foreground},
              "05_seed_signed_distance_to_704006725_m":boundary_distance([197.936,-160.498],polygon),
              "parent_external_walks":route_summary(args.parent_walks, polygon),
              "candidate_external_walks":route_summary(args.new_walks, polygon),
              "fixed_frames": native_pixel_evidence(args.parent_images, args.new_images)}
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=1) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent-rays","new-rays","parent-walks","new-walks","parent-images",
                 "new-images","roof-record","output"):
        parser.add_argument("--" + name,type=Path,required=True)
    compare(parser.parse_args())
