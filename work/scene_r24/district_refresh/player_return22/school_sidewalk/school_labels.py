"""Paint the current school's name on the game's two enamel panels."""

from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont


def labels(out):
    out.mkdir(parents=True, exist_ok=True)
    fontpath = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
    words = "重庆精一民族小学校"
    for name, size, vertical in (
        ("school-name", (960, 240), False),
        ("school-placard", (192, 768), True),
    ):
        bg, ink = ((224, 225, 214), (112, 51, 40)) if vertical else ((41, 51, 49), (228, 198, 126))
        image = Image.new("RGB", size, bg)
        draw = ImageDraw.Draw(image)
        w, h = size
        draw.rectangle(
            (5, 5, w - 6, h - 6), outline=tuple((a * 3 + b) // 4 for a, b in zip(bg, ink)), width=2
        )
        advance = (h if vertical else w) * 0.91 / len(words)
        font = ImageFont.truetype(fontpath, int(advance * 0.82), index=2)
        for k, letter in enumerate(words):
            offset = (k - (len(words) - 1) * 0.5) * advance
            xy = (w / 2, h / 2 + offset) if vertical else (w / 2 + offset, h / 2)
            draw.text(xy, letter, font=font, fill=ink, anchor="mm")
        image.save(out / (name + ".jpg"), quality=95, subsampling=0)


if __name__ == "__main__":
    labels(Path(sys.argv[1]))
