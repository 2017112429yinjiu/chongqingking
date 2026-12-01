"""Register the dated R061 survey with the project's OSM 734116601 control."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
import numpy as np

HERE = Path(__file__).resolve().parent
SCENE = HERE.parents[2]
sys.path.insert(0,str(SCENE / "street_blocks"))
sys.path.insert(0,str(HERE.parents[1]/"street_groups/north_edges"))
from register_panoramas import bd_mercator, bd_to_gcj, to_wgs84
from source_ground import registration

WAYS = ("59146737", "1256859184", "1324001436", "1324001437", "1375242613", "1256840003", "704006726", "704006725")
def distance(point, line):
    a=np.asarray(line[:-1]); axis=np.asarray(line[1:])-a
    t=np.clip(((point-a)*axis).sum(axis=1)/np.maximum((axis*axis).sum(axis=1),1.e-10),0,1)
    feet=a+t[:,None]*axis
    lengths=np.linalg.norm(point-feet,axis=1)
    k=int(lengths.argmin())
    return {"gap_m":round(float(lengths[k]),3),"closest_en":feet[k].round(4).tolist()}

def main(folder, target):
    guides=json.loads((HERE/"stations.json").read_bytes())["views"]
    local,_=registration()
    def position(record):
        latlon,_=to_wgs84(*bd_to_gcj(*bd_mercator(record["X"]/100.,record["Y"]/100.)))
        return local([latlon])[0]
    osm=(folder/"current-frame.osm").read_bytes()
    doc=ET.fromstring(osm)
    coords={n.get("id"):[float(n.get("lon")),float(n.get("lat"))] for n in doc.findall("node")}
    ways={}
    for wid in WAYS:
        line=doc.find(f"way[@id='{wid}']")
        ns=[n.get("ref") for n in line.findall("nd")]
        ways[wid]={"tags":{t.get("k"):t.get("v") for t in line.findall("tag")},"nodes":ns,"en":local([coords[k] for k in ns])}
    points=[]
    for view in guides:
        m=json.loads((folder/(view["id"]+"-metadata.json")).read_bytes())["content"][0]
        assert m["ID"]==view["panorama"] and m["Date"]=="20200427"
        en=position(m)
        points.append({"id":view["id"],"provider_enu_horizontal":en,"given_foot":view["foot_enu"],
            "horizontal_residual_m":round(float(np.linalg.norm(np.asarray(en)-view["foot_enu"][:2])),4),
            "provider_road":m["Rname"],"provider_z":m["Z"],"provider_device_height":m["DeviceHeight"],"capture_heading":m["Heading"],
            "road_distances":{k:distance(np.asarray(view["foot_enu"][:2]),v["en"]) for k,v in ways.items() if "highway" in v["tags"]}})
    road=next(road for road in m["Roads"] if road["IsCurrent"]==1)
    track=[{"provider_id":q["PID"],"en":position(q)} for q in road["Panos"]]
    data={"registration_osm":734116601,"osm_sha256":sha256(osm).hexdigest(),"osm_bytes":len(osm),
        "osm_url":"https://api.openstreetmap.org/api/0.6/map?bbox=106.56130,29.55067,106.56756,29.55576",
        "attribution":"© OpenStreetMap contributors, ODbL 1.0", "ways":ways,"stations":points,"historical_track":track,
        "height_note":"The three provider Z values are the same 1.8. They establish no surveyed absolute height. The supplied game eyes use 1.65 m; the source camera reports 2.32 m."}
    target.write_text(json.dumps(data,ensure_ascii=False,indent=1)+"\n")
if __name__=="__main__":
    a=argparse.ArgumentParser()
    a.add_argument("private_observations",type=Path)
    a.add_argument("output",type=Path)
    args=a.parse_args(); main(args.private_observations,args.output)
