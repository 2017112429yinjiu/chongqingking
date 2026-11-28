"""Move closed QA runs' regenerable GLES shader binaries into a verified scratch store.

Use a new manifest on the persistent drive. A run can recreate these GLSC files;
no project, scene, save, image, log, pipeline cache or Git path is selected.
"""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile


def archive(root, store, manifest):
    root = root.resolve(strict=True)
    store.mkdir(parents=True, exist_ok=True)
    if root.stat().st_dev == store.stat().st_dev:
        raise ValueError("choose a scratch volume distinct from the QA drive")
    free_before = shutil.disk_usage(root).free
    count = 0
    with manifest.open("x", encoding="utf8") as receipt:
        for folder in sorted(root.rglob("shader_cache")):
            if folder.is_symlink() or folder.parent.parent.name != "app_userdata":
                continue
            for path in sorted(folder.rglob("*.cache")):
                if path.is_symlink() or folder.resolve() not in path.resolve().parents:
                    continue
                initial = path.stat()
                with path.open("rb") as stream:
                    if stream.read(4) != b"GLSC":
                        continue
                    stream.seek(0)
                    data = stream.read()
                digest = hashlib.sha256(data).hexdigest()
                target = store / (digest + ".gz")
                if not target.exists():
                    with tempfile.NamedTemporaryFile(dir=store, delete=False) as tmp:
                        tmp.write(gzip.compress(data, compresslevel=2, mtime=0))
                    os.replace(tmp.name, target)
                with gzip.open(target, "rb") as check:
                    if hashlib.file_digest(check, "sha256").hexdigest() != digest:
                        raise IOError(str(target))
                current = path.stat()
                if (current.st_ino, current.st_size, current.st_mtime_ns) != (
                        initial.st_ino, initial.st_size, initial.st_mtime_ns):
                    continue
                receipt.write(json.dumps([str(path.relative_to(root)), initial.st_size, digest],
                                         ensure_ascii=False) + "\n")
                receipt.flush()
                path.unlink()
                count += 1
    print(json.dumps({"files": count, "persistent_before": free_before,
                      "persistent_after": shutil.disk_usage(root).free,
                      "scratch_after": shutil.disk_usage(store).free}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("closed_qa_root", "scratch_store", "new_manifest"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    archive(args.closed_qa_root, args.scratch_store, args.new_manifest)
