"""Compare matched Godot walking traces and registered floor samples."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

def read(path):
    return json.loads(path.read_bytes())


def cadence(folder):
    trial=read(folder/"walk_frames.json")
    samples=np.array(trial["rows_ms_metres_gpu_ms"])
    dt,travel,gpu=samples.T
    assert len(dt)>=100 and trial["unchanged_layout"] and np.sum(travel)>3.5
    return {"frames":len(dt),"physics_hz":trial["physics_hz"],"resolution":trial["resolution"],
            "unchanged_layout":trial["unchanged_layout"],"stationary_frames":int((np.abs(travel)<.0001).sum()),
            "travel_m":round(float(travel.sum()),3),"step_cm_p95":round(np.percentile(travel*100,95),2),
            "interval_ms_p50_p95":np.round(np.percentile(dt,[50,95]),2).tolist(),
            "gpu_ms_p50_p95":np.round(np.percentile(gpu,[50,95]),2).tolist()}


def surfaces(folder):
    # Every column is a fixed point in world space across 25 views.
    levels=np.array(read(folder/"floor_motion.json")).reshape(25,48,4)
    spans=np.ptp(levels,axis=0)
    return {kind:{"points":48,"swing_p50_p95":np.percentile(spans[:,i],[50,95]).round(1).tolist(),
                  "swing_over_20":int((spans[:,i]>20).sum())}
            for i,kind in enumerate(["beam","partition","beam_control","partition_control"])}


def sheet(old,new,out):
    columns=[(old,"试玩 11"),(new,"试玩 12")]
    subjects=[("bench","等候长椅与折报"),("lockers","寄存处"),("cakes","茶点柜"),("notice","阅报栏"),
              ("ledger","收货台的点件簿"),("parts","修配取件柜"),("travel","三楼箱包区与地面")]
    font=Path(__file__).resolve().parents[2]/"assets_incoming/r20_noto/NotoSansCJKsc-Bold.otf"
    for page,rows in enumerate((subjects[:4],subjects[4:])):
        canvas=Image.new("RGB",(1060,50+323*len(rows)),(28,32,31))
        d=ImageDraw.Draw(canvas)
        for col,(folder,heading) in enumerate(columns):
            d.text((12+524*col,6),heading,font=ImageFont.truetype(str(font),23),fill="#eadfc7")
            for i,(name,label) in enumerate(rows):
                y=48+323*i
                img=Image.open(folder/(name+".jpg")).resize((512,288),Image.Resampling.LANCZOS)
                canvas.paste(img,(12+524*col,y))
                if col==0: d.text((12,y+289),label,font=ImageFont.truetype(str(font),17),fill="#e7e8df")
        canvas.save(out/("counters.jpg" if page==0 else "service.jpg"),quality=91)


if __name__=="__main__":
    old,old720,new,new720,out=map(Path,sys.argv[1:6])
    out.mkdir(parents=True,exist_ok=True)
    report={}
    for name,large,small in [("before",old,old720),("after",new,new720)]:
        report[name]={"large":cadence(large),"720p":cadence(small),"floor":surfaces(small)}
    (out/"review.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    sheet(old720,new720,out)
    if len(sys.argv)>6:
        frames=[]
        font_path=Path(__file__).resolve().parents[2]/"assets_incoming/r20_noto/NotoSansCJKsc-Bold.otf"
        font=ImageFont.truetype(str(font_path),18)
        for i in range(25):
            frame=Image.new("RGB",(1040,320),(28,32,31))
            for col,(folder,title) in enumerate([(Path(sys.argv[6]),"试玩 11"),(new720,"试玩 12")]):
                name=f"floor_{i:02}.jpg"
                with Image.open(folder/name) as scene:
                    frame.paste(scene.resize((512,288),Image.Resampling.LANCZOS),(4+520*col,30))
                ImageDraw.Draw(frame).text((8+520*col,0),title,font=font,fill="#e8e2cd")
            frames.append(frame)
        frames[0].save(out/"floor_walk.webp",save_all=True,append_images=frames[1:],
                       duration=65,loop=0,quality=85,method=4)
