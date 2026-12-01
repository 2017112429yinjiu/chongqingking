"""Exterior stonework, public walking surface and the visible part of the old plinth."""

from math import sin, pi
from frame import box, local, point, rod


def blocks(mesh, at, start, end, front, back, low, high, material, pitch, stagger=0):
    left = start
    while left < end - 0.004:
        right = min(end, left + (pitch * (1 - stagger) if left == start else pitch))
        box(mesh, at, left + 0.002, right - 0.002, front, back, low, high, material)
        left = right


def frontage(mesh, letters, m):
    # The plaque and return use one masonry backing. The dressing reads continuously around their outer corner.
    box(mesh, point, -3.14, 0.20, -0.105, 0.87, -0.33, 1.17, m["joint"])
    for i in range(5):
        blocks(
            mesh,
            point,
            -3.15,
            -0.40,
            -0.140,
            0.878,
            -0.24 + i * 0.268,
            0.022 + i * 0.268,
            m["stone"],
            0.61,
            0.5 * (i % 2),
        )
    box(mesh, point, -3.18, -0.36, -0.168, 0.91, 1.096, 1.171, m["caps"])
    box(mesh, point, -0.48, 0.207, -0.155, 0.94, -0.15, 1.765, m["joint"])
    for i in range(6):
        blocks(
            mesh,
            point,
            -0.495,
            0.222,
            -0.180,
            0.953,
            -0.145 + i * 0.315,
            0.164 + i * 0.315,
            m["stone"],
            0.745,
            0.44 * (i % 2),
        )
    for d, z, top in ((0.035, 1.735, 1.828), (0.099, 1.828, 1.941), (0.066, 1.941, 2.050)):
        box(mesh, point, -0.495 - d, 0.222 + d, -0.18 - d, 0.95 + d, z, top, m["caps"])
    # Slim edge to the enamel inset, including a return that still reads from down the street.
    box(mesh, point, -2.99, -0.54, -0.162, -0.142, 0.272, 0.972, m["joint"])

    def print_face(u0, u1, v, z0, z1, mat):
        letters.face(
            [point(u0, v, z0), point(u1, v, z0), point(u1, v, z1), point(u0, v, z1)],
            mat,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )

    print_face(-2.95, -0.58, -0.165, 0.299, 0.945, m["plaque"])
    box(mesh, point, -0.359, 0.068, -0.209, -0.18, 0.11, 1.744, m["stone"])
    print_face(-0.337, 0.046, -0.212, 0.137, 1.717, m["board"])


def steps(scope, mesh, m):
    for i in range(3):
        v = 0.31 + 0.29 * i
        h = 0.148 * (i + 1)
        # Sub-mm bedding above the registered collision, contrasting with the recessed riser under each round nose.
        box(mesh, point, 0.245, 3.066, v, v + 0.292, -0.17, h - 0.025, m["stone"])
        blocks(
            mesh,
            point,
            0.245,
            3.066,
            v - 0.012,
            v + 0.291,
            h - 0.025,
            h + 0.004,
            m["caps"],
            0.88,
            (i % 2) * 0.41,
        )


def street_line(u):
    # A shallow game-space curve joins the registered apron and the raised public street shoulder.
    t = max(0.0, min(1.0, (u - 3.46) / 11.6))
    return 0.56 - 1.51 * (t * t * (3 - 2 * t))


