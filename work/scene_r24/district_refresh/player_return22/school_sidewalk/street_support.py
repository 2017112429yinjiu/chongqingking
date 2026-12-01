"""Remove the local unbacked district sheet that crosses the surfaced public street."""

import json
import bmesh
from frame import HERE, local

WALL = "COL_Outer500_Retaining_and_boundaries"


def clear_street(scope):
    wall = scope.risers[1]
    assert wall.name == WALL
    bm = bmesh.new()
    bm.from_mesh(wall.data)
    cut = []
    span = []
    for f in bm.faces:
        if wall.material_slots[f.material_index].name != "CQEastParentSlot017":
            continue
        p = [local(wall.matrix_world @ vertex.co) for vertex in f.verts]
        u = sum(row[0] for row in p) / len(p)
        # The original sheet crosses two independent footway surfaces. Only this
        # connected straight run matches the registered wall plane and its 1.35 m web.
        if -5.34 < u < 18.70 and all(abs(v - (3.407 - 0.5242 * x)) < 0.028 for x, v, h in p):
            span.extend(p)
            cut.append(f)
    assert len(cut) == 14, len(cut)
    old = len(bm.faces)
    bmesh.ops.delete(bm, geom=cut, context="FACES")
    bm.to_mesh(wall.data)
    bm.free()
    wall.data.update()
    scope.replacement.append(wall)
    assets = HERE.parents[3] / "project/chongqing_godot_v05/assets/district_500"
    scope.borrowed[WALL] = json.loads((assets / "matijie-r066.json").read_bytes())["borrowed_materials"][
        WALL
    ]
    return {
        "same_owner": WALL,
        "faces_before": old,
        "faces_after": len(wall.data.polygons),
        "sheet_faces_removed": len(cut),
        "u_limits_game_m": [min(p[0] for p in span), max(p[0] for p in span)],
    }
