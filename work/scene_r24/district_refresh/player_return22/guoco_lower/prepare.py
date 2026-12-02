"""Build the two public paving returns from the published gate, road and terrain meshes."""
from pathlib import Path
import argparse
import json
import math
import sys

import numpy as np
from shapely import STRtree, constrained_delaunay_triangles, get_parts, union_all
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import nearest_points

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "east_road_seam"))
from source_mesh import Glb

ASSETS = HERE.parents[3] / "project/chongqing_godot_v05/assets/district_500"
GATE = "jiefang-gate25-finish.glb"
TERRAIN = ("COL_Outer500_Surface_08_02", "COL_Outer500_Surface_08_03")
PROTECTED = {
    GATE: ("COL_Jiefang25_JoinedFlags", "COL_Jiefang25_RegisteredStoneSteps"),
    "jiefang-public-02-24-25-26.glb": ("COL_Jiefang25_PublicFlags",),
    "east-road-seam-09b.glb": ("COL_EastSeam_Walkway", "COL_EastSeam_Kerb", "COL_EastSeam_Jiefang"),
}


def read_surfaces(filename, names, region):
    model = Glb(ASSETS / filename)
    lo_x, lo_y, hi_x, hi_y = region.bounds
    result = []
    for name in names:
        for _, vertices, indices, _ in model.surfaces(name):
            tris = vertices[indices]
            minimum = tris[:, :, :2].min(axis=1)
            maximum = tris[:, :, :2].max(axis=1)
            in_box = ((maximum[:, 0] >= lo_x) & (minimum[:, 0] <= hi_x)
                      & (maximum[:, 1] >= lo_y) & (minimum[:, 1] <= hi_y))
            for triangle in tris[in_box]:
                normal = np.cross(triangle[1]-triangle[0], triangle[2]-triangle[0])
                if normal[2] <= .65 * np.linalg.norm(normal) or normal[2] < .000001:
                    continue
                poly = Polygon(triangle[:, :2])
                if not poly.intersects(region):
                    continue
                plane = np.linalg.solve(np.column_stack((triangle[:, :2], np.ones(3))), triangle[:, 2])
                result.append((name, poly, plane))
    return result


