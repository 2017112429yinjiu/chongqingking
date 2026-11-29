"""Compare the registered native frames at the exact camera and at the five reported pixels."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

CAMERA_FIELDS = ("eye_enu","target_enu","fov_deg","view_columns","projection_columns","pixels","camera_near_far","cull_mask")
LIGHT_FIELDS = ("renderer","device","sun_shadows","sun_rotation_rad","sun_energy","root_3d_scale","normal_paging")
CAMERA_CROP = (202, 379, 381, 501)


def read(folder, name):
    return json.loads((folder/name).read_bytes())


def run(before, after):
    source, candidate = read(before,"matrices.json"),read(after,"matrices.json")
    old_lights,new_lights = read(before,"native-settings.json"),read(after,"native-settings.json")
    guide=read(Path(__file__).parent,"eyes.json")
    obs = {"same_device_light_and_paging":all(old_lights[k]==new_lights[k] for k in LIGHT_FIELDS),"eyes":[]}
    pairs = Image.new("RGB",(800,246*len(source)),(32,34,34))
    pencil = ImageDraw.Draw(pairs)
    for i,(a,b,plan) in enumerate(zip(source,candidate,guide["views"])):
        name=a["id"]
        assert name==b["id"]==plan["id"]
        images=[Image.open(d/(name+".png")).convert("RGB") for d in (before,after)]
        ar,br=map(np.asarray,images)
        delta=np.abs(ar.astype(np.int16)-br.astype(np.int16)).max(axis=2)
        changed = delta > 12
        item={"id":name,"same_matrix_and_fov":all(a[k]==b[k] for k in CAMERA_FIELDS),
              "pixels":a["pixels"],"changed_over_12":int(changed.sum()),
              "changed_bounds_xyxy_exclusive":Image.fromarray(changed).getbbox(),"read_pixels":[]}
        for px,py in plan["pixels"]:
            x,y=int(px*1280),int(py*720)
            item["read_pixels"].append({"centre":[x+.5,y+.5],"before_rgb":ar[y,x].tolist(),"after_rgb":br[y,x].tolist()})
        for col,image in enumerate(images):
            pairs.paste(image.resize((400,225),Image.Resampling.LANCZOS),(400*col,246*i))
            pencil.text((4+400*col,226+246*i),("parent  " if col==0 else "candidate  ")+name,fill="white")
        if i==0:
            x,y,x2,y2=CAMERA_CROP
            w,h=x2-x,y2-y
            crops=Image.new("RGB",(2*w,h+17),(32,34,34))
            pen=ImageDraw.Draw(crops)
            for col,image in enumerate(images):
                crops.paste(image.crop(CAMERA_CROP),(col*w,0))
                pen.text((col*w+3,h+2),("parent 1:1","candidate 1:1")[col],fill="white")
            crops.save(after/"reported-pixels-1to1.png")
            region=delta[y:y2,x:x2]
            item["registered_region_px"]=CAMERA_CROP
            item["region_over_12"]=int((region>12).sum())
            item["outside_region_over_12"]=item["changed_over_12"]-item["region_over_12"]
        obs["eyes"].append(item)
    assert len(obs["eyes"])==3 and obs["same_device_light_and_paging"] and all(v["same_matrix_and_fov"] for v in obs["eyes"])
    pairs.save(after/"native-pairs.jpg",quality=91)
    (after/"frame-comparison.json").write_text(json.dumps(obs,indent=1)+"\n")
    print([(v["id"],v["changed_over_12"]) for v in obs["eyes"]])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before",type=Path)
    parser.add_argument("after",type=Path)
    args=parser.parse_args()
    run(args.before,args.after)
