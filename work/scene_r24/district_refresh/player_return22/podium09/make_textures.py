"""Generate original stone veneer and slightly dusty glass textures. No photographic source pixels."""

from pathlib import Path
import sys
import numpy as np
from PIL import Image


def generate(directory, seed=90173, side=512):
    directory.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[:side, :side]

    def mottling(size):
        grid = rng.normal(0, 1, (size, size))
        # Tiling integer-frequency sinusoids avoids a discontinuity at the sheet edge.
        result = np.zeros((side, side))
        for j in range(size):
            result += grid[j, 0] * np.sin(2 * np.pi * ((j + 1) * xx / side + grid[j, 1])) / (j + 1)
            result += grid[j, 2] * np.cos(2 * np.pi * ((j + 1) * yy / side + grid[j, 3])) / (j + 1)
        return result

    def maps(label, colour, relief, rough):
        gx = (np.roll(relief, -1, axis=1) - np.roll(relief, 1, axis=1)) * 0.5
        gy = (np.roll(relief, -1, axis=0) - np.roll(relief, 1, axis=0)) * 0.5
        normal = np.dstack((-gx, gy, np.ones_like(gx)))
        normal /= np.linalg.norm(normal, axis=2, keepdims=True)
        for kind, a in (("diff", colour), ("nor", (normal + 1) * 127.5), ("rough", rough)):
            Image.fromarray(np.uint8(np.clip(a, 0, 255))).save(
                directory / (label + "-" + kind + ".png"), optimize=True
            )

    h = side // 4
    w = side // 2
    mortar = np.minimum.reduce([xx % w, w - 1 - xx % w, yy % h, h - 1 - yy % h])
    grain = rng.normal(0, 3.2, (side, side))
    shade = mottling(7) * 2.9 + grain + rng.normal(0, 3.1, (4, 2))[yy // h, xx // w]
    shade -= np.where(mortar < 2, 26, np.where(mortar == 2, 8, 0))
    tone = np.array([128.0, 77.0, 68.0])
    stone = tone + shade[:, :, None] * np.array([1, 0.85, 0.79])
    maps(
        "podium-stone",
        stone,
        np.minimum(mortar, 3) * 0.44 + grain * 0.032,
        153 + shade * 0.38 + rng.normal(0, 6.0, (side, side)),
    )
    haze = (
        mottling(14) * 2.4
        + 1.3 * np.sin(2 * np.pi * (xx + yy * 0.0) / side)
        + rng.normal(0, 1.35, (side, side))
    )
    streak = np.exp(-(((xx % 128) - 6.0) ** 2) / 12) * 3.2
    maps(
        "podium-glass",
        np.array([79.0, 104.0, 111.0]) + (haze + streak)[:, :, None],
        haze * 0.008,
        73 + haze * 2.1 + streak * 2.2,
    )


if __name__ == "__main__":
    generate(Path(sys.argv[1]))
