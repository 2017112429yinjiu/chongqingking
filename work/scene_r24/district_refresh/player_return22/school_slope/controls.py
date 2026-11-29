"""Register the residential outline and the two arms of Matis Street in the existing EN control."""
from pathlib import Path
import sys,json,hashlib
from xml.etree import ElementTree
import numpy as np
here=Path(__file__).resolve().parent
raw=Path(sys.argv[1]).read_bytes()
doc=ElementTree.fromstring(raw)
n={p.get('id'):[float(p.get('lon')),float(p.get('lat'))] for p in doc.findall('node')}
f=json.loads((here.parents[1]/'street_groups/north_edges/field.json').read_text())['transform']
ways={}
for key in ['1413081560','1413081561','1513362409','59146654','809889632']:
    w=doc.find(f"way[@id='{key}']")
    point=np.array([n[q.get('ref')] for q in w.findall('nd')])
    ways[key]={'version':w.get('version'),'tags':{q.get('k'):q.get('v') for q in w.findall('tag')},
               'en':(np.c_[point-f['wgs_origin'],np.ones(len(point))]@f['matrix']).round(5).tolist()}
(here/'plan.json').write_text(json.dumps({'credit':'© OpenStreetMap contributors, ODbL 1.0',
    'source':'https://api.openstreetmap.org/api/0.6/map?bbox=106.56130,29.55067,106.56756,29.55576',
    'source_sha256':hashlib.sha256(raw).hexdigest(),'control_way':'734116601','ways':ways},ensure_ascii=False,indent=1)+'\n')
