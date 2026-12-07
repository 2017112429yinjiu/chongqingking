"""Compose the department store's six original print sheets for the game atlas."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

root = Path(__file__).resolve().parent
assets = root / "finishes"
font_path = root.parents[1] / "assets_incoming/r20_noto/NotoSansCJKsc-Bold.otf"
art = Image.open(assets / "shop_poster_art.png").convert("RGB")
w,h = 512,720
atlas = Image.new("RGB",(3*w,2*h))
rng = np.random.default_rng(311)
ink = "#39382e"


def line(draw,xy,text,size,colour=ink):
    draw.text(xy,text,font=ImageFont.truetype(str(font_path),size),fill=colour,anchor="lt")


for i,title in enumerate(["家电展销","山城春茶","轻装出行","百货通讯","货运交接单","山城晚讯"]):
    page=Image.new("RGB",(w,h),("#efe3bc","#e6ddbb","#f2e2bd","#d5ccb2","#e2d1a8","#e5d9b9")[i])
    draw=ImageDraw.Draw(page)
    if i<3:
        stripe=("#923b2a","#245749","#245069")[i]
        line(draw,(20,15),"山 城 百 货    /    "+("家电部","茶叶部","旅行用品")[i],21,stripe)
        draw.rectangle((20,48,492,52),fill=stripe)
        img=art.crop((round(i*art.width/3)+4,0,round((i+1)*art.width/3)-4,art.height))
        page.paste(ImageOps.fit(img,(472,495)),(20,65))
        line(draw,(22,578),title,69,stripe)
        line(draw,(24,672),("收音试听　｜　布匹配售","盖碗品茗　｜　店内候座","晴雨伞具　｜　箱包修配")[i],22,stripe)
    elif i==4:
        line(draw,(24,24),"收货组     内部留存",22)
        line(draw,(24,72),title,64,"#823e31")
        line(draw,(26,164),"日期   六月廿四日       早班",24)
        for n,s in enumerate(["货名              件数        验收","搪瓷面盆         十二        已点","印花布匹         六卷        已点","红壳暖瓶         四件        待验","竹编提篮         八只        已点","木壳座钟         两台        待验"]):
            yy=230+n*58
            draw.line((25,yy-10,485,yy-10),fill="#807153",width=2)
            line(draw,(32,yy),s,23)
        draw.rectangle((312,603,476,670),outline="#974b3d",width=5)
        line(draw,(328,618),"收货组",34,"#974b3d")
    else:
        line(draw,(22,18),"山城百货编印      门市阅报栏",18)
        line(draw,(20,49),title,65)
        draw.rectangle((21,134,488,140),fill=ink)
        line(draw,(23,154),("春茶到店  老茶客又相聚","码头来信  山城渡船记")[i==5],32)
        img=ImageOps.grayscale(art.crop((art.width*2//3,0,art.width,art.height//2)))
        page.paste(ImageOps.colorize(ImageOps.fit(img,(208,159)),"#4c483a","#daceac"),(24,208))
        body=["清晨渡口的雾气渐渐散开","沿街店铺陆续推开木门","本店新到春茶已经上柜","路过的街坊请进来歇脚","一杯盖碗茶配一张晚报","楼上窗边留着两张木凳","钟表师傅带来修好的座钟","午后江面响起了汽笛声"]
        for col in range(2):
            for j in range(24):
                yy=213+20*j
                if col==0 and yy<378: continue
                line(draw,(24+240*col,yy),body[(j+col+i)%len(body)],15)
    arr=np.asarray(page,dtype=float).copy()
    yy,xx=np.mgrid[:h,:w]
    edge=np.minimum(np.minimum(xx,w-1-xx),np.minimum(yy,h-1-yy))
    age=6*np.exp(-edge/10)+rng.normal(0,2,(h,w))
    age+=4*np.exp(-((yy-(.57+i*.015)*h)/2.8)**2)
    arr-=age[:,:,None]*[.70,.95,1.25]
    atlas.paste(Image.fromarray(np.uint8(np.clip(arr,0,255))),((i%3)*w,(i//3)*h))
atlas.save(assets/"shop_prints_color.jpg",quality=94,subsampling=0)

# Irregular tide marks, paint flakes and dry-brush scoring. Fade every edge.
ww,hh=768,256
yy,xx=np.mgrid[:hh,:ww]
cloud=np.zeros((hh,ww))
for _ in range(42):
    cx,cy=rng.uniform(0,ww),rng.normal(180,47)
    cloud+=rng.uniform(.14,.63)*np.exp(-.5*((xx-cx)/rng.uniform(7,65))**2-.5*((yy-cy)/rng.uniform(3,20))**2)
noise=rng.normal(0,1,(hh,ww))
edge=np.clip(np.minimum.reduce([xx,ww-1-xx,yy,hh-1-yy])/25,0,1)
alpha=np.clip((cloud-.12+.20*noise)*137,0,180)*edge
col=np.where((noise>.67)[:,:,None],np.array([171,152,117]),np.array([96,84,65]))
rgba=np.dstack((col,alpha)).astype(np.uint8)
Image.fromarray(rgba).save(assets/"wall_scuffs.png",optimize=True)
