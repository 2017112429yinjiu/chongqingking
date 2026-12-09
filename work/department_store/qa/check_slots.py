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
           (-18,.7,10,.7,4.2),(-4,-1.3,25.125,-1.3,4.2),(21.04,-1.56,21.04,-7.13,0),
           (-26.90,8.30,-31.12,8.30,4.2),(-25.05,4.08,-31.8,4.08,4.2),
           (-24.64,2.16,-24.64,1.03,4.2),(16,-10.94,16,-6.60,4.2),(12,-2.12,19.99,-2.12,4.2),
           (-18.72,2.80,9.62,2.80,0),(-18.72,-1.50,9.62,-1.50,0),
           (-10.9,2.80,-10.9,6.55,0),(2.55,2.80,2.55,6.55,0),
           (14.20,-1.50,28.0,-1.50,0),(22.875,-1.50,22.875,-2.97,0),
           (26.72,-1.50,26.72,-4.45,0),
           (-20.8,-7.25,10.3,-7.25,8.4),(10.3,-7.25,10.3,4.25,8.4),
           (-20.8,4.25,20.3,4.25,8.4),(-20.8,9.45,20.3,9.45,8.4),
           (-26.125,-1.6,25.125,-1.6,8.4)]
    reserved=[(f"aisle {i}",bounds(((a+c)/2,f+.86,(b+d)/2),
               (abs(c-a)+.64,1.72,abs(d-b)+.64))) for i,(a,b,c,d,f) in enumerate(lanes)]
    failures=[]
    fittings={name for name,_,_,_,_,_,_,_ in solids
              if name.startswith(("Store fitting - ","Market - ","Shop goods - "))}
    for name,shape in fixed:
        if name in fittings:
            for other,volume in fixed+reserved:
                if name!=other and overlaps(shape,volume):
                    failures.append([name,other])
    candidates=defaultdict(set)
    plans=defaultdict(set)
    poses=0
    for key,pool in pools.items():
        variants=pool.get("arrangements")
        if variants:
            assert len(variants)==2
            for layout in variants:
                assert len(layout)==len(pool["members"])==len({slot for slot,yaw in layout})
        for index,member in enumerate(pool["members"]):
            name=member["name"]
            hx,hy,hz=member["home"]
            options=([(layout[index][0],layout[index][1],{number}) for number,layout in enumerate(variants)]
                     if variants else [(slot,yaw,{0,1}) for slot in range(len(pool["slots"]))
                                      for yaw in ((0,180) if pool["half_turn"] else (0,))])
            for slot,yaw,valid_plans in options:
                assert yaw in (0,90,180,270)
                sx,sy,sz=pool["slots"][slot]
                c,s=round(math.cos(math.radians(yaw))),round(math.sin(math.radians(yaw)))
                poses+=1
                for (x,y,z),(w,h,d) in shapes[name]:
                    box=bounds((sx+c*(x-hx)+s*(z-hz),sy+y-hy,sz-s*(x-hx)+c*(z-hz)),
                               (w if c else d,h,d if c else w))
                    candidates[key,slot,box].add(name)
                    plans[key,slot,box].update(valid_plans)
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
            if plans[pool,slot,box].isdisjoint(plans[pool2,slot2,box2]):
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
