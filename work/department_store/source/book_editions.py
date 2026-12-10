"""Original two-colour jackets for the bookshop, printed four titles per row."""
from pathlib import Path
from math import sin
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parent
font_path = root.parents[1] / "assets_incoming/r20_noto/NotoSansCJKsc-Bold.otf"
def font(size):
    return ImageFont.truetype(str(font_path), size)

titles = ["江岸来信","坡上人家","雾港短篇","山城诗选","渡口奇遇","小小售票员","山城画报","周末影刊","方格练习簿","作文簿","速写本","绘图纸"]
paper = ["#efe0bc","#d4dfcc","#ebbfa1","#e4d9be"]
inks = ["#1c4546","#803c33","#2f4e68","#384d3f"]
atlas = Image.new("RGB",(1024,960))
for i,title in enumerate(titles):
    bg,ink = paper[i%4],inks[i%4]
    book = Image.new("RGB",(256,320),bg)
    d = ImageDraw.Draw(book)
    d.rectangle((3,3,13,319),fill=ink)
    d.line((26,32,239,32),fill=ink,width=2)
    d.text((26,9),"山城书社   ·   渝州印本",font=font(13),fill=ink)
    d.text((23,43),title,font=font(38 if len(title)<6 else 32),fill=ink)
    d.text((26,103),["短篇选集","绘图本","月刊  第六期","课堂用本"][min(i//3,3)],font=font(15),fill=ink)
    if i>=8:
        for y in range(146,248,14):
            d.line((28,y,232,y),fill=ink,width=1)
        if i%2==0:
            for x in range(28,233,14): d.line((x,146,x,244),fill=ink)
        d.rectangle((79,172,183,218),fill=bg,outline=ink,width=2)
        d.text((92,183),"姓  名",font=font(17),fill=ink)
    elif i in (1,5):
        d.rectangle((23,128,239,256),fill=ink)
        for k in range(7):
            x=25+k*31
            d.line((x,216,x+37,168),fill=bg,width=2)
            d.line((x,216,x+18,187,x+37,216),fill=bg,width=3)
        d.rectangle((23,215,239,223),fill=bg)
        for x in [55,188]: d.rectangle((x,191,x+5,245),fill=bg)
    elif i in (2,4):
        d.rectangle((23,137,239,250),fill="#bfc6ac")
        d.polygon([(40,207),(199,207),(184,226),(65,226)],fill=ink)
        d.rectangle((69,187,154,206),fill=bg)
        for j in range(7): d.rectangle((75+j*11,192,80+j*11,197),fill=ink)
        d.rectangle((113,168,122,188),fill=ink)
        for j in range(4): d.arc((121+j*8,154-j*3,146+j*8,179-j*3),195,305,fill=ink,width=2)
        for x in range(30,210,32): d.line((x,235,x+20,235),fill=ink,width=2)
    elif i==7:
        d.rectangle((22,129,239,256),fill=ink)
        for x in [36,111,186]:
            d.ellipse((x,157,x+40,198),fill=bg)
            d.pieslice((x-13,193,x+53,263),183,357,fill=bg)
        for x in range(29,233,17): d.rectangle((x,137,x+7,142),fill=bg)
    else:
        sun_x=68+(i*29)%135
        d.ellipse((sun_x-24,132,sun_x+24,180),fill=["#bd6846","#b3955e"][i%2])
        for layer in range(2):
            ridge=[(x,193+layer*31+int(13*sin(x*.026+i)+9*sin(x*.051+layer))) for x in range(23,243,4)]
            d.polygon(ridge+[(239,252),(23,252)],fill=ink if layer else "#a6a78a")
        for j in range(4+i%3):
            x=35+j*29
            y=207+(j*7+i*3)%15
            d.rectangle((x,y,x+16,246),fill=bg)
            for wy in range(y+3,240,7):
                d.rectangle((x+3,wy,x+5,wy+3),fill=ink)
                d.rectangle((x+10,wy,x+12,wy+3),fill=ink)
        d.line((23,254,239,254),fill=ink,width=2)
    d.text((26,276),"山城书社发行",font=font(17),fill=ink)
    d.text((196,279),f"{i+1:02d}",font=font(16),fill=ink)
    atlas.paste(book,(256*(i%4),320*(i//4)))
atlas.save(root/"finishes/book_jackets_color.jpg",quality=94)

