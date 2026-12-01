"""Seamless hand-drawn foliage clusters for the shaded core of the clipped hedge."""

from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def draw(folder):
    rng = np.random.default_rng(426)
    n = 384
    color = Image.new("RGB", (n, n), (33, 48, 38))
    depth = Image.new("L", (n, n), 68)
    rgb = ImageDraw.Draw(color)
    height = ImageDraw.Draw(depth)
    for layer, count in enumerate((1500, 1100, 820)):
        for _ in range(count):
            x, y = rng.uniform(0, n, 2)
            angle = rng.uniform(0, np.pi)
            length = rng.uniform(3.6, 9.4)
            w = rng.uniform(0.22, 0.43) * length
            dx, dy = length * np.cos(angle), length * np.sin(angle)
            bx, by = -w * np.sin(angle), w * np.cos(angle)
            variation = rng.uniform(-9, 13)
            shade = np.array([38 + 10 * layer, 57 + 12 * layer, 40 + 6 * layer]) + variation
            for sx in (-n, 0, n):
                for sy in (-n, 0, n):
                    if sx + x < -12 or sy + y < -12 or sx + x > n + 12 or sy + y > n + 12:
                        continue
                    u, v = x + sx, y + sy
                    pts = [
                        (u - dx, v - dy),
                        (u + bx - 0.24 * dx, v + by - 0.24 * dy),
                        (u + 0.36 * dx + 0.72 * bx, v + 0.36 * dy + 0.72 * by),
                        (u + dx, v + dy),
                        (u + 0.08 * dx - bx, v + 0.08 * dy - by),
                        (u - 0.42 * dx - 0.74 * bx, v - 0.42 * dy - 0.74 * by),
                    ]
                    rgb.polygon(pts, fill=tuple(np.clip(shade, 0, 255).astype(int)))
                    rgb.line(
                        [(u - 0.6 * dx, v - 0.6 * dy), (u + 0.6 * dx, v + 0.6 * dy)],
                        fill=tuple((shade + 5).astype(int)),
                        width=1,
                    )
                    height.polygon(pts, fill=int(85 + layer * 37 + rng.integers(-4, 5)))
    img = np.asarray(depth.filter(ImageFilter.GaussianBlur(0.65))).astype(float) / 255
    gx = (np.roll(img, -1, 1) - np.roll(img, 1, 1)) * 0.95
    gy = (np.roll(img, -1, 0) - np.roll(img, 1, 0)) * 0.95
    normal = np.stack([-gx, gy, np.ones_like(gx)], axis=-1)
    normal /= np.linalg.norm(normal, axis=-1)[:, :, None]
    folder.mkdir(parents=True, exist_ok=True)
    color.save(folder / "crown-albedo.jpg", quality=92, subsampling=0)
    Image.fromarray(((normal * 0.5 + 0.5) * 255).astype("uint8")).save(
        folder / "crown-normal.jpg", quality=90, subsampling=0
    )
    Image.fromarray((211 - img * 35).astype("uint8")).save(folder / "crown-rough.jpg", quality=88)


if __name__ == "__main__":
    draw(Path(sys.argv[1]))
