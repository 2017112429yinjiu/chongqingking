"""Check the graded abutment plan against the highways of the registered map extract."""
from pathlib import Path
from xml.etree import ElementTree
import json,sys,hashlib
import numpy as np
from shapely.geometry import Polygon,LineString
here=Path(__file__).resolve().parent;data=Path(sys.argv[1]).read_bytes()
doc=ElementTree.fromstring(data);f=json.loads((here.parents[1]/'street_groups/north_edges/field.json').read_text())['transform']
nodes={p.get('id'):[float(p.get('lon')),float(p.get('lat'))] for p in doc.findall('node')}
ctl=json.loads((here/'join.json').read_text());x0=np.array(ctl['original_centreline_terminal_enu'][:2]);old=np.array(ctl['former_bridge_direction']);new=np.array(ctl['mapped_bore_direction']);side=np.array(ctl['section_right'])
def xy(s,v):return x0+s*old+max(0.,s-5.)*(new-old)*np.clip(s/12.,0,1)+v*side
sections=[5.,7.8,10.7,14.,18.,22.,27.,32.,38.,44.,51.]
foot=Polygon([xy(s,-17.7) for s in sections]+[xy(s,17.7) for s in sections[::-1]])
rows=[]
walks=[]
for w in doc.findall('way'):
    tags={t.get('k'):t.get('v') for t in w.findall('tag')}
    if 'highway' not in tags:continue
    geo=np.array([nodes[n.get('ref')] for n in w.findall('nd')])
    route=LineString(np.c_[geo-f['wgs_origin'],np.ones(len(geo))]@f['matrix'])
    if route.distance(foot)<12 and not tags.get('tunnel') and tags.get('highway') in ('steps','path','footway','pedestrian','residential','service','living_street','unclassified'):
        cross=route.intersection(foot.buffer(1.5))
        pieces=[cross] if cross.geom_type=='LineString' else [sub for sub in getattr(cross,'geoms',[]) if sub.geom_type=='LineString']
        samples=[]
        for piece in pieces:
            if piece.length<.25:continue
            count=int(np.ceil(piece.length))+1
            samples.append([[round(x,4) for x in piece.interpolate(t).coords[0]] for t in np.linspace(0.,piece.length,count)])
        walks.append({'way':w.get('id'),'name':tags.get('name',''),'en':[[round(e,5),round(n,5)] for e,n in route.coords],'within_old_bank':samples})
    rows.append({'way':w.get('id'),'name':tags.get('name',''),'distance_m':round(foot.distance(route),3),'intersecting_m':round(foot.intersection(route).length,3),'tunnel':tags.get('tunnel')})
rows.sort(key=lambda q:q['distance_m']);record={'source_sha256':hashlib.sha256(data).hexdigest(),'roads_checked':len(rows),'closest':rows[:7],'crossing':[r for r in rows if r['intersecting_m']>0]}
Path(sys.argv[2]).write_text(json.dumps(record,indent=1,ensure_ascii=False)+'\n')
print(record['closest'][:3])

if len(sys.argv)>3:
    Path(sys.argv[3]).write_text(json.dumps({'source_sha256':record['source_sha256'],'ways':walks},ensure_ascii=False,indent=1)+'\n')
