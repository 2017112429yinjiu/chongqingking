"""Visible lower-bend public front and the registered cheek of the 34 stair."""
from math import ceil
import numpy as np

def cladding(mesh,ground,brick,cap):
    # East face of the existing 34 stair cheek, independently hit from both R066 eyes.
    lo,hi=165.594,168.220
    face=-67.360
    def top(n):return 46.915+.049*(n-lo)
    for k in range(12):
        n=lo;j=0
        while n<hi-.015:
            t=min(hi,n+(.28 if k%2 and j==0 else .562))
            a,b=n+.006,t-.006
            if b>a:
                ends=[(face-.004,a),(face+.018,a),(face+.018,b),(face-.004,b)]
                lows=[max(ground.h(e,v)-.05,top(v)-(k+1)*.219+.009) for e,v in ends]
                highs=[top(v)-k*.219-.008 for e,v in ends]
                if min(h-l for h,l in zip(highs,lows))>.015:
                    mesh.solid([(*p,z) for p,z in zip(ends,lows)],[(*p,z) for p,z in zip(ends,highs)],brick if (k+j)%6 else cap)
            n=t;j+=1

def opposite_gable(mesh,trim,ground,mats,tube):
    ashlar,plaster,sill,metal,glass=mats
    # The right-hand vertical return and a second column are visible at all three lower street eyes.
    corner=np.array([-59.22,134.92]);u=np.array([.949,-.316]);u/=np.linalg.norm(u);rear=np.array([u[1],-u[0]])
    length=9.45
    def en(s,t):return corner+u*s+rear*t
    def p(s,t,z):return (*en(s,t),z)
    floor=min(ground.h(*en(s,0)) for s in np.linspace(0,length,16))+.01
    def block(part,l,r,near,far,low,high,mat):
        ring=[(l,near),(l,far),(r,far),(r,near)]
        part.solid([p(s,t,low) for s,t in ring],[p(s,t,high) for s,t in ring],mat)
    for s,t in zip(np.linspace(0,length,15)[:-1],np.linspace(0,length,15)[1:]):
        h=min(ground.h(*en(i,k)) for i in (s,t) for k in (0,.42))
        block(mesh,s,t,0,.45,min(h-.32,floor-.32),floor+.59,ashlar)
    for story in range(5):
        bottom=floor+story*2.69
        top=bottom+2.69
        for bay in range(3):
            a=bay*length/3;b=(bay+1)*length/3;left,right=a+.58,b-.72
            low,high=bottom+.75,top-.42
            block(mesh,a,left,0,.43,bottom,top,plaster);block(mesh,right,b,0,.43,bottom,top,plaster)
            block(mesh,left,right,0,.43,bottom,low,plaster);block(mesh,left,right,0,.43,high,top,plaster)
            block(trim,left,right,.21,.29,low,high,glass)
            for s in [left+.028,.5*(left+right),right-.028]:block(trim,s-.018,s+.018,.15,.21,low,high,metal)
            block(trim,left,right,.14,.22,high-.35,high-.313,metal)
            block(trim,left-.06,right+.06,-.105,.2,low-.076,low,sill)
            if bay==0 and story==2:
                block(trim,left+.15,left+.88,-.35,.02,low-.48,low-.052,sill)
                for j in range(6):block(trim,left+.23,left+.78,-.356,-.35,low-.41+j*.049,low-.39+j*.049,metal)
        block(trim,0,length,-.07,.14,top-.09,top-.025,sill)
    for l,r in [(0,.22),(length-.22,length)]:block(mesh,l,r,0,1.1,floor-.36,floor+5*2.69,ashlar)
    block(mesh,-.04,length+.04,-.09,1.2,floor+5*2.69,floor+5*2.69+.14,sill)
    for s in [.24,length-.25]:
        tube(trim,p(s,-.11,ground.h(*en(s,0))-.09),p(s,-.11,floor+5*2.69-.12),.043,metal)
