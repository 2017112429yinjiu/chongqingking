"""Self-authored glass colour and roughness at pane scale; no photographic source pixels."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
out=Path(__file__).resolve().parents[4]/'project/chongqing_godot_v05/assets/district_500/return22_textures'
out.mkdir(exist_ok=True)
rng=np.random.default_rng(220021)
n=256
u,v=np.meshgrid(np.arange(n)/(n-1),np.arange(n)/(n-1))
low=np.asarray(Image.fromarray(rng.integers(1,250,(7,13),dtype=np.uint8)).resize((n,n),Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(6)),float)/255
film=2.9*np.sin(u*23.+v*1.3)+7.5*low+2.1*rng.normal(size=(n,n))
horizon=np.tanh((v-.63+np.sin(u*5)*.08)*9)
frame=np.exp(-np.minimum(u,1-u)*33)*.27
c=np.stack((61-11*horizon,83-12*horizon,91-14*horizon),axis=-1)*(1-frame[...,None]) + film[...,None]
Image.fromarray(np.clip(c,0,255).astype('uint8')).save(out/'patinated-glass.jpg',quality=91)
Image.fromarray(np.clip(62.+35*low+15*frame+film*.35,0,255).astype('uint8')).save(out/'glass-roughness.png')
# Small ripples of old float glass stay much finer than the aluminium frames.
height=low*.10+np.sin(u*47+v*8)*.009
dv,du=np.gradient(height)
normal=np.dstack((-du*4,-dv*4,np.ones_like(du)))
normal/=np.linalg.norm(normal,axis=2,keepdims=True)
Image.fromarray(np.uint8(np.clip(normal*.5+.5,0,1)*255)).save(out/'glass-normal.png')
