"""Original three-colour department-store prints. The typeface is the project's OFL Noto."""
from functools import lru_cache
from pathlib import Path
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SOURCE = Path(__file__).resolve().parent
FONT = SOURCE.parents[1] / "assets_incoming/r20_noto/NotoSansCJKsc-Bold.otf"
PAPER, TEAL, RED, INK, GOLD = "#e7d9b8", "#43736b", "#ac4633", "#263e3c", "#dba556"


@lru_cache
def font(size):
    return ImageFont.truetype(str(FONT), size)


def print_page(index, heading, subhead):
    page = Image.new("RGB", (480, 600), PAPER)
    d = ImageDraw.Draw(page)
    d.rectangle((14, 14, 465, 585), outline=INK, width=3)
    d.text((33, 22), "山城百货    •    重庆", font=font(18), fill=INK)
    d.line((32, 59, 448, 59), fill=INK, width=3)
    d.text((32, 65), heading, font=font(72), fill=RED)
    d.rectangle((32, 168, 448, 452), fill=TEAL)
    if index in (0, 2):
        d.ellipse((317, 187, 398, 268), fill=GOLD)
        for y, colour in [(300, "#8fa593"), (355, "#617e71"), (404, INK)]:
            d.polygon([(32,y-12),(102,y-42),(182,y-20),(259,y-70),(347,y-31),(448,y-60),
                       (448,452),(32,452)],fill=colour)
        if index==0:
            for dy in [0,6]: d.line((32,210+dy,448,307+dy),fill=INK,width=3)
            for x,y in [(120,232),(284,270)]:
                d.line((x,y,x,y+25),fill=PAPER,width=5)
                d.rounded_rectangle((x-31,y+22,x+30,y+59),5,fill=RED,outline=PAPER,width=3)
                for j in range(3): d.rectangle((x-24+17*j,y+27,x-12+17*j,y+40),fill=PAPER)
        else:
            d.polygon([(32,437),(448,340),(448,363),(32,452)],fill=PAPER)
            for j in range(9):
                x=65+j*45; y=428-j*10
                d.line((x,y,x,y+21),fill=RED,width=5)
            for j in range(3):
                x=153+j*67;y=387-j*15
                d.rounded_rectangle((x,y-17,x+60,y+3),3,fill=RED,outline=PAPER,width=2)
                for k in range(4): d.rectangle((x+6+k*13,y-12,x+13+k*13,y-5),fill=PAPER)
    else:
        for x,y,r in [(180,298,96),(322,363,68),(343,225,31)]:
            for j in range(12):
                a=j*math.tau/12
                d.line((x+math.sin(a)*r*.8,y+math.cos(a)*r*.8,
                        x+math.sin(a)*r,y+math.cos(a)*r),fill=GOLD,width=10)
            for frac in (.83,.61,.23): d.ellipse((x-r*frac,y-r*frac,x+r*frac,y+r*frac),outline=PAPER,width=4)
            for j in range(4):
                a=j*math.pi/2+.36
                d.line((x,y,x+math.sin(a)*r*.62,y+math.cos(a)*r*.62),fill=PAPER,width=5)
    d.text((34,465),subhead,font=font(30),fill=INK)
    d.line((34,523,446,523),fill=RED,width=4)
    d.text((34,536),["第 八 期     •     图画月刊","走时校对     •     零件配换","出门远行     •     轻装随行"][index],
           font=font(18),fill=INK)
    return page


def scale_face():
    page=Image.new("RGB",(480,600),PAPER)
    d=ImageDraw.Draw(page)
    cx,cy=240,300
    # The square print maps onto a circular face; account for its pixel aspect.
    def at(a,r):
        return (cx+math.cos(a)*r,cy+math.sin(a)*r*1.25)
    for i in range(51):
        angle=math.radians(135+270*i/50)
        d.line((at(angle,189 if i%5 else 169),at(angle,208)),fill=INK,width=2 if i%5 else 6)
        if i%5==0:
            d.text(at(angle,141),str(i),font=font(29),anchor="mm",fill=INK)
    d.text((240,362),"公斤",font=font(32),anchor="mm",fill=RED)
    d.text((240,424),"行李台秤",font=font(24),anchor="mm",fill=INK)
    return page


def main():
    atlas=Image.new("RGB",(1920,600))
    for i,(name,sub) in enumerate([("山城画报","索道上的两江"),("钟表修配","机芯与擒纵"),("旅行用品","从山城出发")]):
        atlas.paste(print_page(i,name,sub),(480*i,0))
    atlas.paste(scale_face(),(1440,0))
    rng=np.random.default_rng(812)
    rgb=np.asarray(atlas,dtype=np.int16)+rng.normal(0,3.2,(600,1920,1))
    Image.fromarray(np.uint8(rgb.clip(0,255))).save(SOURCE/"finishes"/"market_print_color.jpg",quality=94)


if __name__=="__main__":
    main()
