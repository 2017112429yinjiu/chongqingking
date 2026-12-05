"""Audit exported solid boxes at every permitted slot and both allowed yaws."""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

GAME = Path(__file__).resolve().parents[1] / "game"


def bounds(center, size):
    return tuple(round(p+s*k*.5, 5) for k in (-1,1) for p,s in zip(center,size))


def overlaps(a,b):
    return all(min(a[i+3],b[i+3])-max(a[i],b[i]) > .004 for i in range(3))


def audit():
    pools=json.loads((GAME/"layout_slots.json").read_text(encoding="utf-8"))
    solids=json.loads((GAME/"collision.json").read_text(encoding="utf-8"))
    movable={m["name"] for pool in pools.values() for m in pool["members"]}
    fixed=[]
    shapes=defaultdict(list)
    for name,x,y,z,w,h,d,angle in solids:
        if name in movable:
            assert angle==0
            shapes[name].append(((x,y,z),(w,h,d)))
        else:
            cs,sn=abs(math.cos(angle)),abs(math.sin(angle))
            fixed.append((name,bounds((x,y,z),(w,h*cs+d*sn,h*sn+d*cs))))
    # Swept player envelopes along the cabinet aisle, central passages, tea
    # aisle, and receiving access. End caps are conservative square bounds.
    lanes=[(-21.85,6.55,25.3,6.55,0),(-11.5,2.9,-11.5,10.1,0),
           (-4.5,2.9,-4.5,6.55,0),(2.5,2.9,2.5,6.55,0),
           (17.2,-1.5,17.2,6.0,0),(-15,-6.65,8.9,-6.65,4.2),
           (-18,.7,10,.7,4.2),(-4,-1.3,25.125,-1.3,4.2),(21.04,-1.56,21.04,-7.13,0)]
    reserved=[(f"aisle {i}",bounds(((a+c)/2,f+.86,(b+d)/2),
               (abs(c-a)+.64,1.72,abs(d-b)+.64))) for i,(a,b,c,d,f) in enumerate(lanes)]
    failures=[]
    fittings={name for name,_,_,_,_,_,_,_ in solids if name.startswith("Store fitting - ")}
    for name,shape in fixed:
        if name in fittings:
            for other,volume in fixed+reserved:
                if name!=other and overlaps(shape,volume):
                    failures.append([name,other])
    candidates=defaultdict(set)
    poses=0
    for key,pool in pools.items():
        for member in pool["members"]:
            name=member["name"]
            hx,hy,hz=member["home"]
            for slot,(sx,sy,sz) in enumerate(pool["slots"]):
                for sign in ((1,-1) if pool["half_turn"] else (1,)):
                    poses+=1
                    for (x,y,z),size in shapes[name]:
                        box=bounds((sx+sign*(x-hx),sy+y-hy,sz+sign*(z-hz)),size)
                        candidates[(key,slot,box)].add(name)
    entries=sorted(candidates,key=lambda k:k[2][0])
    for i,(pool,slot,box) in enumerate(entries):
        for label,other in fixed+reserved:
            if overlaps(box,other):
                failures.append([pool,slot,label])
        for pool2,slot2,box2 in entries[i+1:]:
            if box2[0]>=box[3]:
                break
            if pool==pool2 and slot==slot2:
                continue
            if overlaps(box,box2) and len(candidates[pool,slot,box] | candidates[pool2,slot2,box2])>1:
                failures.append([pool,slot,pool2,slot2])
    return {"members":len(movable),"large_fittings":len(fittings),"candidate_poses":poses,"unique_solid_boxes":len(entries),
            "protected_aisles":len(lanes),"positive_overlap_tolerance_m":.004,"conflicts":failures}


if __name__=="__main__":
    report=audit()
    text=json.dumps(report,ensure_ascii=False,indent=2)
    Path(sys.argv[1]).write_text(text+"\n",encoding="utf-8")
    print(text)
    sys.exit(bool(report["conflicts"]))
