"""Hash the current native packs or check the new overlay against every freshly baked resource."""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import argparse,json

def digest(data):return sha256(data).hexdigest()
def members(paths):
    merged={}
    for path in paths:
        with ZipFile(path) as archive:
            for name in archive.namelist():
                merged[name]=digest(archive.read(name))
    return merged
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('output',type=Path)
    cli.add_argument('packs',type=Path,nargs='+')
    cli.add_argument('--loose',type=Path)
    args=cli.parse_args()
    table=members(args.packs)
    if args.loose:
        exact={'.cq_district_cells/'+p.name:digest(p.read_bytes()) for p in args.loose.iterdir() if p.is_file()}
        if table!=exact:raise ValueError('Published cell resources differ from the native bake')
        with ZipFile(args.packs[-1]) as patch:
            fresh=patch.namelist()
        table={'all_resource_hashes_match':True,'members':len(table),'changed_members':fresh,
               'manifest_sha256':table['.cq_district_cells/manifest.json'],'patch_sha256':digest(args.packs[-1].read_bytes())}
    args.output.write_text(json.dumps(table,indent=1)+'\n')
