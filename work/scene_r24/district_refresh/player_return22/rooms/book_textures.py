"""Repack the project's original Jinma cover artwork for the shared household atlas."""
from pathlib import Path
from PIL import Image

scene = Path(__file__).resolve().parents[3]
source = scene / 'shancheng_courts/library_books'
out = scene.parent / 'project/chongqing_godot_v05/assets/district_500/return22_textures'
out.mkdir(parents=True, exist_ok=True)
for old, new, size in [('jackets.jpg', 'bookcloth.jpg', (2048, 1024)),
                       ('cut_paper.png', 'signatures.png', (256, 512))]:
    with Image.open(source / old) as photo:
        photo.convert('RGB').resize(size, Image.Resampling.LANCZOS).save(out / new, **({'quality':92} if new.endswith('.jpg') else {}))
