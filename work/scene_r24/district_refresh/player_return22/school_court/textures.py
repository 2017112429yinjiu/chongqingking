"""Make small, packed, tileable game finishes from the project's licensed scans."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
import numpy as np

ASSETS = Path(__file__).resolve().parents[4] / "project/chongqing_godot_v05/assets"
OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
DIST = "chongqing_district_"
stones = ("district_r21/terraces_washed_sandstone.jpg", "district_500/acceptance_textures/washed-stone-normal.jpg")
plaster = (DIST+"plastered_wall_04_diff_2k.jpg", DIST+"plastered_wall_04_nor_gl_2k.jpg")
metal = (DIST+"rusty_painted_metal_diff_2k.jpg", DIST+"rusty_painted_metal_nor_gl_2k.jpg")
slab = (DIST+"concrete_floor_worn_001_diff_2k.jpg", DIST+"concrete_floor_worn_001_nor_gl_2k.jpg")
glass = ("district_500/return22_textures/patinated-glass.jpg", "district_500/return22_textures/glass-normal.png")
specs = {"Stone":(stones,(155,165,158)), "Cap":(stones,(203,207,190)), "Render":(plaster,(223,212,179)),
         "Sage":(plaster,(111,151,135)), "Brick":((DIST+"brick_wall_08_diff_2k.jpg", DIST+"brick_wall_08_nor_gl_2k.jpg"),(155,90,68)),
         "Iron":(metal,(59,82,76)), "Rail":(metal,(158,166,150)), "Glass":(glass,(91,134,143)),
         "Flags":(slab,(161,157,136)), "Court":(slab,(54,130,137)), "Runoff":(slab,(158,83,69)),
         "Paint":(slab,(233,224,192)), "Rim":(metal,(205,83,49)), "Recess":(plaster,(73,89,85)),
         "Timber":(stones,(166,116,70)), "Leaves":(plaster,(84,130,86))}
for name,((diffuse,normal),colour) in specs.items():
    src = Image.open(ASSETS/diffuse).convert("RGB").resize((384,384),Image.Resampling.LANCZOS)
    field = np.array(ImageOps.grayscale(src), dtype=float)
    k = (field-field.mean())/(max(14.,float(field.std()))*5.2)
    result = np.clip(np.array(colour)[None,None,:]*(1+k.clip(-.47,.42)[:,:,None]),0,255)
    Image.fromarray(result.astype("uint8")).save(OUT/(name+".jpg"),quality=88)
    n = Image.open(ASSETS/normal).convert("RGB").resize((256,256),Image.Resampling.LANCZOS)
    n.save(OUT/(name+"-N.jpg"),quality=88)
font = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",103,index=2)
small = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",26,index=2)
for name,label,subtitle,background in [
    ("Building","教 学 楼","教学区   /   CLASSROOMS",(39,82,78)),
    ("Yard","运 动 场","COURT    01",(47,98,97)),
    ("Gate","校 园","游戏内院   /   COURTYARD",(55,79,74))]:
    im=Image.new("RGB",(768,192),background)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((6,6,761,185),8,outline=(185,171,127),width=3)
    d.text((384,66),label,font=font,anchor="mm",fill=(245,227,183))
    d.text((384,150),subtitle,font=small,anchor="mm",fill=(207,209,182))
    im.save(OUT/(name+".jpg"),quality=95)
