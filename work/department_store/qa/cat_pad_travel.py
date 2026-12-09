"""Measure travel of the skinned load-bearing pads during the planted phase."""
import bpy, numpy as np, json, sys
from pathlib import Path
args=sys.argv[sys.argv.index("--")+1:]
out=Path(args[0])
previous="--v23" in args
arm=bpy.data.objects["ShopCatRig"]
coat=bpy.data.objects["Coat"]
modes = [
    ("Walk",1.15,.5 if previous else .58,.666 if previous else .263/(.58*52/60),[.23,.73,0,.5]),
    ("Trot",4.615,.22 if previous else .20,2.6 if previous else .36/(.20*34/60),[0,.5,.52,.02]),
    ("Run",6.92,.19 if previous else .18,4.2 if previous else .401/(.18*28/60),[.39,.51,.88,0] if previous else [.36,.51,.86,.99])]
result={}
for clip,speed,plant,reference,offsets in modes:
    action=bpy.data.actions[clip]
    arm.animation_data.action=action
    n=int(action.frame_range[1])
    rate=speed/reference if previous else speed/(reference*.7)
    residual=[]
    heights=[]
    for bone,offset in zip(["paw3_L","paw3_R","feet_L","feet_R"],offsets):
        group=coat.vertex_groups[bone].index
        foot=[v for v in coat.data.vertices if any(g.group==group and g.weight>.5 for g in v.groups)]
        sole=min(v.co.z for v in foot)
        indices=[v.index for v in foot if v.co.z<sole+.0035]
        samples=[]
        for u in np.linspace(.16,.84,9):
            frame=((plant*u-offset)%1)*n
            bpy.context.scene.frame_set(int(frame),subframe=frame%1)
            deformed=coat.evaluated_get(bpy.context.evaluated_depsgraph_get())
            points=np.array([deformed.data.vertices[i].co[:] for i in indices])*.7
            samples.append(points.mean(0))
            heights.append(points[:,2].min())
        # Y is positive towards the tail. World locomotion is forward (-Y).
        delta=np.diff(np.array(samples)[:,1])
        expected=speed*plant*(.84-.16)/8*n/60/rate
        residual.extend(np.abs(delta-expected)/expected)
    result[clip]={"median_slip_fraction":float(np.median(residual)),"p90_slip_fraction":float(np.percentile(residual,90)),
                  "pad_height_range_m":[float(min(heights)),float(max(heights))]}
out.write_text(json.dumps(result,indent=2))