def prepare():
    settings = json.loads((HERE / "layout.json").read_bytes())
    route = list(settings["original_route_en"])
    route[3] = settings["public_turn_en"]
    centre = LineString(route[2:5])
    half = settings["street_width_m"] / 2
    full = centre.buffer(half, cap_style="flat", join_style="round", quad_segs=6)
    core = centre.buffer(half-settings["edge_band_m"], cap_style="flat", join_style="round", quad_segs=6)
    tree = settings["retained_tree"]
    controls = json.loads((ASSETS / tree["road_layer"]).read_bytes())["verge_trees"][tree["name"]]
    planting = json.loads((ASSETS / "layout.json").read_bytes())["planting"][tree["planting_index"]]
    root_xy = np.array(controls["mesh_enu"][:2])
    root = Point(root_xy)
    projection = centre.interpolate(centre.project(root))
    projected = np.array([projection.x, projection.y])
    outward = (root_xy-projected) / np.linalg.norm(root_xy-projected)
    along = np.array(route[4])-route[3]
    along /= np.linalg.norm(along)
    extension = tree["opposite_bay_extension_m"]
    # A level passing strip continues on the opposite side of the retained tree.
    offsets = [(-2.2,0.),(-2.2,half),(-.95,half+extension),
               (.95,half+extension),(2.2,half),(2.2,0.)]
    bay = Polygon([projected + along*x - outward*y for x,y in offsets])
    full = full.union(bay)
    core = core.union(bay.buffer(-settings["edge_band_m"],join_style="mitre"))
    center = root_xy + outward*.065
    def rectangle(length, width):
        return Polygon([center+along*x+outward*y for x,y in
                        [(-length,-width),(length,-width),(length,width),(-length,width)]])
    soil = rectangle(tree["soil_half_length_m"],tree["soil_half_width_m"])
    frame = soil.buffer(tree["skirt_m"],join_style="round",quad_segs=3)
    full = full.union(frame)
    cylinder_radius = .13*planting["width_scale"]
    # Leave the scanned root and its original ground untouched inside this aperture.
    root_void = root.buffer(cylinder_radius+.06,quad_segs=12)
    clear_width = half+extension + float(np.dot(center-projected,outward))-tree["soil_half_width_m"]
    tree_report = {"name":tree["name"],"trunk_en":root_xy.tolist(),"mesh_enu":controls["mesh_enu"],
                   "existing_soil_height_m":controls["soil_up"],"trunk_radius_m":cylinder_radius,
                   "root_aperture_radius_m":cylinder_radius+.06,"soil_opening_m":[2*tree["soil_half_length_m"],2*tree["soil_half_width_m"]],
                   "level_clear_path_width_m":round(clear_width,4),"soil_area_m2":round(soil.difference(root_void).area,4),
                   "material_probes_en":[(center+along*.40).tolist(),(center-along*.40).tolist()],
                   "stone_lip_probes_en":[(center+along*(tree["soil_half_length_m"]+.04)).tolist(),
                                         (center-along*(tree["soil_half_length_m"]+.04)).tolist()]}
    search = full.buffer(1.0)
    # The original triangles give the plan extent even over the narrow gap between two
    # road-seam slabs. Only the installed replacements and shoulder provide elevations.
    scaffold = read_surfaces("outer_district.glb", TERRAIN, search)
    installed_names = (*TERRAIN, "COL_EastSeam_BatteredShoulder")
    ground = read_surfaces("east-road-seam-09b.glb", installed_names, search)
    retained = [r for file, names in PROTECTED.items() for r in read_surfaces(file, names, search)]
    protected = union_all([r[1] for r in retained], grid_size=.00001)
    new_surface = full.difference(protected, grid_size=.00001)
    pavement = new_surface.difference(frame)
    finish_areas = {"flags": pavement.intersection(core),
                    "edge": pavement.difference(core).union(new_surface.intersection(frame.difference(soil))),
                    "soil": new_surface.intersection(soil.difference(root_void))}
    faces = {key: [] for key in finish_areas}
    faces["side"] = []
    references = []
    def height(plane, xy):
        return float(plane[0]*xy[0] + plane[1]*xy[1] + plane[2])

    def index(rows):
        return STRtree([row[1] for row in rows])

    all_installed = ground + retained
    installed_index = index(all_installed)
    retained_index = index(retained)
    ground_index = index(ground)

    def on_layer(rows, tree, point):
        ids = tree.query(point, predicate="dwithin", distance=.000035)
        return [height(rows[i][2], (point.x, point.y)) for i in ids]

    def closest_layer(rows, tree, point):
        i = int(tree.nearest(point))
        foot = nearest_points(point,rows[i][1])[1]
        return point.distance(foot), max(on_layer(rows,tree,foot))

    cache = {}
    def contact(xy):
        key = tuple(round(float(k),5) for k in xy)
        if key in cache:
            return cache[key]
        pt = Point(key)
        physical = on_layer(ground,ground_index,pt)
        top = max(physical) if physical else closest_layer(all_installed,installed_index,pt)[1]
        distance, lip = closest_layer(retained,retained_index,pt)
        target = top + .014 + .018*min(1.,pt.distance(full.boundary)/.20)
        if distance < .70:
            t = min(1.,distance/.70)
            target = (1-t)*(lip+.003) + t*target
        if physical:
            target = max(top+.003,target)
        cache[key] = (round(target,5),round(top,5))
        return cache[key]

    def patches(poly):
        # Small faces carry the returning grade around the old cut. A narrow gap
        # between the two retained walks must meet each lip at its own height.
        spacing=.32
        x0,y0,x1,y1 = poly.bounds
        for ix in range(math.floor(x0/spacing),math.ceil(x1/spacing)):
            for iy in range(math.floor(y0/spacing),math.ceil(y1/spacing)):
                cell=box(ix*spacing,iy*spacing,(ix+1)*spacing,(iy+1)*spacing)
                intersection=poly.intersection(cell,grid_size=.00001)
                for part in get_parts(intersection):
                    if part.geom_type=="Polygon" and part.area>=.000015:
                        yield part

    def top_height(xy, slot):
        slab, ground_h = contact(xy)
        if slot != "soil":
            return slab
        # The permeable bed tapers from the flush coping down to the original root.
        distance = soil.boundary.distance(Point(xy))
        t = min(1.,distance/.115)
        return round((1.-t)*slab + t*(ground_h+.004),5)

    for _, tri, _ in scaffold:
        for slot, area in finish_areas.items():
            piece = tri.intersection(area, grid_size=.00001)
            if piece.area<.00004:
                continue
            for poly in get_parts(piece):
                if poly.geom_type!="Polygon" or poly.area<.00004:
                    continue
                for patch in patches(poly):
                    for face in get_parts(constrained_delaunay_triangles(patch)):
                        coords=list(face.exterior.coords)[:-1]
                        if len(coords)!=3 or face.area<.000015:
                            continue
                        if not face.exterior.is_ccw:
                            coords.reverse()
                        faces[slot].append([[round(x,5), round(y,5),top_height((x,y),slot)] for x,y in coords])
        # End caps follow the real terrain triangles, so the public edge has a solid side.
        lines=tri.intersection(new_surface.boundary)
        for section in get_parts(lines):
            if section.geom_type!="LineString" or section.length<.012:
                continue
            points=list(section.coords)
            for a,b in zip(points,points[1:]):
                if math.dist(a,b)<.012:
                    continue
                dx,dy=b[0]-a[0],b[1]-a[1]
                length=math.hypot(dx,dy)
                left=Point((a[0]+b[0])*.5-dy/length*.002,(a[1]+b[1])*.5+dx/length*.002)
                if new_surface.covers(left):
                    a,b=b,a
                # Split the skirt where the same grid split the top triangles.
                cuts = {0.,1.}
                for axis in (0,1):
                    delta=b[axis]-a[axis]
                    if abs(delta)<.000001:
                        continue
                    lo,hi=sorted((a[axis],b[axis]))
                    for k in range(math.ceil(lo/.32),math.ceil(hi/.32)):
                        f=(k*.32-a[axis])/delta
                        if .00001<f<.99999:
                            cuts.add(f)
                edge=sorted(cuts)
                for f0,f1 in zip(edge,edge[1:]):
                    v=[a[i]+(b[i]-a[i])*f0 for i in (0,1)]
                    w=[a[i]+(b[i]-a[i])*f1 for i in (0,1)]
                    if math.dist(v,w)<.00002:
                        continue
                    vh,vg=contact(v)
                    wh,wg=contact(w)
                    faces["side"].append([[*v,vh],[*w,wh],[*w,wg-.065],[*v,vg-.065]])
    for s in np.linspace(0.,centre.length,29):
        p=centre.interpolate(s)
        hits=[(name,height(plane,(p.x,p.y))) for name,poly,plane in retained if poly.distance(p)<.00003]
        design,base=contact((p.x,p.y))
        references.append({"station_m":round(float(s),3),"en":[round(p.x,4),round(p.y,4)],
                           "terrain_h":base,"designed_h":design,"retained_top":hits})
    if not faces["flags"] or not faces["edge"]:
        raise ValueError("No public return paving was built")
    return {"route":route,"faces":faces,"surface_sections":references,"area_m2":round(new_surface.difference(root_void).area,4),
            "existing_slab_area_kept_m2":round(full.area-new_surface.area,4),
            "width_m":2*half,"retained_tree":tree_report,"source_meshes":{**PROTECTED,"east-road-seam-09b.glb":list(PROTECTED["east-road-seam-09b.glb"])+list(installed_names)},
            "plan_extent_only":{"outer_district.glb":TERRAIN}}


if __name__ == "__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("output",type=Path)
    args=cli.parse_args()
    geometry=prepare()
    args.output.write_text(json.dumps(geometry,separators=(",",":"))+"\n")
    print(geometry["area_m2"],geometry["existing_slab_area_kept_m2"],{k:len(v) for k,v in geometry["faces"].items()})
