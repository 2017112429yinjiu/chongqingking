"""The three public steps and the level turn under the open game gate."""

from frame import box, point


def forecourt(scope, masonry, bearing, m):
    # The separate SchoolCourt scene owns the piers, swinging leaves and both
    # wall returns. A full-depth sill supports the character across the seam.
    box(bearing, point, -5.64, 3.37, 1.18, 3.74, -0.88, 0.445, m["stone"])
    box(bearing, point, -5.64, -3.55, 3.74, 4.78, -0.88, 0.445, m["stone"])
