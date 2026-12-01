"""Draw an original ivory and sage mosaic. The source panoramas supply no pixels."""

from pathlib import Path
import sys
import numpy as np
from PIL import Image


def draw(out):
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(42)
    side = 768
    yy, xx = np.indices((side, side))
    u = (xx + 0.5) / side
    v = (yy + 0.5) / side
    # One laid-out motif across the landing: two arcs with a fan of narrow green insets.
    px = (u - 0.50) * 3.40
    py = (1 - v) * 2.23 + 0.10
    radius = np.hypot(px, py)
    theta = np.arctan2(px, py)
    band = (abs(radius - 1.12) < 0.055) | (abs(radius - 1.68) < 0.048)
    spoke = (abs(np.sin(theta * 7.0)) * radius < 0.052) & (radius < 1.65)
    border = (u < 0.024) | (u > 0.975) | (v < 0.031) | (v > 0.968)
    tile_x = np.floor(u * 54).astype(int)
    tile_y = np.floor(v * 36).astype(int)
    shade = rng.uniform(-10, 8, (36, 54))[tile_y, tile_x]
    joint = np.minimum(
        np.minimum((u * 54) % 1, 1 - (u * 54) % 1), np.minimum((v * 36) % 1, 1 - (v * 36) % 1)
    )
    relief = np.clip(joint / 0.090, 0, 1)
    base = np.where(
        (band | spoke | border)[:, :, None], np.array([121, 145, 111]), np.array([208, 210, 191])
    )
    color = (base + shade[:, :, None]) * relief[:, :, None] + np.array([134, 137, 125]) * (
        1 - relief[:, :, None]
    )
    color += rng.normal(0, 1.8, (side, side, 1))
    gy, gx = np.gradient(relief)
    normal = np.stack([-gx * 0.51, gy * 0.51, np.ones_like(gx)], axis=-1)
    normal /= np.linalg.norm(normal, axis=-1)[:, :, None]
    specs = {
        "albedo": color,
        "normal": (normal * 0.5 + 0.5) * 255,
        "rough": np.clip(194 + shade * 0.32 + (1 - relief) * 26, 0, 255),
    }
    for name, image in specs.items():
        Image.fromarray(image.clip(0, 255).astype("uint8")).save(
            out / ("fan-" + name + ".jpg"), quality=91, subsampling=0
        )


if __name__ == "__main__":
    draw(Path(sys.argv[1]))
