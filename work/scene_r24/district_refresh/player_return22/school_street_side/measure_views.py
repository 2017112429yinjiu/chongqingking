"""Count only pixels that actually rendered through the rest of the normal scene."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

KINDS = {1: "field", 2: "paint", 4: "basket", 3: "wing", 6: "windows", 5: "arcade"}


def largest_component(mask):
    """8-connected area from intersecting horizontal pixel runs."""
    previous = []
    parent = []
    weights = []

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for row in mask:
        ends = np.flatnonzero(np.diff(np.r_[False,row,False])).reshape(-1,2)
        current = []
        for x0, x1 in ends:
            near = {root(i) for a,b,i in previous if a <= x1 and b >= x0}
            if near:
                i = near.pop()
                for other in near:
                    parent[other] = i
                    weights[i] += weights[other]
                weights[i] += int(x1-x0)
            else:
                i = len(parent)
                parent.append(i)
                weights.append(int(x1-x0))
            current.append((x0,x1,i))
        previous = current
    return max((count for i,count in enumerate(weights) if parent[i] == i), default=0)


def stats(mask):
    y,x = np.nonzero(mask)
    return {"pixels": int(len(x)), "fraction": float(len(x)/mask.size),
            "largest_component": largest_component(mask),
            "bounds_xyxy": [int(x.min()),int(y.min()),int(x.max()),int(y.max())] if len(x) else None}


def measure(folder):
    report=json.loads((folder/"views.json").read_bytes())
    output={}
    for st in report["stations"]:
        name=st["id"]
        def colors(tail):
            return np.array(Image.open(folder/(name+tail+".png")).convert("RGB"), dtype=np.int16)
        off,on=colors("-ids-off"),colors("-ids-on")
        delta=on-off
        strong=delta.max(axis=2)
        bit=(delta>=np.maximum(48, strong[:,:,None]*.60))
        code=bit[:,:,0].astype(np.uint8)+2*bit[:,:,1]+4*bit[:,:,2]
        label={kind:stats(code==label_id) for label_id,kind in KINDS.items()}
        sport=stats(np.isin(code,[1,2]))
        building=stats(np.isin(code,[3,5,6]))
        checks={"continuous_playing_surface": sport["largest_component"]>=3500 and label["field"]["pixels"]>=6000,
                "visible_lines_and_basket":label["paint"]["pixels"]>=120 and label["basket"]["pixels"]>=100,
                "massed_teaching_building":building["largest_component"]>=4000 and building["pixels"]>=8000,
                "glazing_and_gallery":label["windows"]["pixels"]>=450 and label["arcade"]["pixels"]>=70}
        output[name]={"materials":label,"court_with_lines":sport,"teaching_wing":building,"checks":checks}
    return {"engine":report["engine"],"renderer":report["renderer"],"device":report["device"],
            "resolution":[800,500],"method":"Difference between two depth-tested draws; labels and signs excluded.",
            "stations":output,"readable":all(all(s["checks"].values()) for s in output.values())}


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("folder",type=Path)
    parser.add_argument("--expect-readable",action="store_true")
    args=parser.parse_args()
    data=measure(args.folder)
    (args.folder/"visible-areas.json").write_text(json.dumps(data,indent=2)+"\n")
    for name,v in data["stations"].items():
        print(name,v["court_with_lines"]["pixels"],v["teaching_wing"]["pixels"],v["checks"])
    if args.expect_readable and not data["readable"]:
        raise SystemExit(2)
