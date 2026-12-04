"""Inventory the frozen workspace in a new directory, without writing to the sources."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[2]
ROOTS = (ROOT / "work", ROOT / "outputs")
GAME_ASSETS = ROOT / "work/project/chongqing_godot_v05/assets"
CACHES = {".git", ".godot", ".import", "__pycache__", ".pytest_cache"}


def raise_walk_error(error):
    raise error


def files_in_scope():
    for source in ROOTS:
        for directory, subdirs, filenames in os.walk(source, onerror=raise_walk_error):
            parent = Path(directory)
            subdirs[:] = [
                name for name in subdirs
                if name not in CACHES and parent / name != ROOT / "work/tools"
            ]
            for filename in filenames:
                yield parent / filename


def glb_record(path):
    with path.open("rb") as source:
        magic, version, total = struct.unpack("<4sII", source.read(12))
        size, chunk = struct.unpack("<I4s", source.read(8))
        if (magic, version, chunk) != (b"glTF", 2, b"JSON") or total != path.stat().st_size:
            raise ValueError(f"Invalid GLB header in {path}")
        data = json.loads(source.read(size))
    meshes = data.get("meshes", [])
    return {
        "path": path.relative_to(ROOT).as_posix(),
        "mesh_nodes": [
            [i, node.get("name", ""), node["mesh"], meshes[node["mesh"]].get("name", "")]
            for i, node in enumerate(data.get("nodes", [])) if "mesh" in node
        ],
        "materials": [material.get("name", "") for material in data.get("materials", [])],
        "animations": [animation.get("name", "") for animation in data.get("animations", [])],
    }


def write_line(stream, record):
    stream.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")


def build(destination):
    if destination.exists() or any(destination.is_relative_to(root) for root in ROOTS):
        raise ValueError("Choose a new output directory outside work and outputs.")
    tracked = subprocess.check_output(
        ["git", "ls-files", "-z", "--", "work", "outputs"], cwd=ROOT
    ).decode("utf-8").split("\0")
    tracked = set(tracked)
    paths = sorted(files_in_scope(), key=lambda p: p.relative_to(ROOT).as_posix())
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as staging:
        output = Path(staging) / "catalog"
        output.mkdir()
        with (output / "files.jsonl").open("w", encoding="utf-8", newline="\n") as files, (
            output / "runtime-glb.jsonl"
        ).open("w", encoding="utf-8", newline="\n") as models:
            for path in paths:
                relative = path.relative_to(ROOT).as_posix()
                before = path.stat()
                digest = hashlib.sha256()
                with path.open("rb") as source:
                    for block in iter(lambda: source.read(2**20), b""):
                        digest.update(block)
                after = path.stat()
                if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
                    raise OSError(f"File changed during cataloguing: {relative}")
                write_line(files, {"path": relative, "bytes": before.st_size,
                                   "storage": "git" if relative in tracked else "local",
                                   "sha256": digest.hexdigest()})
                if path.is_relative_to(GAME_ASSETS) and path.suffix.lower() == ".glb":
                    write_line(models, glb_record(path))
        output.rename(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="a new directory outside work and outputs")
    build(parser.parse_args().destination.resolve())
