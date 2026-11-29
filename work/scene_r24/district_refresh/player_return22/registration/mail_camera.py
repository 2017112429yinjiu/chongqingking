"""Eight projected corners of the first- and fourth-column mailbox frames."""
from pathlib import Path
import json
from fit_camera import solve
controls=[]
pixels=[]
for x,h,px,py in [(-54.92,1.405,470,282),(-54.92,.83,469,410),(-53.705,1.405,733,277),(-53.705,.83,722,395),
                  (-54.62,1.405,538,280),(-54.62,.83,534,406),(-54.315,1.405,605,279),(-54.315,.83,599,403)]:
    controls.append([x,-18.66,16.44+h]);pixels.append([px,py])
v=solve('12-mailboxes',controls,pixels,[-55.15,-20.4,18.1,.24,-.06])
Path(__file__).with_name('mail-12.json').write_text(json.dumps({'samples':{},'views':[v]},indent=2)+'\n')
print(v['eye_enu'],v['residual_per_control_px'])
