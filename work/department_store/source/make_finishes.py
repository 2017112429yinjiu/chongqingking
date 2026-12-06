"""Author the department store's tiling PBR maps and printed stock labels.

Run with Python, NumPy and Pillow. Inputs are the original, licensed local
scans. All generated maps are also packed in the editable Blender scene.
"""
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
OUT = HERE / "finishes"
OUT.mkdir(exist_ok=True)
LIBRARY = WORK / "project/chongqing_blender_v05/materials"
CREDITS = json.loads((WORK / "project/chongqing_godot_v05/docs/MATERIAL_PROVENANCE.json").read_text(encoding="utf-8-sig"))
SOURCES = {}
FONT = WORK / "assets_incoming/r20_noto/NotoSansCJKsc-Bold.otf"


def scan(source, size):
    paths = {k: LIBRARY / v for k, v in source["maps"].items()}
    SOURCES[source["source_url"]] = {
        "authors": source["authors"], "license": source["license"],
        "inputs": {p.relative_to(WORK).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                   for p in paths.values()},
    }
    return {k: np.array(Image.open(p).convert("RGB").resize((size,size), Image.Resampling.LANCZOS),
                        dtype=np.float32) / 255 for k,p in paths.items()}


def save(name, array, suffix):
    im = Image.fromarray(np.uint8(np.clip(array,0,1)*255+.5))
    im.save(OUT / f"{name}_{suffix}.jpg", quality=94, subsampling=0)


def luminance(rgb):
    return rgb @ np.array([.2126,.7152,.0722], dtype=np.float32)


def tint(rgb, base, strength):
    luma = luminance(rgb)
    delta = (luma - luma.mean()) * strength
    return np.asarray(base)[None,None,:] + delta[:,:,None]


def surface(name, maps, color, rough):
    save(name,color,"color")
    save(name,maps["nor_gl"],"normal")
    save(name,rough,"rough")


