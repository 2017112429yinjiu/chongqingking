"""Original grey granite and old pressed-brick tiles in wall/ground metre coordinates."""

from pathlib import Path
import sys
import numpy as np
from PIL import Image


def build(out):
    out.mkdir(parents=True, exist_ok=True)
    n = 512
    y, x = np.mgrid[:n, :n]
    rng = np.random.default_rng(100706)
    for name, rows, cols, base in (
        ("factory-flags", 4, 2, [168, 167, 162]),
        ("factory-bricks", 12, 4, [107, 112, 109]),
    ):
        row = (y * rows // n).astype(int)
        stagger = (row % 2) * n // (2 * cols)
        index = ((x + stagger) * cols // n) % cols
        w = n / cols
        v = np.remainder(y * rows / n, 1.0) * n / rows
        u = np.remainder(x + stagger, w)
        edge = np.minimum.reduce([v, n / rows - v, u, w - u])
        grain = rng.normal(0, 4.6, (n, n))
        speck = np.where(rng.random((n, n)) > 0.966, rng.normal(-13, 8, (n, n)), 0.0)
        shade = rng.uniform(-8.0, 7.0, (rows, cols))[row, index] + grain + speck
        shade += 2 * np.sin(2 * np.pi * (x + 2 * y) / n) + 1.5 * np.cos(2 * np.pi * (5 * x - y) / n)
        grout = np.clip((2.25 - edge) / 2.25, 0, 1)
        relief = np.minimum(edge, 2.5) * 0.56 + grain * 0.041 + speck * 0.022
        rx = (np.roll(relief, -1, 1) - np.roll(relief, 1, 1)) * 0.5
        ry = (np.roll(relief, -1, 0) - np.roll(relief, 1, 0)) * 0.5
        normal = np.dstack([-rx, ry, np.ones_like(rx)])
        normal /= np.linalg.norm(normal, axis=2, keepdims=True)
        colour = np.array(base) + (shade - (34 if name == "factory-flags" else 19) * grout)[:, :, None]
        for kind, im in (
            ("diff", colour),
            ("nor", (normal + 1) * 127.5),
            ("rough", 174 + shade * 0.45 + grout * 17),
        ):
            Image.fromarray(np.uint8(np.clip(im, 0, 255))).save(
                out / (name + "-" + kind + ".png"), optimize=True
            )


if __name__ == "__main__":
    build(Path(sys.argv[1]))
