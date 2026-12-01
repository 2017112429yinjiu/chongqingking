"""Exterior return visible across the public forecourt. The building beyond is a game massing study."""

from frame import box, point, rod


def forecourt(scope, masonry, bearing, m):
    # The three existing street steps finish at this level. Carry the low
    # landing around the stone sign, with solid returns down to the terrain.
    box(bearing, point, -4.75, 3.37, 1.18, 3.74, -0.88, 0.445, m["stone"])

    # Advance the light uprights in front of the recessed, differently oriented
    # leaf. Viewed from the street, the stone name wall reads as a separate layer.
    stone, light, paint, metal = m["stone"], m["plaster"], m["sage"], m["iron"]

    def block(u0, u1, v0, v1, z0, z1, material):
        box(masonry, point, u0, u1, v0, v1, z0, z1, material)

    def structural(u0, u1, v0, v1, z0, z1, material):
        box(bearing, point, u0, u1, v0, v1, z0, z1, material)

    front, back = -4.76, -5.64
    for v0, v1 in [(1.49, 2.00), (4.42, 4.96)]:
        structural(back, front, v0, v1, -0.78, 3.89, light)
        block(back - 0.02, front + 0.046, v0 - 0.035, v1 + 0.035, 0.19, 0.57, stone)
        block(back, front + 0.03, v0, v1, 3.66, 3.84, m["caps"])
    block(back, front, 1.49, 4.96, 3.52, 3.91, light)
    block(back - 0.21, front + 0.22, 1.36, 5.11, 3.88, 3.98, m["caps"])
    # Recessed panel, sill, plinth and open metal lattice. The wall beyond the
    # lattice supplies its own shadow rather than a dark rectangle at the street.
    structural(-6.25, -6.15, 1.83, 4.55, 0.39, 3.62, paint)
    structural(-6.21, -4.72, 1.76, 4.59, -0.45, 0.47, stone)
    block(-5.55, -5.44, 1.91, 4.47, 0.465, 0.55, metal)
    for v in [2.02, 2.59, 3.17, 3.74, 4.32]:
        block(-5.49, -5.43, v - 0.018, v + 0.018, 0.54, 3.14, metal)
    for h in [0.61, 1.52, 2.45, 2.98]:
        block(-5.51, -5.43, 2.0, 4.43, h - 0.022, h + 0.022, metal)
    for i in range(6):
        v = 2.01 + i * 0.399
        for z in [0.62, 1.54]:
            rod(masonry, (-5.41, v, z), (-5.41, v + 0.39, z + 0.87), 0.016, metal, sides=6)
            rod(masonry, (-5.39, v + 0.39, z), (-5.39, v, z + 0.87), 0.016, metal, sides=6)
    # Visible public-side volumes, estimated from the street: a shallow
    # two-storey return and a farther set-back shoulder. The neighbouring
    # mapped residential roof is kept on its own footprint.
    structural(-9.10, -5.65, 1.52, 5.01, 0.07, 3.70, light)
    block(-9.04, -5.60, 1.75, 5.05, 3.89, 6.62, light)
    block(-8.98, -5.71, 1.86, 4.97, 6.62, 7.34, light)
    block(-9.15, -5.48, 1.63, 5.18, 6.56, 6.72, m["caps"])
    block(-9.08, -5.62, 1.79, 5.09, 7.31, 7.44, m["caps"])
    # Each reveal has a sill and individual painted frame; proportions and
    # window divisions are exterior game details, not surveyed school openings.
    for v0, v1 in [(2.01, 2.86), (3.02, 3.86), (4.12, 4.79)]:
        block(-5.60, -5.52, v0, v1, 4.32, 5.97, metal)
        block(-5.515, -5.50, v0 + 0.055, v1 - 0.055, 4.40, 5.89, m["glazing"])
        block(-5.49, -5.456, (v0 + v1) / 2 - 0.018, (v0 + v1) / 2 + 0.018, 4.40, 5.89, metal)
        block(-5.48, -5.45, v0, v1, 5.47, 5.51, metal)
        block(-5.64, -5.39, v0 - 0.045, v1 + 0.045, 4.25, 4.33, m["caps"])
    # The mass stands behind the public sign, leaving the residential threshold
    # and the original upper footway clear on the far side.
    block(-8.96, -5.70, 1.43, 1.54, 0.47, 3.58, paint)
    rod(masonry, (-5.48, 4.96, 0.66), (-5.48, 4.96, 6.41), 0.040, metal)
