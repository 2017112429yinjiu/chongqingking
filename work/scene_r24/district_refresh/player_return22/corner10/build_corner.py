"""Rebuild the public turn between two levels of the Match Factory's street frontage."""

from pathlib import Path
import json, math, sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "podium09"))
from street_layer import REFRESH, StreetGround, StreetLayer, UVSurface, smooth

SITE = json.loads((REFRESH / "street_groups/factory.json").read_bytes())
A, B, C, D = [Vector(p) for p in SITE["east_north"]]
U = (B - A).normalized()
V = (D - A).normalized()
DEPTH = (D - A).length


def world(u, v):
    return A + u * U + v * V


def local(p):
    q = p - A
    det = U.x * V.y - U.y * V.x
    return Vector(((q.x * V.y - q.y * V.x) / det, (U.x * q.y - U.y * q.x) / det))


class ExistingWalk:
    def __init__(self):
        library = HERE.parent / "east_road_seam/east-road-seam-09b.blend"
        with bpy.data.libraries.load(str(library)) as (src, dst):
            dst.objects = ["COL_EastSeam_Walkway", "COL_EastSeam_Jiefang"]
        self.mesh = {}
        for ob in dst.objects:
            self.mesh[ob.name] = BVHTree.FromPolygons(
                [ob.matrix_world @ v.co for v in ob.data.vertices],
                [f.vertices[:] for f in ob.data.polygons],
            )

    def hit(self, u, v, name="COL_EastSeam_Walkway"):
        xy = world(u, v)
        hit, n, _, _ = self.mesh[name].ray_cast(Vector((*xy, 27)), Vector((0, 0, -1)), 60.0)
        return hit.z if hit and n.z > 0.6 else None

    def border(self, u):
        # Recover the building-side pavement lip from the actual published road strip at this station.
        candidates = [-0.05 - i * 0.18 for i in range(80)]
        for v in candidates:
            if self.hit(u, v) is not None:
                lo, hi = v, v + 0.18
                for _ in range(12):
                    m = (lo + hi) / 2
                    if self.hit(u, m) is None:
                        hi = m
                    else:
                        lo = m
                return lo, self.hit(u, lo - 0.008)
        raise ValueError(("no street pavement", u))


def finish(s, label, stem):
    prefix = "district_500/jiefang_textures/" + stem + "-"
    return s.pbr(
        label,
        (0.96, 0.97, 0.95),
        prefix + "diff.png",
        prefix + "nor.png",
        prefix + "rough.png",
        tint=(0.96, 0.97, 0.95),
        normal_strength=0.62,
        ambient=0.13,
    )


