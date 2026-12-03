"""Check the former terrain spikes against live rendered triangles and Godot physics."""
from pathlib import Path
import json
import sys


def evaluate(directory):
    guide = json.loads(Path(__file__).with_name('edge-pixels.json').read_bytes())
    result = json.loads((directory / 'grid-owner-and-contact.json').read_bytes())
    rows = {}
    for eye in guide['views']:
        selected = {tuple(pixel) for pixel in eye['former_intrusions']}
        contacts = []
        for sample in result['views'][eye['id']]['rays']:
            pixel = tuple(round(v) for v in sample['screen_px'])
            if pixel not in selected:
                continue
            mesh = sample['visible'][0] if sample['visible'] else {}
            solid = sample['physical']
            names = [str(hit.get('owner', '')) for hit in [mesh, solid]]
            masonry = ('COL_ResidentialCourtFacingFoundations','COL_CampusSideRetainingMasonry')
            agrees = all(any(owner in name.split('/') for owner in masonry) for name in names)
            gap = abs(float(mesh.get('m', 1000.0)) - float(solid.get('m', -1000.0)))
            contacts.append({'pixel':pixel, 'visible':mesh, 'physical':solid,
                             'first_hit_gap_m':gap, 'clear':agrees and gap < .15})
        assert len(contacts) == len(selected)
        rows[eye['id']] = {'cleared':sum(row['clear'] for row in contacts),'total':len(selected),'samples':contacts}
    (directory/'earth-edge.json').write_text(json.dumps(rows,indent=1)+'\n')
    if not all(row['cleared'] == row['total'] for row in rows.values()):
        raise SystemExit('An original projected terrain crest is still first at a registered pixel.')


if __name__ == '__main__':
    evaluate(Path(sys.argv[1]))
