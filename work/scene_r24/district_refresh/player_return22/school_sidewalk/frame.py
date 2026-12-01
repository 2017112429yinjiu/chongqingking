"""Game-space frame and public surface supports for the school-front artwork."""

from pathlib import Path
import math
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "acceptance"))
from build import Region, box
from east.textured_goods import UVSurface

ORIGIN = Vector((89.55, 188.28))
ALONG = Vector((2.12, 1.70)).normalized()
INWARD = Vector((-ALONG.y, ALONG.x))
DATUM = 43.011869
SKINS = (
    "Review42_SchoolGatePiersAndBentRail",
    "Review42_SchoolThreeStoneStepsAndFanFlags",
    "Review42_OriginalSchoolNameAndPlaque",
    "Review42_TrimmedSchoolHedge",
)


def point(u, v, z):
    xy = ORIGIN + ALONG * u + INWARD * v
    return (xy.x, xy.y, DATUM + z)


def local(p):
    xy = Vector(p[:2]) - ORIGIN
    return (xy.dot(ALONG), xy.dot(INWARD), p[2] - DATUM)


def reference(library, name):
    with bpy.data.libraries.load(str(library)) as (source, result):
        assert name in source.objects, (name, library)
        result.objects = [name]
    obj = result.objects[0]
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.update()
    return obj


def surface_tree(obj):
    return BVHTree.FromPolygons(
        [obj.matrix_world @ v.co for v in obj.data.vertices], [p.vertices[:] for p in obj.data.polygons]
    )


class Sidewalk(Region):
    def __init__(self):
        super().__init__("school-sidewalk")
        tile06 = reference(HERE.parent / "public-fronts.blend", "COL_Outer500_Surface_06_08")
        tile07 = reference(
            HERE.parent / "liangting_shop/liangting-shop.blend", "COL_Outer500_Surface_07_08"
        )
        ridge = reference(HERE.parent / "ridge-footway.blend", "COL_Player04_ContinuousPublicFootway")
        self.support_objects = [tile06, tile07, ridge]
        self.tiles = [surface_tree(tile06), surface_tree(tile07)]
        self.ridge = surface_tree(ridge)
        self.risers = [
            reference(HERE.parent / "ridge-footway.blend", "Player04_MasonryReturnsAndJoints"),
            reference(
                HERE.parent / "matijie_r066/matijie-r066.blend", "COL_Outer500_Retaining_and_boundaries"
            ),
        ]
        self.step_bearings = [
            reference(HERE.parent / "public-fronts.blend", name)
            for name in ("COL_Player42_PublicEntranceSteps", "COL_Player42_GateStoneReturns")
        ]
        self.plinth = reference(
            HERE.parent / "liangting_shop/liangting-shop.blend", "COL_Outer500_Building_envelopes"
        )

    def support(self, u, v):
        x, y, _ = point(u, v, 0)
        hits = [
            tree.ray_cast(Vector((x, y, 74)), Vector((0, 0, -1)), 60)[0]
            for tree in (*self.tiles, self.ridge)
        ]
        return max(hit.z for hit in hits if hit is not None) - DATUM

    def use_existing_donor_images(self):
        super().use_existing_donor_images()
        for image in bpy.data.images:
            marker = "chongqing_godot_v05/assets/"
            if marker in image.filepath:
                image.filepath = "//../../../../project/" + marker + image.filepath.split(marker)[-1]
        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type == "VIEW_3D":
                    view = area.spaces.active.region_3d
                    eye = Vector(point(6, -11, 5))
                    centre = Vector(point(4, 0.6, 1.05))
                    view.view_location = centre
                    view.view_rotation = (centre - eye).to_track_quat("-Z", "Y")
                    view.view_distance = (centre - eye).length
                    area.spaces.active.shading.color_type = "MATERIAL"


