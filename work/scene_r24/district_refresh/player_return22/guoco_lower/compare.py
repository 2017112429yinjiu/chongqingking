"""Compare the two native captures at each fixed camera and retain their projection and lighting."""
from pathlib import Path
import argparse
import hashlib
import json

import numpy as np
from PIL import Image


def compare(parent, candidate):
    settings = [json.loads((p / "native-settings.json").read_bytes()) for p in (parent, candidate)]
    setup = ("device", "engine", "renderer", "window_pixels", "sun_rotation_rad", "sun_energy", "sun_shadows",
             "root_3d_scale", "normal_paging", "scene")
    assert all(settings[0][k] == settings[1][k] for k in setup)
    camera = ("id", "eye_enu", "target_enu", "view_columns", "projection_columns", "fov_deg", "cull_mask",
              "camera_near_far", "pixels")
    first, second = [{r["id"]:r for r in group["frames"]} for group in settings]
    assert first.keys() == second.keys()
    pairs = {}
    for key, before in first.items():
        after = second[key]
        assert all(before[k] == after[k] for k in camera)
        for capture in (before,after):
            assert not capture["pending"] and set(capture["wanted"])==set(capture["resident_high"])
        assert before["wanted"] == after["wanted"]
        images = [root / (key+".png") for root in (parent, candidate)]
        a, b = [np.array(Image.open(path).convert("RGB"),dtype=np.int16) for path in images]
        diff = np.max(np.abs(b - a),axis=2)
        pairs[key] = {"before_sha256":hashlib.sha256(images[0].read_bytes()).hexdigest(),
                      "after_sha256":hashlib.sha256(images[1].read_bytes()).hexdigest(),
                      "pixels":int(diff.size), "pixels_changed":int(np.count_nonzero(diff)),
                      "max_channel_change_over_12":int(np.count_nonzero(diff>12)),
                      "wanted_cells":before["wanted"], "matrices_equal":True}
    return {"setup":{k:settings[0][k] for k in setup}, "pairs":pairs}


if __name__ == "__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("parent",type=Path)
    cli.add_argument("candidate",type=Path)
    cli.add_argument("output",type=Path)
    args=cli.parse_args()
    args.output.write_text(json.dumps(compare(args.parent,args.candidate),indent=2)+"\n")
