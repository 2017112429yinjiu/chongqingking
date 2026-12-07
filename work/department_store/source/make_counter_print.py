"""Typeset the shop's original reading notices, ledger pages and numbered labels."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

root=Path(__file__).resolve().parent
assets=root/"finishes"
font_file=root.parents[1]/"assets_incoming/r20_noto/NotoSansCJKsc-Bold.otf"
art=Image.open(assets/"shop_poster_art.png")
page_w,page_h=448,560
atlas=Image.new("RGB",(page_w*4,page_h*2))
rng=np.random.default_rng(2487)

def text(d,x,y,value,size,ink="#403b31",anchor="lt"):
    d.text((x,y),value,font=ImageFont.truetype(str(font_file),size),fill=ink,anchor=anchor)

for i in range(8):
    page=Image.new("RGB",(page_w,page_h),["#e6cf9d","#d5d0aa","#e6d9b6","#cfd9cd","#e3d6b2","#e3d6b2","#dfcd98","#d4bf94"][i])
    d=ImageDraw.Draw(page)
    if i<4:
        ink=["#8c382b","#34584b","#314956","#545244"][i]
        text(d,22,19,"山 城 百 货   ·   门 市 阅 报 栏",17,ink)
        text(d,19,53,["街坊来信","茶讯","山城晚报","招领启事"][i],58,ink)
        d.rectangle((22,125,425,131),fill=ink)
        text(d,23,148,["渡口新班次","今年春茶到柜","江上轮渡纪事","请到寄存处认领"][i],31,ink)
        crop=art.width//3
        col=[2,1,2,0][i]
        pic=ImageOps.grayscale(art.crop((col*crop+4,10,(col+1)*crop-4,art.height-10)))
        size=(400,110) if i%2==0 else (170,160)
        page.paste(ImageOps.colorize(ImageOps.fit(pic,size),"#555448","#d7c69c"),(23,202))
        body=["清早渡口的雾渐渐散开","百货门前来了第一班车","柜台备好了盖碗和春茶","请妥善保管随身的行李","当班店员收到街坊来信","消息刊登在今天的阅报栏"]
        for col in range(2):
            for row in range(12):
                y=209+row*25
                if y<202+size[1]+8 and (size[0]>190 or col==0): continue
                text(d,24+201*col,y,body[(row+col+i)%len(body)],16)
        d.line((22,523,426,523),fill=ink,width=2)
        text(d,24,532,"门市编印   ·   第 %02d 期"%(18+i),14,ink)
    elif i in (4,5):
        text(d,25,20,"内部单据  /  收货组",18,"#815047")
        text(d,25,57,["商品入库明细","点件复核记录"][i-4],40)
        text(d,25,118,"月份  十二月       柜组  百货部",17)
        for k in range(12): d.line((23,164+29*k,425,164+29*k),fill="#8c9080",width=2)
        for x in [23,99,281,356,425]: d.line((x,164,x,483),fill="#8c9080",width=2)
        for j,title in enumerate(["日期","货品名称","件数","复核"]): text(d,[33,115,293,366][j],171,title,16)
        for j in range(7+(i-4)):
            y=198+j*29
            text(d,30,y,"12.%02d"%(j+1),15,"#4f6576")
            text(d,110,y,["川茶  春芽","雨伞  中号","搪瓷脸盆","旧刊合订本","布匹  靛蓝","座钟配件","热水瓶","画报"][j],16,"#465d70")
            text(d,299,y,str(2+j*3),16,"#465d70")
            if j%3: text(d,371,y,"周",17,"#465d70")
        d.ellipse((338,401,421,484),outline="#a44a3d",width=4)
        text(d,350,432,"已核",23,"#a44a3d")
        text(d,26,506,"经手人    李明             第 %d 页"%(i+13),18)
    else:
        for k in range(21):
            x=(k%3)*page_w/3; y=(k//3)*page_h/7
            d.rectangle((x+4,y+4,x+page_w/3-5,y+page_h/7-5),outline="#806b46",width=2)
            if i==6:
                text(d,x+74,y+42,"%02d"%(k+1),44,"#354842","mm")
            else:
                text(d,x+74,y+28,["表带","游丝","齿轮","表冠","发条"][k%5],25,"#494538","mm")
                text(d,x+74,y+56,"件号  %03d"%(208+k),15,"#805042","mm")
    data=np.asarray(page).astype(float)
    yy,xx=np.mgrid[:page_h,:page_w]
    edge=np.minimum.reduce([xx,page_w-1-xx,yy,page_h-1-yy])
    patina=6*np.exp(-edge/10)+rng.normal(0,1.7,edge.shape)
    page=Image.fromarray(np.uint8(np.clip(data-patina[:,:,None],0,255)))
    atlas.paste(page,((i%4)*page_w,(i//4)*page_h))
atlas.save(assets/"counter_print_color.jpg",quality=93,subsampling=0)