def materials(scope):
    def stock(label, name, tint, packed=False, emission=0.16, strength=0.44):
        stem = "chongqing_district_" + name + "_"
        rough = "arm_2k.jpg" if packed else "rough_2k.png"
        return scope.pbr(
            label,
            tint,
            stem + "diff_2k.jpg",
            stem + "nor_gl_2k.jpg",
            stem + rough,
            tint=tint,
            packed_roughness=packed,
            ambient=emission,
            normal_strength=strength,
        )

    def stone(label, tint):
        return scope.pbr(
            label,
            tint,
            "district_r21/terraces_washed_sandstone.jpg",
            "district_500/acceptance_textures/washed-stone-normal.jpg",
            "district_500/acceptance_textures/washed-stone-rough.jpg",
            tint=tint,
            ambient=0.20,
            normal_strength=0.42,
        )

    m = {
        "stone": stone("cool dressed stone", (0.70, 0.77, 0.76)),
        "caps": stone("pale weathered coping", (0.91, 0.93, 0.88)),
        "joint": stone("recessed grey joints", (0.40, 0.43, 0.41)),
        "wall": stock("graphite brick plinth", "brick_wall_08", (0.70, 0.75, 0.76)),
        "brick": stone("buff upper masonry", (0.79, 0.73, 0.58)),
        "iron": stock(
            "dark painted street iron", "rusty_painted_metal", (0.19, 0.22, 0.21), strength=0.22
        ),
        "plaster": stock(
            "weathered lime render", "plastered_wall_04", (0.85, 0.84, 0.79), emission=0.20
        ),
        "paving": stone("worn public footway flags", (0.77, 0.78, 0.73)),
        "leaves": stock("clipped hedge leaf", "shrub_01", (0.47, 0.57, 0.39), True, 0.13, 0.24),
        "stem": stock("fine woody stems", "island_tree_01", (0.50, 0.47, 0.35), True, 0.16, 0.30),
    }
    m["sage"] = stock("muted sage entrance render", "plastered_wall_04", (0.56, 0.72, 0.65))
    glass = "district_500/return22_textures/"
    m["glazing"] = scope.pbr(
        "weathered entrance glazing",
        (0.67, 0.74, 0.76),
        glass + "patinated-glass.jpg",
        glass + "glass-normal.png",
        glass + "glass-roughness.png",
        tint=(0.79, 0.86, 0.86),
        ambient=0.22,
        normal_strength=0.15,
        specular=0.52,
    )
    for key, file in [("plaque", "school-name.jpg"), ("board", "school-placard.jpg")]:
        m[key] = scope.pbr(
            key,
            (1, 1, 1),
            "district_500/school_sidewalk/" + file,
            "district_500/acceptance_textures/washed-stone-normal.jpg",
            "district_500/acceptance_textures/washed-stone-rough.jpg",
            tint=(0.97, 0.97, 0.92),
            ambient=0.20,
            normal_strength=0.08,
        )
    path = "district_500/school_sidewalk/fan-"
    m["fan"] = scope.pbr(
        "ivory and sage setts",
        (0.94, 0.95, 0.85),
        path + "albedo.jpg",
        path + "normal.jpg",
        path + "rough.jpg",
        tint=(0.91, 0.92, 0.86),
        ambient=0.18,
        normal_strength=0.37,
    )
    path = "district_500/school_sidewalk/crown-"
    m["crown"] = scope.pbr(
        "small leaf clusters",
        (0.81, 0.84, 0.78),
        path + "albedo.jpg",
        path + "normal.jpg",
        path + "rough.jpg",
        tint=(0.94, 0.96, 0.89),
        ambient=0.19,
        normal_strength=0.42,
        specular=0.20,
    )
    return m


def rod(mesh, start, end, radius, material, tip=None, sides=8):
    a, b = Vector(point(*start)), Vector(point(*end))
    axis = (b - a).normalized()
    ref = Vector((0, 0, 1)) if abs(axis.z) < 0.94 else Vector((1, 0, 0))
    side = axis.cross(ref).normalized()
    other = axis.cross(side)
    rings = []
    for center, width in [(a, radius), (b, tip if tip is not None else radius)]:
        rings.append(
            [
                center
                + width
                * (side * math.cos(math.tau * i / sides) + other * math.sin(math.tau * i / sides))
                for i in range(sides)
            ]
        )
    mesh.solid(*rings, material)