def build(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = StreetLayer("corner10", (214, -118, 14), (222, -108, 15))
    ground = StreetGround(
        ["COL_Outer500_Surface_08_02", "COL_Outer500_Surface_09_02", "COL_Outer500_Surface_09_03"]
    )
    street = ExistingWalk()
    flags = finish(s, "street granite courses", "factory-flags")
    bricks = finish(s, "mottled grey moulded brick", "factory-bricks")
    kerb = s.mapped("granite curb stone", "concrete_wall_006", (0.77, 0.79, 0.77))
    grate = s.mapped("drain iron", "rusty_painted_metal", (0.34, 0.35, 0.35), metal=True)
    skirt = s.mesh("COL_Grid10_FactoryPavementAndCorner", UVSurface)
    stone = s.mesh("Grid10_StreetKerbAndGutter", UVSurface)
    relief = s.mesh("Grid10_FactoryBrickStringcourses", UVSurface)
    before = []

    def uv(p):
        u, v = local(p)
        return (u / 2.40, v / 1.60)

    def standard(_p):
        return 0.072

    def paving(poly, material=flags, mesh=skirt, lift=standard):
        ground.surface(mesh, [world(u, v) for u, v in poly], material, lift, uv)

    step = 0.55
    end = 30.8
    n = round(end / step)
    samples = [(end * i / n, *street.border(end * i / n)) for i in range(n + 1)]
    for i, ((a, v0, z0), (b, v1, z1)) in enumerate(zip(samples, samples[1:])):
        edge0, edge1 = v0 - 0.035, v1 - 0.035

        def elevation(xy):
            u, v = local(xy)
            f = max(0.0, min(1.0, (u - a) / (b - a)))
            lip = edge0 + (edge1 - edge0) * f
            join = z0 + (z1 - z0) * f
            mix = smooth((v - lip) / 1.40)
            # At the west stations the old terrain overtops the nominal roadway edge.
            # Feather to the first visible, load-bearing surface at the lip.
            return (1 - mix) * (max(0.0, join - ground.height(xy)) + 0.016) + mix * 0.072

        for l, h in ((0, 0.24), (0.24, 0.5), (0.5, 0.76), (0.76, 1)):

            def line(v, f):
                return v * (1 - f) + 0.032 * f

            poly = [(a, line(edge0, l)), (b, line(edge1, l)), (b, line(edge1, h)), (a, line(edge0, h))]
            paving(poly, lift=elevation)
        if i % 4 == 1:
            for k in range(5):
                x = a + 0.04 + k * 0.09
                # Short flush drainage slots stay wholly on the public footway.
                v = edge0 + 0.27
                paving(
                    [(x, v), (x + 0.025, v), (x + 0.025, v + 0.20), (x, v + 0.20)],
                    grate,
                    stone,
                    lambda xy: elevation(xy) + 0.006,
                )
        if i % 7 == 0 or i == n - 1:
            before.append(
                {"u": a, "en": list(world(a, v0)), "walk_h": z0, "terrain_h": ground.height(world(a, v0))}
            )
    # Bridge the actual height difference across the old pedestrian paving. The old
    # substrate at the west end is 14 cm above the exposed street pavement.
    # One band of full-depth flagstones changes grade over the walkway, clear of both wheel tracks.
    blend_width = 0.96
    bands = [(-0.44, *street.border(-0.44)), *samples]
    for (start, sv, sz), (finish_u, ev, ez) in zip(bands, bands[1:]):
        def transition(xy):
            u, v = local(xy)
            t = max(0.0, min(1.0, (u - start) / (finish_u - start)))
            lip = sv * (1 - t) + ev * t - 0.035
            edge_h = sz * (1 - t) + ez * t
            old_walk = street.hit(u, v)
            if old_walk is None:
                old_walk = edge_h
            portion = max(0.0, min(1.0, (v - lip + blend_width) / blend_width))
            high = max(ground.height(world(u, lip)), edge_h) + 0.016
            z = (old_walk + 0.022) * (1 - portion) + high * portion
            return z - ground.height(xy)

        for left, right in ((0.0, 0.33), (0.33, 0.66), (0.66, 1.0)):
            outer_a, outer_b = sv - 0.035 - blend_width, ev - 0.035 - blend_width
            ring = [world(start, outer_a + left * blend_width), world(finish_u, outer_b + left * blend_width),
                    world(finish_u, outer_b + right * blend_width), world(start, outer_a + right * blend_width)]
            heights = [Vector((*xy, ground.height(xy) + transition(xy))) for xy in ring]
            for indices in ((0, 1, 2), (0, 2, 3)):
                skirt.face([heights[k] for k in indices], flags, [uv(ring[k]) for k in indices])
    for row in before:
        row["blend_width_m"] = blend_width + 0.035
    # Wrap the short west elevation; its public upper and lower walls already share a walkable slope.
    width = 5.55
    paving([(-width, 0), (0.032, 0), (0.032, DEPTH), (-width, DEPTH)])

    # Quarter-ellipse corner slabs have a bevelled, solid edge along the garden side.
    def corner(upper):
        mid = DEPTH if upper else 0.0
        radius = 2.65 if upper else -samples[0][1] + 0.035
        sign = 1.0 if upper else -1.0
        edge = []
        for k in range(13):
            angle = k * math.pi / 24
            edge.append((-width * math.cos(angle), mid + sign * radius * math.sin(angle)))
        for k in range(12):
            paving([(0.0, mid), edge[k], edge[k + 1]])
        return edge

    lower = corner(False)
    upper = corner(True)
    paving([(0, DEPTH - 0.032), (9.5, DEPTH - 0.032), (9.5, DEPTH + 2.65), (0, DEPTH + 2.65)])

    def kerb_segment(a, b):
        p0, p1 = world(*a), world(*b)
        t = (p1 - p0).normalized()
        # The directed boundary runs from the low street, around the west end, then toward the upper street.
        inside = Vector((t.y, -t.x)) * 0.16
        ring = [p0 + inside, p1 + inside, p1, p0]
        if sum(x.x * y.y - x.y * y.x for x, y in zip(ring, ring[1:] + ring[:1])) < 0:
            ring.reverse()
        highs = [Vector((*p, ground.height(p) + 0.082)) for p in ring]
        lows = [Vector((*p, ground.height(p) - 0.045)) for p in ring]
        stone.solid(lows, highs, kerb)

    chain = list(reversed(lower)) + [(-width, k * DEPTH / 14) for k in range(1, 15)] + upper[1:]
    for a, b in zip(chain, chain[1:]):
        kerb_segment(a, b)

    # Existing window cuts and all leaves keep their positions. Dress the raised heads, moulded pier shoulders
    # and short exposed plinth on the two public elevations. No new openings are cut in the historic walls.
    def short_face(o, axis, inner, x0, x1, z0, z1, projection):
        def p(u, v, z):
            xy = o + axis * u + inner * v
            return Vector((*xy, z))

        front = [
            p(x0, -projection, z0),
            p(x1, -projection, z0),
            p(x1, -projection, z1),
            p(x0, -projection, z1),
        ]
        back = [p(x0, -0.015, z0), p(x1, -0.015, z0), p(x1, -0.015, z1), p(x0, -0.015, z1)]
        relief.face(
            front,
            bricks,
            [
                (x0 / 0.96, z0 / 0.84),
                (x1 / 0.96, z0 / 0.84),
                (x1 / 0.96, z1 / 0.84),
                (x0 / 0.96, z1 / 0.84),
            ],
        )
        for i in range(4):
            k = (i + 1) % 4
            relief.face([front[k], front[i], back[i], back[k]], bricks)

    for o, axis, inner, length, bays in [(D, -V, U, DEPTH, 4), (A, U, V, (B - A).length, 9)]:
        pitch = length / bays
        for k in range(bays):
            x = k * pitch
            if o == A and x > 29.4:
                break
            for floor in (13.2, 16.2, 19.26):
                short_face(o, axis, inner, x + 0.035, x + 0.475, floor - 0.27, floor - 0.035, 0.255)
                short_face(
                    o, axis, inner, x + 0.49, x + pitch - 0.035, floor - 0.194, floor - 0.142, 0.12
                )
            # Low brick plinth follows the slope under the existing sill without covering a window.
            for j in range(5):
                u = x + pitch * j / 5
                p = o + axis * u
                z = ground.height(p)
                high = min(10.69, z + 0.47)
                if high > z + 0.09:
                    short_face(o, axis, inner, u, u + pitch / 5, z + 0.044, high, 0.074)
    route = [
        [214.45, -116.28],
        [215.49, -113.434],
        [216.87, -109.68],
        [216.442, -105.636],
        [218.93, -104.04],
        [220.99, -98.41],
        [222.5, -94.28],
    ]
    s.points["corner10"] = [[214.45, -116.28, 11.74], [222.0, -109.1, 15.05]]
    s.deliver(
        out,
        {
            "walk_route_en": route,
            "destination_height_m": 13.598,
            "curb_sections": before,
            "historic_outline": 704006706,
            "carriageway": "Existing COL_EastSeam_Jiefang and both wheel lines retained.",
        },
    )


if __name__ == "__main__":
    build(Path(sys.argv[-1]))
