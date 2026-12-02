"""Shared Blender output and UV-mapped street paving for the two Jiefang frontages."""

from pathlib import Path
import json
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
REFRESH = HERE.parents[1]
SCENE = REFRESH.parent
sys.path.insert(0, str(REFRESH / "acceptance"))
from build import Region
from east.textured_goods import UVSurface


class StreetLayer(Region):
    def __init__(self, name, preview_eye, preview_target):
        super().__init__(name)
        self.preview_eye = Vector(preview_eye)
        self.preview_target = Vector(preview_target)

    def use_existing_donor_images(self):
        for image in bpy.data.images:
            marker = "chongqing_godot_v05/assets/"
            if marker in image.filepath:
                image.filepath = "//../../../../project/" + marker + image.filepath.split(marker)[-1]
        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type == "VIEW_3D":
                    camera = area.spaces.active.region_3d
                    direction = self.preview_target - self.preview_eye
                    camera.view_rotation = direction.to_track_quat("-Z", "Y")
                    camera.view_distance = direction.length
                    camera.view_location = self.preview_target
                    area.spaces.active.shading.color_type = "MATERIAL"

    def mapped(self, label, asset, tint, *, metal=False, res="2k", rough=None, strength=0.49):
        stem = "chongqing_district_" + asset + "_"
        return self.pbr(
            label,
            tint,
            stem + "diff_" + res + ".jpg",
            stem + "nor_gl_" + res + ".jpg",
            stem + (rough or ("rough_" + res + ".png")),
            tint=tint,
            ambient=0.12,
            packed_roughness=bool(rough and "arm" in rough),
            normal_strength=strength,
            specular=0.62 if metal else 0.38,
        )

    def deliver(self, folder, extra):
        folder.mkdir(parents=True, exist_ok=True)
        self.save(folder)
        for ext in (".blend", ".glb", ".json"):
            (folder / ("acceptance-" + self.name + ext)).rename(folder / (self.name + ext))
        path = folder / (self.name + ".json")
        plan = json.loads(path.read_bytes())
        plan.update(extra)
        path.write_text(json.dumps(plan, ensure_ascii=False, indent=1) + "\n")


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def clip(poly, distance):
    clipped = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        da, db = distance(a), distance(b)
        if da >= 0.0:
            clipped.append(a)
        if (da >= 0.0) != (db >= 0.0):
            clipped.append(a.lerp(b, da / (da - db)))
    return clipped


class StreetGround:
    """Keep the actual terrain triangles, including breaks between the two adjacent elevations."""

    def __init__(self, object_names):
        source = SCENE / "district_500/outer_district.blend"
        with bpy.data.libraries.load(str(source)) as (src, dst):
            assert set(object_names) <= set(src.objects)
            dst.objects = list(object_names)
        self.triangles = []
        self.trees = []
        for obj in dst.objects:
            data = obj.data
            data.calc_loop_triangles()
            vertices = [obj.matrix_world @ v.co for v in data.vertices]
            faces = [tuple(t.vertices) for t in data.loop_triangles]
            self.trees.append(BVHTree.FromPolygons(vertices, faces, all_triangles=True))
            self.triangles.extend(
                tuple(vertices[i] for i in f)
                for f in faces
                if (vertices[f[1]] - vertices[f[0]]).cross(vertices[f[2]] - vertices[f[0]]).z > 1e-7
            )

    def height(self, xy):
        hits = [t.ray_cast(Vector((*xy, 35)), Vector((0, 0, -1)), 70)[0] for t in self.trees]
        return max(h.z for h in hits if h is not None)

    def surface(self, mesh, ring, finish, lift, uv):
        """Clip to a convex CCW plan. UV coordinates stay in metres across triangle boundaries."""
        poly = [Vector(p) for p in ring]
        area = sum(a.x * b.y - a.y * b.x for a, b in zip(poly, poly[1:] + poly[:1]))
        if area < 0:
            poly.reverse()
        bounds = [(min(p[k] for p in poly), max(p[k] for p in poly)) for k in range(2)]
        for tri in self.triangles:
            if any(
                max(t[k] for t in tri) < lo or min(t[k] for t in tri) > hi
                for k, (lo, hi) in enumerate(bounds)
            ):
                continue
            result = list(tri)
            for a, b in zip(poly, poly[1:] + poly[:1]):
                delta = b - a
                result = clip(result, lambda p: delta.x * (p.y - a.y) - delta.y * (p.x - a.x))
                if len(result) < 3:
                    break
            if len(result) < 3:
                continue
            # Edge-on scraps from clipping in single precision cannot support the walking body.
            size = sum(
                (result[k] - result[0]).cross(result[k + 1] - result[0]).z
                for k in range(1, len(result) - 1)
            )
            if size < 0.00002:
                continue
            top = [Vector((p.x, p.y, p.z + lift(p.xy))) for p in result]
            mesh.face(top, finish, [uv(p.xy) for p in result])
