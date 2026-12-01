"""Build the shop's own material maps. No panorama pixels are used."""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter

def generate(folder,font):
    folder.mkdir(parents=True,exist_ok=True)
    rng=np.random.default_rng(4319)
    size=768
    y,x=np.mgrid[0:size,0:size]
    def noise(w,h):
        value=rng.integers(0,255,(h,w),dtype=np.uint8)
        return (np.asarray(Image.fromarray(value).resize((size,size),Image.Resampling.BICUBIC)).astype(float)-128)/128
    broad=noise(12,12)*.52+noise(37,37)*.28
    def surface(name,cols,rows,mortar,base,stagger):
        row=y*rows/size;offset=.5*(np.floor(row)%2) if stagger else 0
        col=x*cols/size+offset;i=np.floor(col).astype(int)%cols;j=np.floor(row).astype(int)
        d=np.minimum(np.minimum(col%1,1-col%1)*size/cols,np.minimum(row%1,1-row%1)*size/rows)
        grain=rng.normal(0,1.5,(size,size))
        wear=np.clip((d+grain*.24-.55)/(1.15 if stagger else .83),0,1)
        tile=rng.normal(0,4.8 if stagger else 5.5,(rows,cols))[j,i]
        f=(broad*(13 if stagger else 9)+tile+grain)[...,None]
        paint=(np.array(base)+f)*wear[...,None]+(np.array(mortar)+grain[...,None])* (1.-wear[...,None])
        z=wear*(.70 if stagger else .53)+grain*.031+broad*.10
        dx=(np.roll(z,-1,axis=1)-np.roll(z,1,axis=1))*.72
        dy=(np.roll(z,-1,axis=0)-np.roll(z,1,axis=0))*.72
        normal=np.stack([-dx,dy,np.ones_like(z)],axis=-1)
        normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
        def save(suffix,a):Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(folder/(name+'-'+suffix+'.jpg'),quality=91,subsampling=0)
        save('albedo',paint);save('normal',(normal*.5+.5)*255)
        save('rough',np.where(wear>.6,(188 if stagger else 151)+tile*.7+grain,217+broad*9))
    surface('grey-brick',6,22,(148,148,142),(93,98,99),True)
    surface('grey-flags',7,12,(102,106,102),(153,157,151),True)
    surface('celadon',48,48,(117,128,125),(163,181,174),False)
    W,H=1168,204
    pat=np.resize((broad*4+rng.normal(0,1.45,(size,size))).ravel(),(H,W))
    board=Image.fromarray(np.clip(np.array([41,75,61])+pat[...,None],0,255).astype('uint8'))
    d=ImageDraw.Draw(board)
    d.rounded_rectangle((4,4,W-5,H-5),radius=4,outline=(141,143,115),width=4)
    d.line((19,17,W-20,17),fill=(119,138,114),width=2); d.line((19,H-22,W-20,H-22),fill=(117,132,103),width=2)
    f=ImageFont.truetype(str(font),128)
    for k,ch in enumerate('生活超市'):
        position=(138+k*164,96)
        d.text((position[0]+2,100),ch,font=f,anchor='mm',fill=(39,44,36),stroke_width=1)
        d.text(position,ch,font=f,anchor='mm',fill=(222,185,103) if k>1 else (197,123,89))
    for i in (14,W//2,W-15):
        for j in (12,H-13): d.ellipse((i-3,j-3,i+3,j+3),fill=(92,98,81),outline=(160,163,145))
    board.save(folder/'enamel-shop.jpg',quality=94,subsampling=0)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--font',required=True,type=Path)
    a=p.parse_args();generate(a.output,a.font)
