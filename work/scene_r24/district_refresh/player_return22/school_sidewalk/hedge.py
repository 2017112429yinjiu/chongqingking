"""A clipped, continuous roadside hedge with shaded undersides, wood stems and folded outer leaves."""

from math import cos, exp, sin, tau
from random import Random
from frame import point, rod


def planting(s, stone, foliage, m):
    rng = Random(24042)

    def front(u):
        return 2.94 - 0.100 * u

    start, end = 1.42, 5.37

    def base(u, v):
        return max(0.444, s.support(u, v))

    for i in range(26):
        a = start + (end - start) * i / 26
        b = start + (end - start) * (i + 1) / 26
        ring = [(a, front(a)), (b, front(b)), (b, front(b) + 0.55), (a, front(a) + 0.55)]
        for lo, hi, mat in [(-0.12, 0.234, m["wall"]), (0.234, 0.27, m["caps"])]:
            stone.solid(
                [point(u, v, base(u, v) + lo) for u, v in ring],
                [point(u, v, base(u, v) + hi) for u, v in ring],
                mat,
            )

    # The two sides of the crown share a clipped profile. Smooth the soil height at each shrub instead of stepping its canopy at a seam.
    def crown_base(u):
        v = front(u) + 0.26
        return (
            0.24
            + sum(base(u + x, v + y) for x, y in [(-0.18, 0), (0, -0.08), (0, 0), (0, 0.08), (0.18, 0)])
            / 5
        )

    # Overlapping clipped shrubs have a nearly level top and an uneven, shaded lower silhouette.
    centers = (1.86, 2.53, 3.38, 4.04, 4.94)

    def lobes(u):
        return max(exp(-(((u - c) / 0.34) ** 2)) for c in centers)

    def undulation(u):
        return 0.014 * sin(2.05 * u) + 0.010 * sin(4.6 * u) + 0.022 * lobes(u)

    sections = []
    count = 37
    for i in range(count):
        u = start + 0.05 + (end - start - 0.10) * i / (count - 1)
        v = front(u) + 0.26
        h = crown_base(u) + undulation(u)
        taper = (0.35 + 0.65 * min(1, i / 3, (count - 1 - i) / 3)) * (0.84 + 0.16 * lobes(u))
        section = [
            (u, v + taper * dv, h + dz - 0.078 * lobes(u) * max(0, (0.60 - dz) / 0.34))
            for dv, dz in [
                (-0.18, 0.25),
                (-0.30, 0.31),
                (-0.336, 0.47),
                (-0.279, 0.60),
                (-0.105, 0.648),
                (0.12, 0.647),
                (0.294, 0.598),
                (0.337, 0.45),
                (0.28, 0.315),
                (0.17, 0.25),
            ]
        ]
        sections.append(section)
    for a, b in zip(sections, sections[1:]):
        for k in range(len(a)):
            k2 = (k + 1) % len(a)
            coords = [a[k], b[k], b[k2], a[k2]]
            # Along the curved cross section, use fine foliage density at metre scale on both the crown and sides.
            foliage.face(
                [point(*p) for p in coords],
                m["crown"],
                [(p[0] / 0.54, (k + (j > 1)) * 0.255) for j, p in enumerate(coords)],
            )
    for ring in (sections[0][::-1], sections[-1]):
        foliage.face([point(*p) for p in ring], m["crown"], [(p[1] / 0.54, p[2] / 0.54) for p in ring])
    u = start + 0.22
    while u < end - 0.12:
        v = front(u) + rng.uniform(0.19, 0.32)
        h = crown_base(u)
        lean = rng.uniform(-0.066, 0.055)
        rod(
            foliage,
            (u, v, h - 0.05),
            (u + lean, v + 0.022, h + 0.42),
            rng.uniform(0.014, 0.024),
            m["stem"],
            0.009,
            7,
        )
        for i in range(rng.choice([2, 3])):
            dx = rng.uniform(-0.18, 0.16)
            rod(
                foliage,
                (u + lean * 0.30, v, h + 0.11),
                (u + dx, v + rng.uniform(-0.16, 0.13), h + 0.38),
                0.009,
                m["stem"],
                0.004,
                6,
            )
        u += rng.uniform(0.40, 0.74)
    for i in range(1300):
        u = rng.uniform(start + 0.06, end - 0.06)
        v = front(u) + 0.26
        h = crown_base(u) + undulation(u)
        if i % 3:
            y = rng.uniform(-0.275, 0.27)
            z = rng.uniform(0.61, 0.662) - 0.03 * (abs(y) / 0.27) ** 3
        else:
            y = rng.choice([-1, 1]) * rng.uniform(0.294, 0.337)
            z = rng.uniform(0.337, 0.585)
        rad = rng.uniform(0, tau)
        size = rng.uniform(0.022, 0.045)
        width = rng.uniform(0.009, 0.020)
        ax, ay = size * cos(rad), size * sin(rad)
        bx, by = -width * sin(rad), width * cos(rad)
        center = (u, v + y, h + z)
        dz = rng.uniform(-0.015, 0.015)
        outline = [
            (u - ax, v + y - ay, h + z - dz),
            (u - bx, v + y - by, h + z - 0.009),
            (u + ax, v + y + ay, h + z + dz),
            (u + bx, v + y + by, h + z - 0.01),
        ]
        tex = [(0.48, 0.47), (0.52, 0.48), (0.605, 0.60), (0.57, 0.57)]
        for k in range(4):
            j = (k + 1) % 4
            foliage.face(
                [point(*outline[k]), point(*outline[j]), point(*center)],
                m["leaves"],
                [tex[k], tex[j], (0.55, 0.53)],
            )
