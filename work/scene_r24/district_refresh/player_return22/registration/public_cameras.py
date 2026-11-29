"""Fit the game viewport using the authored sign planes and the lowest balcony."""
from pathlib import Path
from math import cos,sin,radians,tan
import json,sys
import numpy as np
from scipy.optimize import least_squares
here=Path(__file__).resolve().parent
plates=json.loads(Path(sys.argv[1]).read_bytes())
from fit_camera import solve
views=[solve('02-school-approach',plates['North review xinglin-school']+plates['North review xinglin-placard'],
             [[312,242],[437,240],[437,202],[312,197],[447,248],[467,246],[467,155],[446,151]],
             [91.1,183.7,43.9,-.75,0.])]
# The sign at plot 43 is partly behind the old stair. Cross-check the balcony corner and the solid jamb.
a=np.array([105.56,164.43]);ex=np.array([3.29,1.62]);ex=ex/np.linalg.norm(ex);ey=np.array([-ex[1],ex[0]])
floor=36.3554
def at(u,v,h):return [*(a+u*ex+v*ey),floor+h]
views.append(solve('22-south-shop',[
 at(0,-.022,2.064),at(0,-.022,2.444),at(3.667,-.022,2.064),at(3.667,-.022,2.444),
 at(-2.21,-.56,3.37),at(.43,-.56,3.37),at(3.19,-.81,3.37),at(-2.21,-.56,5.83),at(.43,-.56,5.83)],
 [[408,348],[408,329],[468,354],[468,338],[349,275],[439,291],[485,303],[357,179],[440,211]],
 [103.,160.4,37.9,.52,.18]))
(here/'public-02-22.json').write_text(json.dumps({'samples':{},'views':views},indent=2)+'\n')
for v in views:print(v['id'],v['eye_enu'],v['residual_per_control_px'])
