"""Sample the actual two parent ground meshes and the old ramp, in local ENU metres."""
from functools import lru_cache
from pathlib import Path
import sys

from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
SCENE = HERE.parents[2]
ASSETS = SCENE.parent / 'project/chongqing_godot_v05/assets/district_500'
sys.path.insert(0, str(HERE.parent / 'east_road_seam'))
from source_mesh import Glb


def surface_tree(path, names):
    source = Glb(path)
    vertices, triangles = [], []
    for name in source.nodes:
        if not name.startswith(names):
            continue
        for _, coords, faces, _ in source.surfaces(name):
            start = len(vertices)
            vertices.extend(coords.tolist())
            triangles.extend((faces.astype('int64') + start).tolist())
    if not triangles:
        raise ValueError((path, names))
    return BVHTree.FromPolygons(vertices, triangles, all_triangles=True)


class ParentGround:
    def __init__(self):
        self.soil = surface_tree(ASSETS/'outer_district.glb', ('COL_Outer500_Surface_',))
        self.bank = surface_tree(ASSETS/'nanqu-wall-bank.glb', ('R22_Bank_Outer',))
        self.ramp = surface_tree(ASSETS/'raijiapo-east-bend.glb', ('COL_EastRoad_1324001436',))

    @staticmethod
    def height(tree, e, n):
        point = tree.ray_cast(Vector((e,n,80)),Vector((0,0,-1)),150)[0]
        return point.z if point is not None else -50.

    @lru_cache(maxsize=65536)
    def section(self,e,n):
        return tuple(self.height(tree,e,n) for tree in (self.soil,self.bank,self.ramp))
