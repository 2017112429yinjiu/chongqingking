"""Clip resurfacing to the parent faces. A high pavement and a low landing never share an invented diagonal."""

from frame import point, local, INWARD
from mathutils import Vector


def cut(poly, distance):
    trimmed = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        da = distance(a)
        db = distance(b)
        if da >= 0:
            trimmed.append(a)
        if (da >= 0) != (db >= 0):
            k = da / (da - db)
            trimmed.append(tuple(x + (y - x) * k for x, y in zip(a, b)))
    return trimmed


def facets(objects, upright):
    for obj in objects:
        world = obj.matrix_world
        normals = world.to_3x3().inverted().transposed()
        for f in obj.data.polygons:
            n = (normals @ f.normal).normalized()
            if (upright and abs(n.z) > 0.53) or (not upright and n.z < 0.48):
                continue
            poly = [local(world @ obj.data.vertices[k].co) for k in f.vertices]
            if max(p[0] for p in poly) < -4.5 or min(p[0] for p in poly) > 16.4:
                continue
            if max(p[1] for p in poly) < -6.8 or min(p[1] for p in poly) > 5.8:
                continue
            yield poly, n


def between(poly, lo, hi, near, far):
    return cut(
        cut(cut(cut(poly, lambda p: p[0] - lo), lambda p: hi - p[0]), lambda p: p[1] - near(p[0])),
        lambda p: far(p[0]) - p[1],
    )


def emit(mesh, poly, mat, uv, offset=Vector((0, 0, 0))):
    if len(poly) < 3:
        return
    vertices = [Vector(point(*p)) + offset for p in poly]
    if (
        sum(
            (vertices[i] - vertices[0]).cross(vertices[i + 1] - vertices[0]).length
            for i in range(1, len(vertices) - 1)
        )
        < 0.000002
    ):
        return
    mesh.face(vertices, mat, [uv(*p) for p in poly])


def surfaces(scope, mesh, m, wall_line):
    lo, hi = -4.74, 3.37
    near, far = 1.18, 3.74
    fan_uv = lambda u, v, h: ((u + 0.05) / 3.44, (v - near) / 2.25)
    road_uv = lambda u, v, h: (u / 1.1, v / 1.1)
    emit(
        mesh,
        [(lo, near, 0.456), (hi, near, 0.456), (hi, far, 0.456), (lo, far, 0.456)],
        m["fan"],
        fan_uv,
    )
    # Retain the two actual heights on each side of the original raised walk. Do not interpolate across its cut edge.
    for poly, n in facets(scope.support_objects, False):
        clipped = between(poly, lo, hi, lambda u: near, lambda u: far)
        visible = cut(clipped, lambda p: p[2] - 0.444)
        # The first pass projected tiles up the steep ramp where it meets the low landing.
        # Keep mosaic on the level platform. Use the same soft-grey dressing for the raised slope and its sides.
        if n.z >= 0.97:
            emit(mesh, cut(visible, lambda p: 0.508 - p[2]), m["fan"], fan_uv, Vector((0, 0, 0.014)))
            visible = cut(visible, lambda p: p[2] - 0.508)
        finish = m["paving"] if n.z >= 0.90 else m["wall"]
        uv = road_uv if n.z >= 0.90 else lambda u, v, h: ((u + 0.34 * v) / 1.5, h / 1.5)
        emit(mesh, visible, finish, uv, n * 0.016)
        left = max(-4.2, min(v[0] for v in poly))
        right = min(16.05, max(v[0] for v in poly))
        if right <= left:
            continue
        for i in range(20):
            a = -4.2 + 20.25 * i / 20
            b = a + 20.25 / 20
            if b < left or a > right:
                continue

            def inner(u):
                blend = max(0, min(1, (u - 3.2) / 0.6))
                return 0.301 * (1 - blend) + wall_line(u) * blend

            def outer(u):
                return inner(u) - 3.80 - min(8, max(0, u - 2)) * 0.075

            def line(fn):
                v0 = fn(a)
                slope = (fn(b) - v0) / (b - a)
                return lambda u: v0 + slope * (u - a)

            low = line(outer)
            high = line(inner)
            piece = between(poly, a, b, low, high)
            emit(mesh, piece, m["paving"], road_uv, Vector((0, 0, 0.034)))
            lip = cut(piece, lambda p: low(p[0]) + 0.125 - p[1])
            emit(mesh, lip, m["caps"], road_uv, Vector((0, 0, 0.044)))
    # Reface existing exposed risers in the visible overlap. Their old structural faces and the walking collision are retained.
    for poly, n in facets(scope.risers, True):
        if n.z < -0.12:
            continue
        front = between(poly, -0.59, 5.73, lambda u: 0.72, lambda u: 4.52)
        front = cut(cut(front, lambda p: p[2] - 0.28), lambda p: 2.31 - p[2])
        emit(mesh, front, m["wall"], lambda u, v, h: ((u + 0.34 * v) / 1.5, h / 1.5), n * 0.028)

    # The old upper footway folds under itself beside the low landing. Its
    # exposed back-facing triangles used to show the old ochre underside.
    # Face this masonry toward the forecourt; keep the established support.
    for poly, n in facets([scope.support_objects[2]], True):
        patch = between(poly, lo, hi, lambda u: near, lambda u: far)
        patch = cut(cut(patch, lambda p: p[2] - 0.445), lambda p: 1.48 - p[2])
        if n.x * INWARD.x + n.y * INWARD.y > 0:
            patch.reverse()
            n = -n
        emit(mesh, patch, m["wall"], lambda u, v, h: ((u + 0.34 * v) / 1.5, h / 1.5), n * 0.022)

    # These are the original public step bearings. Dress their exposed returns without altering their colliders.
    for obj in scope.step_bearings:
        world = obj.matrix_world
        normals = world.to_3x3().inverted().transposed()
        for face in obj.data.polygons:
            normal = (normals @ face.normal).normalized()
            if normal.z < -0.1:
                continue
            poly = [local(world @ obj.data.vertices[k].co) for k in face.vertices]
            patch = between(poly, -0.14, 3.55, lambda u: 0.29, lambda u: 3.46)
            if not patch:
                continue
            if normal.z > 0.5:
                if obj.name.startswith("COL_Player42_PublicEntranceSteps"):
                    continue
                uv = road_uv
            else:
                uv = lambda u, v, h: ((u + 0.47 * v) / 1.38, h / 1.38)
            emit(mesh, patch, m["stone"], uv, normal * 0.008)
