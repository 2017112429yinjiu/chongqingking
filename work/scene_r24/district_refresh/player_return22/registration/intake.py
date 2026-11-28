"""Verify the 22 Windows originals and select registered geometry from the public baseline."""
import csv
from hashlib import file_digest
import json
from pathlib import Path
from tarfile import open as open_tar

from PIL import Image

root=Path(__file__).resolve().parents[1]
rows=list(csv.DictReader((root/'originals.tsv').open(),delimiter='\t'))
assert [r['id'] for r in rows]==[f'{i:02d}' for i in range(1,23)]
for row in rows:
    path=root/'evidence/windows'/(row['id']+'.png')
    with path.open('rb') as stream:
        assert path.stat().st_size==int(row['bytes']) and file_digest(stream,'sha256').hexdigest()==row['sha256'],path
    with Image.open(path) as frame:
        frame.load()
        assert frame.size==(2560,1392),path
with open_tar(root/'evidence/baseline-grid-raw.tar.gz') as archive:
    geometry=json.load(archive.extractfile('geometry.json'))
    ground=json.load(archive.extractfile('layers.json'))
sites={
    '01':['Outer500_Street_furniture','COL_Outer500_Frame_42','COL_Outer500_Building_envelopes'],
    '02-04':['Review42_','Review41_','SchoolGate','SchoolLane'],
    '08':['Review46_PublicShadeTree_','Liangtingzi45_LaneTree','Outer500_Plant_041','COL_Outer500_Frame_45'],
    '12':['Unit22_Fittings','COL_Unit22_Stairhall'],
    '13':['Court_Jinma_Tree_','JinmaLibrary'],
    '18-19':['Changbin02_RegisteredFlyoverBay','Changbin02_RegisteredPiers'],
    '20':['Guoco_Podium','Guoco_T1','Guoco_T2'],
    '22':['Review43_','COL_Liangtingzi_RearStair_43']}
objects={}
for site,keys in sites.items():
    objects[site]=[dict(path=n[0],scene=n[4],visible=n[1],center_godot_xyz=n[5],extent_godot_xyz=n[6])
                   for n in geometry['nodes'] if any(k in n[0].split('/')[-1] for k in keys)]
assert all(objects.values())
columns=[hit for cell in ground['cells'] for hit in cell['samples']]
report={'player_game_commit':'6c81955e9eacc35396fcdef726abf36ec0757817','png_count':len(rows),'png_bytes':sum(int(r['bytes']) for r in rows),
        'png_dimensions':[2560,1392],'scene_mesh_records':len(geometry['nodes']),'cells':len(ground['cells']),
        'sampled_columns':len(columns),'with_hits':sum(bool(c[2]) for c in columns),'with_multiple_hits':sum(len(c[2])>1 for c in columns),
        'geometry_candidates':objects,'source':'../baseline-grid-raw.tar.gz; node source_scene refers to its scene instance, later replacement meshes may have a different donor'}
(root/'evidence/registration/intake.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
