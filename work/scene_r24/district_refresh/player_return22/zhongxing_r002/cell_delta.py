"""Produce just the changed members of a complete Godot district-cell bake."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
def build(parent, fresh, target):
    manifest='.cq_district_cells/manifest.json'
    with ZipFile(parent) as a,ZipFile(fresh) as b,ZipFile(target,'w',compression=ZIP_DEFLATED) as patch:
        old=set(a.namelist());new=set(b.namelist())
        if old-new:raise ValueError('Bake removed members. Publish the complete updated archive.')
        basis=sha256(a.read(manifest)).hexdigest()
        revised=sha256(b.read(manifest)).hexdigest()
        changed=[]
        for name in sorted(new):
            data=b.read(name)
            if name in old and sha256(a.read(name)).digest()==sha256(data).digest():continue
            info=ZipInfo(name,(2000,1,1,0,0,0))
            info.compress_type=ZIP_DEFLATED;info.external_attr=0o600<<16
            patch.writestr(info,data);changed.append(name)
    with ZipFile(parent) as a,ZipFile(target) as patch,ZipFile(fresh) as b:
        included=set(patch.namelist())
        for member in b.namelist():
            merged=patch.read(member) if member in included else a.read(member)
            assert sha256(merged).digest()==sha256(b.read(member)).digest(),member
    return {'base_manifest_sha256':basis,'result_manifest_sha256':revised,'original_members':len(old),
            'result_members':len(new),'replacement_members':changed,'patch_bytes':target.stat().st_size,
            'patch_sha256':sha256(target.read_bytes()).hexdigest(),'checked_all_members':True}
if __name__=='__main__':
    args=ArgumentParser();args.add_argument('parent',type=Path);args.add_argument('fresh',type=Path);args.add_argument('target',type=Path);args.add_argument('report',type=Path)
    v=args.parse_args()
    v.report.write_text(json.dumps(build(v.parent,v.fresh,v.target),indent=1)+'\n')
