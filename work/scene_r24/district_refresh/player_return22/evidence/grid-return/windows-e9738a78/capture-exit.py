"""Verify a complete image set separately from the unmodified strict error status."""
import json
import re
import sys
from pathlib import Path

from PIL import Image

folder, guide = map(Path, sys.argv[1:])
strict = int((folder / 'exit.txt').read_text())
raw_code = folder / 'process-exit.txt'
engine_exit = int(raw_code.read_text()) if raw_code.is_file() else None
log = (folder / 'engine.log').read_text()
errors = [line for line in log.splitlines() if line.startswith(('ERROR:', 'SCRIPT ERROR:', 'SHADER ERROR:'))]
destructor = re.compile(r'ERROR: Texture with GL ID of (\d+): leaked (\d+) bytes\.\n\s+at: ~Utilities \(drivers/gles3/storage/utilities\.cpp:\d+\)\n?')
leaks = []
if strict:
    assert strict == 2 and engine_exit in (None, 0), (strict, engine_exit)
    assert errors and 'CQ_READY ' in log
    tail = log[log.index(errors[0]):]
    assert destructor.sub('', tail).strip() == '' and log.index(errors[0]) > log.index('CQ_READY ')
    leaks = [{'gl_id': int(gl_id), 'bytes': int(size)} for gl_id, size in destructor.findall(tail)]
    assert len(leaks) == len(errors)
else:
    assert not errors and engine_exit in (None, 0)

ids = [p['id'] for p in json.loads(guide.read_bytes())['views']]
rows = json.loads((folder / 'matrices.json').read_bytes())
settings = json.loads((folder / 'native-settings.json').read_bytes())
assert len(ids) == 50 and [r['id'] for r in rows] == ids and settings['frames'] == rows
assert sorted(p.stem for p in folder.glob('*.png')) == ids
for row in rows:
    assert row['pixels'] == [1280, 720] and row['fov_deg'] == 68 and row['write_code'] == 0
    assert not row['pending'] and len(set(row['wanted'])) == 5 and set(row['wanted']) == set(row['resident_high'])
    with Image.open(folder / (row['id'] + '.png')) as frame:
        frame.load()
        assert frame.format == 'PNG' and frame.size == (1280, 720)
review = {'strict_exit': strict, 'process_exit': engine_exit, 'pngs_decoded': len(rows),
          'last_complete_frame': ids[-1], 'gles3_teardown_textures': leaks,
          'teardown_leak_bytes': sum(leak['bytes'] for leak in leaks)}
(folder / 'capture-exit-review.json').write_text(json.dumps(review, indent=1) + '\n')
print(json.dumps(review))
