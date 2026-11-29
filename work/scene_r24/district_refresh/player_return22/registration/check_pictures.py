"""Verify the 22 player originals, released camera pairs and the final paged game captures."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parents[2] / 'project/chongqing_godot_v05'
GROUPS = ['rooms', 'public', 'north_yards', 'footway', 'mapped_window', 'north_yards',
          'north_yards', 'rooms', 'terrain', 'core_wing', 'mati_slope', 'mail',
          'library', 'garden', 'terrain', 'bore', 'rail/protected-paths', 'underpass',
          'underpass', 'arcades', 'arcades', 'public']


def matrix(source, name):
    return next(row for row in source if row['id'] == name)


def picture(path):
    with Image.open(path) as im:
        return np.asarray(im.convert('RGB'), dtype=np.int16)


def file_info(path):
    with path.open('rb') as stream:
        h = sha256()
        for chunk in iter(lambda: stream.read(1024*1024), b''):
            h.update(chunk)
    return {'bytes': path.stat().st_size, 'sha256': h.hexdigest()}


def read_json(path):
    return json.loads(path.read_bytes())


def verify(final):
    shots = ROOT / 'evidence'
    with (ROOT / 'originals.tsv').open() as inp:
        windows = {row['id']:row for row in csv.DictReader(inp,delimiter='\t')}
    views = read_json(PROJECT / 'assets/district_500/return22-views.json')
    finished = read_json(final / 'matrices.json')
    rows = []
    for index,group in enumerate(GROUPS, start=1):
        label=f'{index:02d}'
        eye=views[label]['id']
        folder=shots/group
        original=shots/'windows'/(label+'.png')
        record=file_info(original)
        assert record['sha256']==windows[label]['sha256'] and record['bytes']==int(windows[label]['bytes']), label
        before=folder/(eye+'-before.png')
        after=folder/(eye+'-after.png')
        composed=final/(eye+'.png')
        base=matrix(read_json(folder/(eye+'-parent-matrix.json')),eye)
        batch=matrix(read_json(folder/'candidate-matrices.json'),eye)
        joint=matrix(finished,eye)
        assert base==batch and base['pixels']==joint['pixels'] and joint['write_code']==0,label
        deviation=max(float(np.abs(np.array(base[key])-np.array(joint[key])).max())
                      for key in ['view_columns','projection_columns'])
        assert deviation<.00002,(label,deviation)
        parents,candidate,packed=map(picture,[before,after,composed])
        batch_diff=np.abs(parents-candidate).max(axis=2)
        pack_diff=np.abs(packed-candidate).max(axis=2)
        assert np.ptp(packed)>32,label
        rows.append({'number':label,'view':eye,'batch_directory':group,'original':record,
                     'before':file_info(before),'after':file_info(after),'joint_capture':file_info(composed),
                     'width_height':joint['pixels'],'maximum_matrix_difference':deviation,
                     'batch_changed_pixels_above_12':int((batch_diff>12).sum()),
                     'joint_vs_batch_pixels_above_12':int((pack_diff>12).sum())})
    return rows


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('final_frames',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    result=verify(args.final_frames)
    args.output.write_text(json.dumps({'registered_views':len(result),'views':result},indent=2)+'\n')
