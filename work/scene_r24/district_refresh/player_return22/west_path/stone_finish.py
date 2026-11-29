"""Adapt the colour of the project's Poly Haven CC0 stone floor scan to the adjacent paving."""
from pathlib import Path
from PIL import Image
import numpy as np

ROOT = Path(__file__).resolve().parents[4]
ASSETS = ROOT / 'project/chongqing_godot_v05/assets'


def make():
    original = Image.open(ASSETS / 'chongqing_district_stone_floor_diff_2k.jpg').convert('RGB')
    rgb = np.asarray(original, dtype=np.float32)
    luminance = .24*rgb[...,0:1]+.58*rgb[...,1:2]+.18*rgb[...,2:3]
    # Keep the original pores, joints and small colour variations. The first native
    # same-eye trial showed the unaltered warm scan as an isolated yellow strip.
    toned = .18*rgb + .82*luminance + np.array([1.5,0.,-2.5])
    target = ASSETS / 'district_500/acceptance_textures/west-garden-flag-albedo.jpg'
    Image.fromarray(np.clip(toned,0,255).astype(np.uint8)).save(target,quality=90,subsampling=0)


if __name__=='__main__':
    make()
