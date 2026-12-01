"""Build the independent public school-front layer for the normal district."""

import json
from pathlib import Path
import sys
import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from frame import Sidewalk, SKINS, UVSurface, materials, point
from masonry import frontage, steps, street_line, sloping_wall, rendered_plinth
from hedge import planting
from surfaces import surfaces
from street_support import clear_street, WALL
from forecourt import forecourt


def build(out):
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = Sidewalk()
    m = materials(s)
    stone, paving, letters, plants = [s.mesh(name, UVSurface) for name in SKINS]
    aprons = s.mesh("COL_Player24_SchoolForecourt", UVSurface)
    repair = clear_street(s)
    frontage(stone, letters, m)
    forecourt(s, stone, aprons, m)
    steps(s, paving, m)
    surfaces(s, paving, m, street_line)
    sloping_wall(s, stone, m)
    cladding = rendered_plinth(s, stone, m)
    planting(s, stone, plants, m)
    start = point(-3.30, -2.54, s.support(-3.30, -2.54) + 0.05)
    s.points["school-sidewalk"] = [list(start), list(point(1.53, -2.78, 1.55))]
    s.save(out)
    prefix = out / "acceptance-school-sidewalk"
    plan = json.loads(prefix.with_suffix(".json").read_bytes())
    plan["new_meshes"] = [aprons.name]
    plan["replacement_meshes"] = [*SKINS, WALL]
    plan["street_sheet_repair"] = repair
    plan["street_plinth_faces"] = cladding
    prefix.with_suffix(".json").write_text(json.dumps(plan, indent=1, ensure_ascii=False) + "\n")
    for suffix in (".blend", ".glb", ".json"):
        prefix.with_suffix(suffix).replace(out / ("school-sidewalk" + suffix))


if __name__ == "__main__":
    build(Path(sys.argv[-1]).resolve())
