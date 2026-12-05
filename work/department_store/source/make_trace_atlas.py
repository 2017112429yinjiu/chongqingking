"""Draw the store's original ageing, paper and vegetable surfaces into one RGBA atlas."""
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SOURCE = Path(__file__).resolve().parent
FONT = SOURCE.parents[1] / "assets_incoming/r20_noto/NotoSansCJKsc-Bold.otf"
S = 256
rng = random.Random(603)
noise = np.random.default_rng(603)
Y, X = np.mgrid[0:S, 0:S]


def field(size):
    pixels = noise.integers(0, 256, (size, size), dtype=np.uint8)
    return np.asarray(Image.fromarray(pixels).resize((S,S), Image.Resampling.BICUBIC)).astype(float) / 255


def ink(rgb, mask, variation=8):
    grain = (field(22)-.5)*variation + noise.normal(0, variation*.25, (S,S))
    pixels = np.zeros((S,S,4), np.uint8)
    pixels[:,:,:3] = np.clip(np.array(rgb)[None,None,:] + grain[:,:,None],0,255)
    pixels[:,:,3] = np.clip(mask,0,255)
    return Image.fromarray(pixels)


def feather(mask):
    # Gutters at every tile edge also protect the lower mip levels.
    return mask * np.clip(np.minimum.reduce([X,Y,S-1-X,S-1-Y])/12,0,1)


def dirt():
    centre = np.exp(-((X-128)/101)**4 - ((Y-130)/62)**2)
    grain = field(8)*.43 + field(36)*.31 + field(128)*.26
    return ink((80,69,47),feather(centre*np.clip((grain-.21)*235,0,150)))


def sole():
    m = Image.new("L",(S,S))
    d = ImageDraw.Draw(m)
    d.ellipse((67,11,170,143),fill=197)
    d.polygon([(73,85),(168,76),(156,137),(133,159),(88,152)],fill=198)
    d.rounded_rectangle((84,166,151,236),radius=22,fill=199)
    d=ImageDraw.Draw(m)
    for y in range(23,238,14):
        d.line([(62,y-9),(115,y+6),(176,y-13)],fill=9,width=4)
    d.line([(117,15),(126,70),(116,123)],fill=4,width=6)
    return ink((94,84,64),np.array(m.filter(ImageFilter.GaussianBlur(.8)))*np.clip((field(12)*.5+field(78)*.5-.18)*1.33,0,1))


def wheels():
    m = Image.new("L",(S,S)); d = ImageDraw.Draw(m)
    for edge in (39,171):
        for i in range(7):
            pts = [(edge+2*i+int(28*((y-65)/180)**2+3*math.sin(y/67)),y) for y in range(7+i*2,249-i*2,3)]
            d.line(pts,fill=92+i*11,width=2)
    return ink((57,52,46),feather(np.array(m.filter(ImageFilter.GaussianBlur(.7)))*(field(21)*.6+field(96)*.4)))


def water():
    rad = np.hypot((X-127)/96,(Y-131)/67) + .19*(field(6)-.5) + .046*(field(17)-.5)
    inside = np.clip((1-rad)*42,0,1)
    ring = np.exp(-((rad-.985)/.032)**2)
    return ink((105,98,76),feather((inside*(28+36*field(6))+ring*89)*(field(65)*.35+.65)),4)


def tea():
    r=np.hypot((X-131)/88,(Y-127)/84)+.017*(field(12)-.5)
    phi=np.arctan2(Y-127,X-131)
    ring=np.exp(-((r-.94)/(.031+.05*(.5+.5*np.sin(phi))))**2)
    drops=np.exp(-((X-209)/11)**4-((Y-166)/9)**4)+.7*np.exp(-((X-227)/4)**2-((Y-180)/5)**2)
    return ink((107,54,17),feather(190*ring*(.56+.44*np.sin(phi*1.5)**2)+drops*100))


def rub():
    m=Image.new("L",(S,S)); d=ImageDraw.Draw(m)
    for i in range(100):
        x=rng.randint(12,183); y=int(rng.gauss(129,20))
        d.line((x,y,min(244,x+rng.randrange(5,67)),y+rng.choice((-2,-1,0,1))),fill=rng.randint(48,174),width=rng.choice((1,1,2,3)))
    return ink((68,57,45),feather(np.array(m)*(field(44)*.6+.4)))


