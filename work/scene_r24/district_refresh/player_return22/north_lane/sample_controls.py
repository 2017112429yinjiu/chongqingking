"""Locations on the original exterior step ends and the retained wall, in project metres."""
from pathlib import Path
import json,math
import numpy as np
here=Path(__file__).resolve().parent
assets=here.parents[3]/'project/chongqing_godot_v05/assets/district_500'
p=next(x for x in json.loads((assets/'layout.json').read_text())['plots'] if x['plot_id']==46)
axis=np.array([math.cos(p['bearing']),math.sin(p['bearing'])])
side=np.array([-axis[1],axis[0]])
def en(u,v):return (np.array(p['east_north'])+u*axis+v*side).tolist()
mid,back=p['door_u'],p['depth']/2
sites={'07':[]}
for i,run in enumerate([.24,1.16]+[1.4+(i+.5)*.32 for i in range(33)]+[12.28,12.94,13.60]):
 for delta in [-1.27,-1.17,0.,1.17,1.27]:
    sites['07'].append({'u':mid+delta,'v':run,'en':en(mid+delta,back+run),'id':i,'sill':p['height']})
line=np.array([q['east_north'] for q in json.loads((here.parents[1]/'street_groups/north_edges/field.json').read_text())['road_chains']['41']['stations'][:4]])
ds=np.linalg.norm(np.diff(line,axis=0),axis=1)
cum=np.r_[0.,ds.cumsum()]
norm=np.diff(line,axis=0)/ds[:,None];norm=np.column_stack((-norm[:,1],norm[:,0]))
middle=norm[:-1]+norm[1:];middle/=np.linalg.norm(middle,axis=1)[:,None];middle/=np.einsum('ij,ij->i',middle,norm[1:])[:,None]
corners=np.vstack((norm[0],middle,norm[-1]))
def wall(s,v):
 k=min(len(ds)-1,max(0,np.searchsorted(cum,s,side='right')-1))
 frac=(s-cum[k])/ds[k];a,b=line[k:k+2]
 return (a+(b-a)*frac+(corners[k]*(1-frac)+corners[k+1]*frac)*v).tolist()
sites['03']=[{'u':s,'v':v,'en':wall(s,v)} for s in np.round(np.linspace(8.75,23.4,23),4) for v in [2.89,3.1,3.56,4.7,5.8,7.3]]
(here/'section-controls.json').write_text(json.dumps(sites,indent=1)+'\n')
