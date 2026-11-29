"""Meet the already surveyed 24/25 paving and street furniture on Jiefang West Road."""
from collections import defaultdict

import numpy as np
from shapely import constrained_delaunay_triangles, get_parts, STRtree
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union

from source_mesh import Glb


def blend(t):
    u = np.clip(t, 0., 1.)
    return u*u*(3.-2.*u)


def extended(x, points, col):
    xs = points[:, 0]
    i = int(np.clip(np.searchsorted(xs, x, side="right")-1, 0, len(xs)-2))
    ratio = (x-xs[i])/(xs[i+1]-xs[i])
    return points[i, col] + ratio*(points[i+1, col]-points[i, col])


class PublicEdge:
    def __init__(self, assets, terrain):
        self.terrain = terrain
        self.faces = []
        self.names = []
        self.planes = []
        for filename, objects in (
                ("jiefang-public-02-24-25-26.glb", ("COL_Jiefang24_PublicFlags", "COL_Jiefang25_PublicFlags")),
                ("jiefang-gate25-finish.glb", ("COL_Jiefang25_JoinedFlags",))):
            model = Glb(assets/filename)
            for name in objects:
                for material, verts, ids, _ in model.surfaces(name):
                    if "flag" not in material.lower() or "kerb" in material.lower():
                        continue
                    if name == "COL_Jiefang24_PublicFlags":
                        bands = defaultdict(list)
                        for xyz in np.unique(verts, axis=0):
                            bands[float(xyz[2])].append(xyz)
                        bands = sorted(bands.values(), key=lambda pair: min(p[0] for p in pair))
                        assert len(bands) == 26 and all(len(pair) == 2 for pair in bands)
                        ends = np.array([sorted(pair, key=lambda p:p[1]) for pair in bands])
                        self.lower, self.upper = ends[:, 0], ends[:, 1]
                        self.mid = ends.mean(axis=1)
                    for tri in verts[ids]:
                        poly = Polygon(tri[:, :2])
                        if poly.area < .00001:
                            continue
                        self.faces.append(poly)
                        self.names.append(name)
                        self.planes.append(np.linalg.solve(np.c_[tri[:, :2], np.ones(3)], tri[:, 2]))
        assert set(self.names) == {"COL_Jiefang24_PublicFlags", "COL_Jiefang25_PublicFlags", "COL_Jiefang25_JoinedFlags"}
        self.top = unary_union(self.faces)
        self.lookup = STRtree(self.faces)

    def section(self, x, centre, road_grade, junction):
        # 830761786 lies south, so keep that edge of the new one-way lane fixed.
        begin, end = self.lower[0, 0], self.upper[-1, 0]
        w = blend((x-junction)/(begin-junction)) * blend((150.2-x)/(150.2-end))
        w25 = blend((x-150.2)/5.) * blend((191.-x)/6.)
        left = np.array([x, centre-3.30, road_grade])
        right_n = centre+3.30-.60*w25
        outer_n = centre+4.45+.75*w25
        original_south = extended(x, self.lower, 1)
        right_n += w*(max(centre+.16, original_south-1.08)-right_n)
        outer_n += w*(extended(x, self.upper, 1)+.26-outer_n)
        # The signed stone ribbon includes a raised kerb. Its roadside iron posts
        # and flower boxes were planted in the lower original ground below the kerb.
        street_level = self.terrain.at(x,right_n)-.014 if w>0. else road_grade
        height = (1.-w)*road_grade + w*street_level
        left[2] = height
        right = np.array([x,right_n,height])
        outer = np.array([x,outer_n,height+.10])
        curb_up = height+.10-.068*w
        walk = (right+outer)*.5
        walk[2] = (curb_up+outer[2])*.5
        walk[1:] = (1.-w)*walk[1:] + w*np.array([extended(x,self.mid,1),extended(x,self.mid,2)])
        return left, right, outer, curb_up, walk

    def boundary_top(self, xy):
        point = Point(xy)
        near = self.lookup.query(point.buffer(.00002))
        vals = [np.dot([*xy,1.], self.planes[i]) for i in near if self.faces[i].distance(point)<.00002]
        return max(vals) if vals else None

    def beside_original_kerb(self, face):
        for corner in face:
            x,y=corner[:2]
            if not self.lower[0,0] < x < self.upper[-1,0]:
                continue
            if y > extended(x,self.lower,1)+.015:
                continue
            weight=blend((x-self.lower[0,0])/.42)*blend((self.upper[-1,0]-x)/.45)
            corner[2]=round((1.-weight)*corner[2]+weight*(self.terrain.at(x,y)+.018),7)

    def preserve_paving(self, meshes):
        # Remove the actual tops already supplied by the signed meshes. Match new shared
        # vertices to their height and reuse original interpolated flag/shoulder UVs.
        statistics = {}
        for name in ("COL_EastSeam_Walkway", "COL_EastSeam_BatteredShoulder"):
            removed = 0.
            for slot, faces in meshes.parts[name].items():
                result = []
                for face in faces:
                    v = np.asarray(face)
                    poly = Polygon(v[:, :2]).buffer(0)
                    if poly.is_empty or not self.top.intersects(poly) or poly.intersection(self.top).area < 1e-9:
                        result.append(face)
                        continue
                    for i in range(1,len(v)-1):
                        tri = v[[0,i,i+1]]
                        piece = Polygon(tri[:, :2])
                        if piece.area<1e-10:
                            continue
                        lost = piece.intersection(self.top).area
                        removed += lost
                        matrix = np.linalg.solve(np.c_[tri[:, :2], np.ones(3)],tri[:, 2:])
                        for remainder in get_parts(piece.difference(self.top)):
                            if remainder.geom_type != "Polygon":
                                continue
                            for part in get_parts(constrained_delaunay_triangles(remainder)):
                                xy = np.array(part.exterior.coords)[:3]
                                if part.area<1e-10:
                                    continue
                                if np.linalg.det(xy[1:]-xy[0])<0:
                                    xy=xy[::-1]
                                attrs=np.c_[xy,np.ones(3)]@matrix
                                for j,at in enumerate(xy):
                                    old=self.boundary_top(at)
                                    if old is not None:
                                        attrs[j,0]=old-.003
                                result.append(np.c_[xy,attrs].round(7).tolist())
                if name=="COL_EastSeam_Walkway":
                    for face in result:
                        self.beside_original_kerb(face)
                meshes.parts[name][slot]=result
            statistics[name]=round(removed,6)
        road = unary_union([Polygon(np.array(f)[:, :2]).buffer(0) for f in meshes.parts["COL_EastSeam_Jiefang"]["CoreAsphalt"]])
        statistics["new_asphalt_over_existing_flags_m2"]=round(road.intersection(self.top).area,7)
        assert statistics["new_asphalt_over_existing_flags_m2"]<.00001
        return statistics
