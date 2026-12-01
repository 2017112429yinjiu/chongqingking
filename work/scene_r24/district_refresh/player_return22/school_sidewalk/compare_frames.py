"""Compare the two registered pavement screenshots without rescaling their pixels."""

from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image


def compare(before, after):
    a, b = [json.loads((folder / "native-settings.json").read_bytes()) for folder in (before, after)]
    settings = (
        "scene",
        "engine",
        "renderer",
        "device",
        "sun_shadows",
        "sun_energy",
        "sun_rotation_rad",
        "root_3d_scale",
        "normal_paging",
    )
    assert all(a[key] == b[key] for key in settings) and b["normal_paging"]
    prior = {row["id"]: row for row in a["frames"]}
    assert set(prior) == {row["id"] for row in b["frames"]} == {"front-walk", "along-wall"}
    output = {key: b[key] for key in settings}
    output["views"] = []
    for row in b["frames"]:
        name = row["id"]
        matched = (
            "eye_enu",
            "target_enu",
            "pixels",
            "fov_deg",
            "view_columns",
            "projection_columns",
            "camera_near_far",
            "cull_mask",
        )
        assert all(prior[name][key] == row[key] for key in matched)
        for pose in [prior[name], row]:
            assert not pose["pending"] and len(pose["resident_high"]) == 5
            assert set(pose["wanted"]) == set(pose["resident_high"])
        files = [folder / (name + ".png") for folder in (before, after)]
        frames = [np.asarray(Image.open(file).convert("RGB"), dtype=np.int16) for file in files]
        assert frames[0].shape == frames[1].shape == (500, 800, 3)
        diff = np.abs(frames[1] - frames[0]).max(axis=2)
        output["views"].append(
            {
                "id": name,
                "same_matrix_projection_and_sun": True,
                "size_px": row["pixels"],
                "fov_deg": row["fov_deg"],
                "pixels_over_12": int((diff > 12).sum()),
                "total_pixels": int(diff.size),
                "resident": row["resident_high"],
                "before_sha256": sha256(files[0].read_bytes()).hexdigest(),
                "after_sha256": sha256(files[1].read_bytes()).hexdigest(),
            }
        )
    return output


if __name__ == "__main__":
    before, after, result = map(Path, sys.argv[1:])
    result.write_text(json.dumps(compare(before, after), indent=2) + "\n")
