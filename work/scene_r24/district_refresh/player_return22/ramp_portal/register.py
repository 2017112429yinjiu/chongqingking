"""Register the shared bridge/tunnel node using the project's original 734116601 control."""
from pathlib import Path
from xml.etree import ElementTree as ET
import hashlib,json,sys,numpy as np
here=Path(__file__).resolve().parent
source=Path(sys.argv[1]).read_bytes();doc=ET.fromstring(source)
nod={n.get('id'):[float(n.get('lon')),float(n.get('lat'))] for n in doc.findall('node')}
tr=json.loads((here.parents[1]/'street_groups/north_edges/field.json').read_text())['transform']
ways={}
for id in ['1256839997','1256840006','1256840008']:
 w=doc.find(f"way[@id='{id}']");ids=[i.get('ref') for i in w.findall('nd')];xy=np.array([nod[i] for i in ids]);en=np.c_[xy-tr['wgs_origin'],np.ones(len(xy))]@tr['matrix']
 ways[id]={'version':w.get('version'),'nodes':ids,'en':en.round(5).tolist(),'tags':{t.get('k'):t.get('v') for t in w.findall('tag')}}
assert ways['1256839997']['nodes'][0] in ways['1256840006']['nodes']
record={'attribution':'© OpenStreetMap contributors, ODbL 1.0','url':'https://api.openstreetmap.org/api/0.6/map?bbox=106.56130,29.55067,106.56756,29.55576','sha256':hashlib.sha256(source).hexdigest(),'ways':ways}
(here/'connected-ways.json').write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n')
