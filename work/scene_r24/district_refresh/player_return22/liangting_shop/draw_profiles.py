"""Draw measured source intersections; each line comes from a triangle at the same station."""
import json,sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D
COLORS={'retained building':'#707d88','public ground':'#454145','public facade':'#846646',
        'game stair and bearings':'#c64329','threshold and treads':'#7153a0','gallery slab':'#11718d',
        'balcony and parapet':'#469695','sign':'#137235','street tree wood':'#485d29'}

def draw(parent,candidate,output):
    fig,axes=plt.subplots(2,4,figsize=(15.5,7),constrained_layout=True,sharex=True,sharey=True)
    for i,path in enumerate((parent,candidate)):
        data=json.loads(path.read_bytes())
        for ax,(u,lines) in zip(axes[i],data['profiles_at_along_m'].items()):
            for role,color in COLORS.items():
                segments=[r['vh'] for r in lines if r['role']==role]
                ax.add_collection(LineCollection(segments,colors=color,linewidths=1.45 if role in ('game stair and bearings','sign') else .85))
            ax.axvline(0,linestyle=':',color='#78908b',linewidth=.7)
            ax.set_title(('Parent' if i==0 else 'Revised')+'  /  u = '+u+' m',fontsize=11)
            ax.grid(alpha=.14);ax.set_aspect('equal');ax.set_xlim(-5.80,3.70);ax.set_ylim(-.70,8.1)
            ax.set_xlabel('Depth from sign (m)')
        axes[i,0].set_ylabel('Height above shop datum (m)')
    fig.suptitle('Liangtingzi 43  |  street to courtyard cross-sections',fontsize=15)
    keys=list(COLORS.keys())
    fig.legend([Line2D([0,1],[0,0],color=COLORS[k],lw=2) for k in keys],keys,
               loc='outside lower center',ncol=4,frameon=False,fontsize=9)
    fig.savefig(output,dpi=140);plt.close(fig)
if __name__=='__main__':
    draw(*(Path(v) for v in sys.argv[1:]))