def sloping_wall(scope, mesh, m):
    # Match the visible street sequence: graphite base, buff scalloped courses, thin open upper rail.
    start, finish = 3.49, 15.90
    bays = 5
    for bay in range(bays):
        a = start + (finish - start) * bay / bays
        b = start + (finish - start) * (bay + 1) / bays
        for i in range(10):
            lo = a + (b - a) * i / 10
            hi = a + (b - a) * (i + 1) / 10

            def at(u, v, h):
                edge = street_line(u)
                return point(u, edge + v, scope.support(u, edge - 0.08) + h)

            def crest(u):
                return 1.06 - 0.32 * sin(pi * max(0, min(1, (u - a) / (b - a))))

            band = [(lo, 0), (hi, 0), (hi, 0.34), (lo, 0.34)]
            mesh.solid([at(u, v, -0.23) for u, v in band], [at(u, v, 0.51) for u, v in band], m["wall"])
            # Separate masonry courses carry the sagging top line around the street bend.
            for row in range(3):
                ring = [
                    (lo + 0.003, -0.006),
                    (hi - 0.003, -0.006),
                    (hi - 0.003, 0.344),
                    (lo + 0.003, 0.344),
                ]
                mesh.solid(
                    [at(u, v, 0.516 + (crest(u) - 0.516) * row / 3) for u, v in ring],
                    [at(u, v, 0.512 + (crest(u) - 0.516) * (row + 1) / 3) for u, v in ring],
                    m["brick"],
                )
            mesh.solid(
                [at(u, v, crest(u)) for u, v in band],
                [at(u, v, crest(u) + 0.04) for u, v in band],
                m["caps"],
            )
            for off in (0.55,):
                u = lo + (hi - lo) * off
                v = street_line(u) + 0.14
                h = scope.support(u, street_line(u) - 0.08)
                rod(mesh, (u, v, h + crest(u) + 0.035), (u, v, h + 1.69), 0.010, m["iron"], sides=6)

        def site(u, z):
            return (u, street_line(u) + 0.14, scope.support(u, street_line(u) - 0.08) + z)

        for u in [a] + ([b] if bay == bays - 1 else []):

            def post(x, v, z):
                return point(x, street_line(u) + v, scope.support(u, street_line(u) - 0.08) + z)

            box(mesh, post, u - 0.12, u + 0.12, -0.036, 0.38, -0.16, 1.17, m["wall"])
            box(mesh, post, u - 0.143, u + 0.143, -0.056, 0.40, 1.17, 1.23, m["caps"])
            rod(mesh, site(u, 1.23), site(u, 1.74), 0.024, m["iron"])
        for z in (1.36, 1.68):
            for k in range(5):
                lo = a + (b - a) * k / 5
                hi = a + (b - a) * (k + 1) / 5
                rod(mesh, site(lo, z), site(hi, z), 0.017, m["iron"])


def clip(poly, axis, limit, side):
    result = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        va = (a[axis] - limit) * side
        vb = (b[axis] - limit) * side
        if va >= 0:
            result.append(a)
        if (va >= 0) != (vb >= 0):
            t = va / (va - vb)
            result.append(tuple(x + (y - x) * t for x, y in zip(a, b)))
    return result


def rendered_plinth(scope, mesh, m):
    # Skin only street-facing parts of the existing generalized building plinth. Its mass, openings and gameplay stay put.
    import mathutils
    from frame import INWARD

    ob = scope.plinth
    matrix = ob.matrix_world
    count = 0
    for f in ob.data.polygons:
        pts = [local(matrix @ ob.data.vertices[k].co) for k in f.vertices]
        if max(p[2] for p in pts) < -0.35 or min(p[2] for p in pts) > 3.19:
            continue
        norm = (matrix.to_3x3().inverted().transposed() @ f.normal).normalized()
        if abs(norm.z) > 0.10 or norm.x * INWARD.x + norm.y * INWARD.y > -0.52:
            continue
        for axis, lower, upper in ((0, -4.20, 8.8), (1, 3.35, 9.9), (2, -0.35, 3.19)):
            pts = clip(pts, axis, lower, 1)
            pts = clip(pts, axis, upper, -1)
            if len(pts) < 3:
                break
        if len(pts) < 3:
            continue
        for low, high, mat in [
            (-0.35, 0.87, m["wall"]),
            (0.87, 0.966, m["caps"]),
            (0.966, 3.19, m["plaster"]),
        ]:
            band = clip(clip(pts, 2, low, 1), 2, high, -1)
            if len(band) < 3:
                continue
            mesh.face(
                [mathutils.Vector(point(*p)) + norm * 0.018 for p in band],
                mat,
                [(u / 2.55, h / 2.55) for u, v, h in band],
            )
            count += 1
    assert count > 0
    return count
