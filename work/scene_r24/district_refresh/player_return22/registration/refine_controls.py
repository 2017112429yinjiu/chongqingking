"""Repeat the fixed-FOV six- or five-parameter camera fit from archived 3D/raster correspondences."""
from pathlib import Path
import sys,json,math
import numpy as np
from fit_camera import solve
def recover(path):
    current=json.loads(Path(path).read_text())['views'][0]
    points=current['correspondences']
    eye=np.array(current['eye_enu']);d=np.array(current['target_enu'])-eye;d/=np.linalg.norm(d)
    initial=[*eye,math.atan2(d[0],d[1]),math.asin(d[2])]
    result=solve(current['id'],[q['world_enu'] for q in points],[q['player_px'] for q in points],initial)
    print(current['id'],len(points),'measured eye ENU',result['eye_enu'],'median residual px',float(np.median(result['residual_per_control_px'])))
if __name__=='__main__':
    for filename in sys.argv[1:]:recover(filename)
