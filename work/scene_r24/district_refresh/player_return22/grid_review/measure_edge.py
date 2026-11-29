"""Measure the southern pavement and gravel edge on the unchanged original core."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "acceptance/south"))
from check_repair_bay import Export


def edge_north(east):
    north = np.full_like(east, -95.)
    corners = (-96., -92., -85., -77., -68., -62.)
    for low, high in zip(corners, corners[1:]):
        t = np.clip((east-low)/(high-low),0.,1.)
        north -= t*t*(3.-2.*t)
    return north


def measure(path):
    glb = Export(path)
    step = .025
    east = np.arange(-100.+step/2, -62., step)
    north = np.arange(-100.+step/2, -94.9, step)
    ground = np.zeros((north.size,east.size),dtype=np.uint8)
    surfaces = {}
    for label,value,repeat in (("pavement",1,3.2),("gravel_ground",2,1.8)):
        name = "COL_Terrain_200m_" + label
        assert not {"translation","rotation","scale","matrix"}.intersection(glb.nodes[name])
        max_error, triangle_count = 0., 0
        for surface in glb.primitives(name):
            if not glb.material(surface).startswith("CQ03_PBR"):
                continue
            positions = glb.accessor(surface["attributes"]["POSITION"])[:,[0,2]].astype(float)*[1.,-1.]
            uvs = glb.accessor(surface["attributes"]["TEXCOORD_0"])
            triangles = glb.accessor(surface["indices"]).reshape(-1,3)
            tv = positions[triangles]
            overlap = ((tv[:,:,0].min(1)<east[-1]) & (tv[:,:,0].max(1)>east[0]) &
                       (tv[:,:,1].min(1)<north[-1]) & (tv[:,:,1].max(1)>north[0]))
            for indices in triangles[overlap]:
                v = positions[indices]
                expected = v/repeat*[1.,-1.]+[0.,1.]
                max_error = max(max_error,float(np.max(np.abs(uvs[indices]-expected))))
                triangle_count += 1
                lo,hi = v.min(0),v.max(0)
                ix = slice(*np.searchsorted(east,[lo[0],hi[0]]))
                iy = slice(*np.searchsorted(north,[lo[1],hi[1]]))
                x,y = np.meshgrid(east[ix],north[iy])
                sides = [(x-a[0])*(b[1]-a[1])-(y-a[1])*(b[0]-a[0]) for a,b in zip(v,np.roll(v,-1,axis=0))]
                inside = (np.max(sides,axis=0)<1e-8) | (np.min(sides,axis=0)>-1e-8)
                # Shared triangle edges are sampled once; use gravel to break ties.
                patch = ground[iy,ix]
                patch[inside] = np.maximum(patch[inside],value)
        assert triangle_count and max_error < .000005, (name,max_error)
        surfaces[name] = {"triangles":triangle_count,"uv_residual":max_error,
                          "metres_per_uv_repeat":repeat,"geometry":glb.geometry(name)}
    assert ground.min()>0
    edge = edge_north(east)
    covered = (ground==1) & (north[:,None]<edge)
    outside = (ground==2) & (north[:,None]>edge+.036)
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream,"sha256").hexdigest()
    return {"core_district_glb_sha256":digest,"raster_step_m":step,"samples":int(ground.size),
            "east_interval_m":[-100,-62],"north_interval_m":[-100,-94.9],"feather_m":.035,
            "changed_paved_area_m2":float(covered.sum()*step**2),
            "max_changed_cross_section_width_m":float(covered.sum(0).max()*step),
            "existing_gravel_beyond_feather_m2":float(outside.sum()*step**2),"surfaces":surfaces}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("district_glb",type=Path)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    report = measure(args.district_glb)
    args.output.write_text(json.dumps(report,indent=2)+"\n")
    print({k:v for k,v in report.items() if k!="surfaces"})
