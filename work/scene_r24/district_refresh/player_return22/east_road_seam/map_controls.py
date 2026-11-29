"""Register the original OSM centre lines and fixed Windows camera in the game's EN frame."""
import hashlib
import json
from pathlib import Path
import sys
from xml.etree import ElementTree as ET

from shapely.geometry import LineString, box

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / "work/scene_r24/street_blocks"))
from source_ground import registration

def controls():
    source = ROOT / "work/assets_incoming/r24_stall/osm_east.osm"
    osm = ET.parse(source).getroot()
    local, _ = registration()
    nodes = {n.get("id"): [float(n.get("lon")), float(n.get("lat"))] for n in osm.findall("node")}
    wanted = {"1189963552", "1189963547", "49182416", "830761786", "59146775", "176968735", "176034697"}
    ways = {}
    for way in osm.findall("way"):
        wid = way.get("id")
        if wid not in wanted:
            continue
        refs = [n.get("ref") for n in way.findall("nd")]
        points = local([nodes[n] for n in refs])
        line = LineString(points)
        inside = line.intersection(box(-250, -250, 250, 250))
        ways[wid] = {"node_ids": refs, "points_en": points, "within_district": list(inside.coords),
                     "tags": {tag.get("k"): tag.get("v") for tag in way.findall("tag")}}
    shared = "700867959"
    assert {key for key, val in ways.items() if shared in val["node_ids"]} == {"1189963552", "1189963547", "49182416"}
    poses = HERE.parent / "evidence/grid-return/windows-e9738a78/all-50-poses.json"
    camera = next(v for v in json.loads(poses.read_bytes())["views"] if v["id"] == "09b")
    return {"source": source.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
            "attribution": "© OpenStreetMap contributors, ODbL 1.0", "project_control_way":734116601,
            "junction":{"node":shared,"lon_lat":nodes[shared],"en":local([nodes[shared]])[0]},
            "ways":ways, "camera":camera, "windows_sections_n":[-85.349,-51.786,-91.127]}

if __name__ == "__main__":
    (HERE / "map.json").write_text(json.dumps(controls(),ensure_ascii=False,indent=1)+"\n")
