"""Continue the two different concrete nosings from the measured bevelled end stones."""
import numpy as np
import json
from pathlib import Path
from formation import smooth

KERB = 'COL_Residential734_Kerb'

def terminal_profiles(core, centre, left):
    _,verts,_,_=next(core.surfaces('COL_Road_734116595_0_curb_concrete'))
    forward=np.array([left[1],-left[0]])
    rel=verts[:,:2]-centre[:2]
    # The visible block is bevelled over its final 27 mm. Gauge the full-width top
    # before this bevel and underlap it; its cropped end vertices sit below the tyre collision plane.
    end=verts[(rel@forward<-.023)&(rel@forward>-.031)]
    across=(end[:,:2]-centre[:2])@left
    measures=json.loads(Path(__file__).with_name('kerb-controls.json').read_bytes())
    result={}
    for side in (-1,1):
        stations=across*side
        span=stations[stations>2.0]
        distances=np.array([span.min(),span.max()])
        assert .165 < distances[1]-distances[0] < .19
        tracks=[t for t in measures['tracks'] if t['side']==side]
        offsets=[];levels=[]
        for row in tracks:
            back,front=row['original_upper_support']
            m=(front[1]-back[1])/(front[0]-back[0])
            levels.append(front[1]-m*front[0]-centre[2])
            offsets.append(abs(row['lateral_m']))
        line=np.polyfit(offsets,levels,1)
        assert max(abs(np.polyval(line,offsets)-levels))<.001
        heights=np.polyval(line,distances)
        result[side]=[[float(d),float(z)] for d,z in zip(distances,heights)]
    return result

def coping_row(terminal,frame,side,s,length,half,kerb_rise,crossing,road_edge):
    centre,left=frame
    (u0,h0),(v0,h1)=terminal
    join=smooth(s/1.55)
    width_blend=smooth(s/.24)
    begin=u0*(1.-width_blend)+(half-.025)*width_blend
    end=v0*(1.-width_blend)+(half+.148)*width_blend
    fade=1.-smooth((s-(length-4.0))/3.2)
    reveal=(.018*(1.-crossing)+.001*crossing)*fade
    # A narrow bevel gives the original stone rim a light-catching edge in the low camera.
    target_in=kerb_rise+reveal-(1.-fade)*.009
    target_out=target_in+.0035*fade
    first=road_edge[2]+h0*(1.-join)+target_in*join
    last=road_edge[2]+h1*(1.-join)+target_out*join
    ring=[]
    for f,bevel in [(0.,0.),(.095,.005),(.90,.005),(1.,0.)]:
        u=begin*(1.-f)+end*f
        z=first*(1.-f)+last*f+bevel*width_blend*fade*(1.-crossing)
        ring.append(np.r_[centre+side*left*u,z])
    # These land below the local walking surface to close both long sides.
    ring.extend([np.r_[ring[0][:2],min(first,road_edge[2])-.012],
                 np.r_[ring[3][:2],min(last,road_edge[2]+kerb_rise)-.012]])
    return ring

def link(mesh,old,row):
    for i in range(3):
        mesh.face(KERB,'Kerb',[old[i],row[i],row[i+1],old[i+1]],1.8)
    mesh.wall(KERB,'Kerb',[old[4],row[4],row[0],old[0]],old[0]+(old[0]-old[3]))
    mesh.wall(KERB,'Kerb',[old[3],row[3],row[5],old[5]],old[3]+(old[3]-old[0]))

def end_cap(mesh,row,visible_from):
    mesh.wall(KERB,'Kerb',[row[4],*row[:4],row[5]],visible_from)