def spray():
    m=Image.new("L",(S,S)); d=ImageDraw.Draw(m)
    for _ in range(51):
        x=rng.gauss(124,43); y=rng.gauss(135,42); r=rng.uniform(1,10)
        d.ellipse((x-r,y-r*.66,x+r,y+r*.66),fill=rng.randint(28,72),outline=rng.randint(68,151),width=max(1,round(r/5)))
    return ink((100,95,73),feather(np.array(m)))


def swept():
    radius = np.hypot((X-67)/215,(Y+21)/175)
    strokes = np.exp(-((radius-.93)/.20)**2) * (np.sin((radius+field(8)*.009)*252)*.22+.78)
    return ink((102,89,67),feather(strokes*(field(12)*47+field(76)*33)))


def rush_mat():
    dirt_field=field(11)*.50+field(64)*.24+field(240)*.26
    ribs=np.sin((Y+field(7)*1.3)*1.72)*7 + np.cos(X*2.1+Y*.28)*6
    rim=np.minimum.reduce([X,Y,S-1-X,S-1-Y])
    worn=np.exp(-((X-128)/80)**2-((Y-134)/118)**2)
    im=ink((130,92,49),np.full((S,S),255))
    fib=np.asarray(im).copy()
    tone=(dirt_field-.50)*86+ribs-worn*18
    fib[:,:,:3]=np.clip(np.array([130,92,49])+tone[:,:,None],0,255)
    fib[rim<9,:3]=(68,55,39)
    fib[(rim>=9)&(rim<13),:3]=(159,127,82)
    return Image.fromarray(fib)


def paper(kind):
    colors=[(217,194,141),(188,177,149),(156,118,72),(211,163,116)]
    grain=field(11)*.45+field(120)*.55
    im=ink(colors[kind],np.full((S,S),255),15)
    d=ImageDraw.Draw(im)
    def write(x,y,s,t,c):
        d.text((x,y),t,font=ImageFont.truetype(str(FONT),s),fill=c)
    red=(141,59,40); black=(68,66,51)
    if kind==0 or kind==3:
        header="山城百货" if kind==0 else "零 售 价 签"
        write(22,20,35,header,red)
        d.line((15,84,240,84),fill=red,width=4)
        write(18,93,17,"验收联   数量   金额" if kind==0 else "货号   单位   名称",black)
        for y in (130,156,182,207): d.line((16,y,238,y),fill=(145,123,97),width=2)
        for x in (30,119,182): d.line((x,126,x,209),fill=(145,123,97),width=1)
        write(141,211,17,"№  0276",red)
    elif kind==1:
        write(19,12,41,"山 城 晚 报",black)
        d.line((14,79,241,79),fill=black,width=4)
        stories=("百货新到春茶 茶座今日开门","山城街坊 邻里旧闻","沿江小记   本埠消息")
        for i in range(3):
            for j in range(11):
                write(13+i*79,87+j*13,8,stories[(j+i)%3][:rng.randint(6,9)],black)
    else:
        for x in range(0,S,5): d.line((x,8,x+3,249),fill=(144,109,66),width=1)
        d.line((16,112,239,117),fill=(119,88,58),width=3)
    im.putalpha(Image.fromarray(np.uint8(np.clip((grain*14+241),0,255))))
    return im


def leaf(kind):
    green=[(91,123,56),(157,156,61),(132,158,81)][kind]
    f=field(8)*.45+field(25)*.3+field(100)*.25
    fold=np.sin(X*.092+Y*.058+field(7)*3)*6
    texture=ink(green,np.full((S,S),255),8)
    arr=np.asarray(texture).copy()
    arr[:,:,:3]=np.clip(arr[:,:,:3]+((f-.47)*70+fold)[:,:,None],0,255)
    im=Image.fromarray(arr); d=ImageDraw.Draw(im)
    vein=(188,196,118) if kind!=1 else (203,191,110)
    for y in range(30,226,24):
        for sign in (-1,1):
            end=128+sign*rng.randint(70,121)
            d.line([(128,y+8),(128+sign*31,y-2),(end,y-rng.randrange(24,49))],fill=vein,width=2)
    for y in range(6,252):
        w=round(1+7*(y/252)**1.75)
        d.line((128-w,y,128+w,y),fill=(203,208,139),width=1)
    return im


if __name__=="__main__":
    tiles=[dirt(),sole(),wheels(),water(),tea(),rub(),spray(),swept(),
           *(paper(k) for k in range(4)),*(leaf(k) for k in range(3)),rush_mat()]
    atlas=Image.new("RGBA",(4*S,4*S))
    for i,tile in enumerate(tiles):
        atlas.paste(tile,((i%4)*S,(i//4)*S))
    atlas.save(SOURCE/"finishes/use_traces.png",optimize=True)
