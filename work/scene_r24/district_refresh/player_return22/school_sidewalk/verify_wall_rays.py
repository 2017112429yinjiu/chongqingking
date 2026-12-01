"""Report first physical and visible hits at the exact same pixels of the bent public street."""

import json
from pathlib import Path
import sys

NAME = "COL_Outer500_Retaining_and_boundaries"


def owner(hit):
    names = hit.get("owner", "").split("/")
    return names[-2] if names[-1] == "CQ_StaticCollision" and len(names) > 1 else names[-1]


def summary(ray):
    visible = ray["visible"][0]
    return {
        "visible": owner(visible),
        "visible_m": visible["m"],
        "physical": owner(ray["physical"]),
        "physical_m": ray["physical"].get("m"),
    }


def compare(before, after):
    lhs, rhs = (json.loads(path.read_bytes())["views"]["along-wall"] for path in (before, after))
    assert lhs["eye_enu"] == rhs["eye_enu"] and lhs["target_enu"] == rhs["target_enu"]
    rows = []
    for old, new in zip(lhs["rays"], rhs["rays"], strict=True):
        assert old["screen_px"] == new["screen_px"] and old["direction_enu"] == new["direction_enu"]
        rows.append({"screen_px": old["screen_px"], "old": summary(old), "final": summary(new)})
    selected = rows[2::5]
    assert len(rows) == 30 and len(selected) == 6
    assert all(r["old"]["visible"] == r["old"]["physical"] == NAME for r in selected)
    assert all(NAME not in (r["final"]["visible"], r["final"]["physical"]) for r in selected)
    results = {
        "ray_count": len(rows),
        "selected_centres": len(selected),
        "before_first_visual_sheet": sum(r["old"]["visible"] == NAME for r in rows),
        "after_first_visual_sheet": sum(r["final"]["visible"] == NAME for r in rows),
        "before_first_physical_sheet": sum(r["old"]["physical"] == NAME for r in rows),
        "after_first_physical_sheet": sum(r["final"]["physical"] == NAME for r in rows),
        "rays": rows,
    }
    return results


if __name__ == "__main__":
    a, b, out = map(Path, sys.argv[1:])
    result = compare(a, b)
    out.write_text(json.dumps(result, indent=1) + "\n")
    print(
        "Along-street pixels",
        len(result["rays"]),
        result["before_first_visual_sheet"],
        result["after_first_visual_sheet"],
    )
