"""Measure the exact Blender triangles at both loading-street joins, in project ENU."""
from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ground import ParentGround, surface_tree, ASSETS
from alignment import en

def main(output):
    parent=ParentGround()
    finished=surface_tree(ASSETS/'acceptance-r061.glb',('COL_R061_LoadingStreet',))
    samples=[]
    for start, stop in ((49.0,79.0),(198.0,222.0)):
        for i in range(round((stop-start)*10)+1):
            e=start+i*.1
            for t in (-4.8,-3.0,-1.45,-.8,-.15,.65,2.75):
                _,n=en(e,t)
                soil,bank,ramp=parent.section(e,n)
                deck=parent.height(finished,e,n)
                samples.append({'e':round(e,2),'n':round(n,5),'offset':t,'terrain':round(soil,5),
                                'visual_bank':round(bank,5),'old_road':round(ramp,5),'loading':round(deck,5)})
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps({'unit':'metres ENU; -50 denotes no intersection','samples':samples},separators=(',',':'))+'\n')
    for pt in samples:
        if pt['offset']==-.8 and pt['e'] in [52,55,57,57.9,58,58.1,58.4,58.8,59.2,60,62,65,68,72,76,199,208,212,213.9,214,214.1,215,219]:
            print('JOIN',pt)
if __name__=='__main__':
    main(Path(sys.argv[sys.argv.index('--')+1]))