def materials():
    records = CREDITS["assets"]
    wood = scan(records["timber"],1024)
    floor_dir = WORK / "assets_incoming/r24_noodle/old_mosaic_floor"
    meta = json.loads((floor_dir/"PROVENANCE.json").read_text(encoding="utf-8-sig"))
    floor_maps = {}
    for channel,entry in zip(("diff","nor_gl","rough"),meta["files"]):
        path = floor_dir / entry["file"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == entry["sha256"]
        floor_maps[channel] = path
    mosaic = scan({"source_url":meta["source"],"license":meta["license"],"authors":[meta["author"]],
                   "maps":floor_maps},1024)
    # Preserve the coloured chips in the scan, lift the binder towards the
    # grey-beige of polished terrazzo and soften the original recessed joints.
    floor_color = tint(mosaic["diff"],(.61,.585,.535),.78) + .26*(mosaic["diff"]-luminance(mosaic["diff"])[:,:,None])
    surface("floor",mosaic,floor_color,.22+.26*mosaic["rough"][:,:,0])
    surface("wood",wood,wood["diff"] * (.94,.83,.76) + (.055,.045,.036),.23+.26*wood["rough"][:,:,0])
    plaster = scan(records["plaster"],768)
    surface("plaster",plaster,tint(plaster["diff"],(.805,.763,.659),.63),.72+.23*plaster["rough"][:,:,0])
    concrete = scan(records["concrete"],768)
    surface("stone",concrete,tint(concrete["diff"],(.56,.55,.505),.70),.52+.38*concrete["rough"][:,:,0])
    road = scan(records["asphalt"],512)
    surface("street",road,tint(road["diff"],(.36,.365,.35),.83),.52+.43*road["rough"][:,:,0])
    soil = scan(records["ground_dirt"],512)
    surface("bank",soil,tint(soil["diff"],(.37,.385,.30),.65),.73+.25*soil["rough"][:,:,0])


def wall_tiles():
    n = 768
    y,x = np.mgrid[:n,:n]
    cell = 128
    a,b = (x+.5)%cell,(y+.5)%cell
    edge = np.minimum.reduce([a,b,cell-a,cell-b])
    glaze = np.clip((edge-.85)/2.2,0,1)
    rng = np.random.default_rng(529)
    shade = rng.normal(0,.015,(6,6))[y//cell,x//cell]
    shade += .008*np.sin(2*np.pi*a/cell)*np.sin(2*np.pi*b/cell)
    grain = rng.normal(0,.0045,(n,n))
    for name,base in [("dado",(.445,.537,.456)),("ivory_tile",(.806,.788,.690))]:
        enamel = np.array(base) + (shade+grain)[:,:,None]
        mortar = np.array((.525,.525,.475)) + grain[:,:,None]
        save(name,mortar*(1-glaze[:,:,None])+enamel*glaze[:,:,None],"color")
    relief = np.clip((edge-1)/3.7,0,1)
    dx = (np.roll(relief,1,1)-np.roll(relief,-1,1))*.34
    dy = (np.roll(relief,-1,0)-np.roll(relief,1,0))*.34
    vec = np.stack([dx,dy,np.ones_like(dx)],axis=2)
    save("dado",.5+.5*vec/np.linalg.norm(vec,axis=2)[:,:,None],"normal")
    save("dado",.72*(1-glaze)+(.25+shade+grain)*glaze,"rough")


def print_labels():
    # Cylindrical wrappers repeat twice around each tin. These are fictional
    # house brands and the raster lettering uses the project's OFL font.
    for key,title,field,ink in [
            ("biscuit","山城饼干","#9b3727","#fff0c1"),
            ("tea_tin","沱 茶","#2c594b","#f6db99")]:
        im = Image.new("RGB",(768,224),field)
        draw = ImageDraw.Draw(im)
        for y in (9,15,203,210):
            draw.line((0,y,768,y),fill="#ddb36d",width=3)
        for centre in (192,576):
            draw.rounded_rectangle((centre-131,36,centre+131,161),24,outline="#d7ae6c",width=3)
            draw.text((centre,93),title,font=ImageFont.truetype(str(FONT),49),fill=ink,anchor="mm")
            draw.text((centre,181),"山 城 百 货",font=ImageFont.truetype(str(FONT),15),fill=ink,anchor="mm")
            for side in (-1,1):
                px=centre+side*163
                draw.polygon([(px,73),(px+12,98),(px,123),(px-12,98)],outline=ink,width=3)
        im.save(OUT/f"{key}_color.jpg",quality=96,subsampling=0)


def shop_finishes():
    rng = np.random.default_rng(1912)
    # One seven-course section, with deposits and trolley rubs concentrated
    # in the bottom two courses. The normal still follows the tile joints.
    for channel in ("color","rough","normal"):
        tile = np.asarray(Image.open(OUT/f"dado_{channel}.jpg").convert("RGB"))
        pixels = np.tile(tile,(2,2,1))[:896].astype(float)
        if channel == "color":
            yy,xx=np.mgrid[:896,:1536]
            dust=np.exp(-(895-yy)/42)*(.19+.067*np.sin(2*np.pi*xx/1536))
            pixels*=1-dust[:,:,None]
        surface_image=Image.fromarray(pixels.clip(0,255).astype("uint8"))
        if channel=="color":
            brush=ImageDraw.Draw(surface_image,"RGBA")
            for _ in range(105):
                x=int(rng.integers(5,1510))
                y=int(893-rng.gamma(1.9,48))%896
                length=int(rng.integers(4,47))
                brush.line((x,y,x+length*.5,y-1,x+length,y-2),fill=(55,52,43,92),width=2)
            for _ in range(17):
                x=int(rng.integers(8,1500)); y=int(rng.integers(690,894))
                brush.polygon([(x,y),(x+9,y-2),(x+5,y+2),(x+1,y+3)],fill=(177,157,124,150))
        surface_image.save(OUT/f"worn_tile_{channel}.jpg",quality=94,subsampling=0)
    with Image.open(OUT/"wood_color.jpg") as source:
        edge=source.crop((0,80,1024,174)).resize((1024,96))
    brush=ImageDraw.Draw(edge,"RGBA")
    for _ in range(270):
        x=int(rng.integers(-20,1024))
        y=int(abs(rng.normal(4,4))) if rng.random()<.8 else int(rng.integers(15,96))
        brush.line((x,y,x+int(rng.integers(3,46)),y+int(rng.integers(-1,2))),
                   fill=(185,145,93,int(rng.integers(45,165))),width=int(rng.integers(1,4)))
    edge.save(OUT/"rubbed_edge_color.jpg",quality=95,subsampling=0)
    for key,title,sub,base,ink in (
            ("soap","桂花香皂","山 城 日 化", "#e7d59c","#7e3a29"),
            ("match","山城火柴","安 全 火 柴", "#d8b075","#244b4e"),
            ("cake","桃酥","传 统 糕 点", "#b94330","#f7e2ab")):
        im=Image.new("RGB",(384,192),base)
        d=ImageDraw.Draw(im)
        d.rectangle((7,7,376,184),outline=ink,width=3)
        d.rectangle((15,15,368,176),outline=ink,width=1)
        for x in (39,345):
            d.polygon([(x-11,98),(x,78),(x+11,98),(x,116)],fill=ink)
        d.text((192,83),title,font=ImageFont.truetype(str(FONT),52),fill=ink,anchor="mm")
        d.text((192,146),sub,font=ImageFont.truetype(str(FONT),18),fill=ink,anchor="mm")
        im.save(OUT/f"{key}_color.jpg",quality=95,subsampling=0)


def split_bamboo():
    y,x = np.mgrid[:384,:384]
    step=24
    warp=(x//step+y//step)%2==0
    across=np.where(warp,x%step,y%step)
    along=np.where(warp,y,x)
    crown=np.sin(np.pi*(across+.5)/step)**.55
    grain=.028*np.cos(across*2.4+.14*np.sin(along*np.pi/48))
    color=np.array([.62,.46,.27])+(.19*crown+grain-.06*warp)[:,:,None]
    save("weave",color,"color")
    dx=(np.roll(crown,1,1)-np.roll(crown,-1,1))*.45
    dy=(np.roll(crown,-1,0)-np.roll(crown,1,0))*.45
    normal=np.stack((dx,dy,np.ones_like(dx)),axis=2)
    save("weave",.5+.5*normal/np.linalg.norm(normal,axis=2)[:,:,None],"normal")
    save("weave",.73-.21*crown,"rough")


def cloth_bolts():
    y,x=np.mgrid[:256,:256]
    thread=np.sin(x*np.pi/2)*.017+np.cos(y*np.pi/2)*.019
    palettes=[
        ("bolt_indigo",[.17,.29,.38],[.78,.77,.62],False),
        ("bolt_madder",[.55,.21,.17],[.85,.70,.47],True),
        ("bolt_jade",[.25,.40,.32],[.75,.80,.61],True),
        ("bolt_ochre",[.71,.53,.31],[.36,.30,.25],False)]
    for name,base,line,checked in palettes:
        bands=(((x%64)<18)*.40+((x%64)<4)*.36+(((x+24)%64)<2)*.66)
        if checked:
            bands+=(((y+6)%64)<16)*.38+(((y+6)%64)<3)*.24
        weight=np.clip(bands,0,.86)[:,:,None]
        colour=np.asarray(base)*(1-weight)+np.asarray(line)*weight+thread[:,:,None]
        save(name,colour,"color")


def tea_papers():
    noise=np.random.default_rng(120604)
    for name,title,ink in [("tea_paper_red","普洱茶饼",(135,53,36)),("tea_paper_green","山城沱茶",(52,90,63))]:
        grain=noise.normal(0,2.6,(384,384,1))
        image=Image.fromarray(np.uint8(np.clip(np.array([223,202,154])+grain,0,255)))
        draw=ImageDraw.Draw(image)
        for edge,pen in [(14,4),(25,2),(49,1)]:
            draw.ellipse((edge,edge,383-edge,383-edge),outline=ink,width=pen)
        for j in range(36):
            angle=j*np.pi/18
            draw.line([(192+r*np.cos(angle),192+r*np.sin(angle)) for r in (151,159)],fill=ink,width=2)
        def print_line(y,text,size):
            draw.text((192,y),text,font=ImageFont.truetype(str(FONT),size),fill=ink,anchor="mm")
        print_line(91,"山 城 茶 庄",27)
        print_line(170,title,58)
        for y in (224,231):
            draw.line((92,y,292,y),fill=ink,width=2)
        print_line(257,"精 制 紧 压 茶",20)
        print_line(291,"净重  三五七克",14)
        image.save(OUT/f"{name}_color.jpg",quality=95,subsampling=0)


def public_signs():
    image=Image.new("RGB",(512,512),(223,215,187))
    draw=ImageDraw.Draw(image)
    for col,row,header,lines,ink in [
        (0,0,"山城百货",("一楼　日用百货","二楼　茶座休息"),(36,69,57)),
        (1,0,"废物箱",("请踏下方踏板",),(39,70,66)),
        (0,1,"万年青",("避强光　勤拭叶",),(61,85,55)),
        (1,1,"收货交接",("点件　核单","拆箱后收好包材"),(119,62,41))]:
        x,y=col*256,row*256
        draw.rectangle((x+7,y+7,x+248,y+248),outline=ink,width=4)
        draw.rectangle((x+13,y+13,x+242,y+242),outline=ink,width=1)
        draw.text((x+128,y+75),header,font=ImageFont.truetype(str(FONT),44),fill=ink,anchor="mm")
        draw.line((x+33,y+113,x+223,y+113),fill=ink,width=3)
        for j,line in enumerate(lines):
            draw.text((x+128,y+153+j*37),line,font=ImageFont.truetype(str(FONT),24),fill=ink,anchor="mm")
    image.save(OUT/"public_signs_color.jpg",quality=94,subsampling=0)


if __name__ == "__main__":
    materials()
    wall_tiles()
    print_labels()
    shop_finishes()
    split_bamboo()
    cloth_bolts()
    tea_papers()
    public_signs()
    (OUT/"sources.json").write_text(json.dumps(SOURCES,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
