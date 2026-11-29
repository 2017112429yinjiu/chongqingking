"""Set supported bases for the four existing scans crossed by the new roadbed."""
from math import hypot
from shapely.geometry import Point

import numpy as np

# Public-road gameplay adjustments in the same verge, in project E/N metres.
# The open street map does not supply surveyed tree coordinates.
VERGE = {
    "Outer500_Plant_016": (136.0, -30.0),
    "Outer500_Plant_065": (170.0, -103.0),
    "Outer500_Plant_236": (118.0, -86.0),
    "Outer500_Plant_260": (113.0, -85.4),
}


def root_offsets(model, node):
    geometry = model.model["meshes"][node["mesh"]]
    bark = next(p for p in geometry["primitives"]
                if model.model["materials"][p["material"]]["name"] in ("Scan tree_small_02", "Scan island_tree_01"))
    vertices = model.array(bark["attributes"]["POSITION"]).astype(float)
    vertices *= np.array(node["scale"])
    # Use the actual basal ring of the trunk scan, excluding leaves and branches.
    low = np.unique(vertices[vertices[:, 1] <= vertices[:, 1].min() + .048].round(6), axis=0)
    qx, qy, qz, qw = node["rotation"]
    assert max(abs(qx), abs(qz)) < .00001
    cosine, sine = 1. - 2. * qy*qy, 2. * qw*qy
    return np.column_stack((cosine*low[:, 0]+sine*low[:, 2],
                            sine*low[:, 0]-cosine*low[:, 2], low[:, 1]))


def verge_trees(model, terrain, roadbed):
    records = {}
    for name, (east, north) in VERGE.items():
        node = model.nodes[name]
        ox, up, oz = node["translation"]
        base = root_offsets(model, node)
        samples = [(east+dx, north+dn, dz) for dx, dn, dz in base]
        support = [terrain.at(x, y) for x, y, _ in samples]
        mesh_up = min(z - dz for z, (_, _, dz) in zip(support, samples)) - .025
        nearest = min(roadbed.distance(Point(x, y)) for x, y, _ in samples)
        assert nearest > .65, (name, nearest)
        records[name] = {
            "old_enu": [ox, -oz, up],
            "mesh_enu": [east, north, round(mesh_up, 6)],
            "soil_up": round(terrain.at(east, north), 6),
            "displacement_en_m": round(hypot(east-ox, north+oz), 4),
            "root_to_formation_min_m": round(nearest, 4),
            "basal_ring_samples": [[round(x, 6), round(y, 6), round(dz, 6)] for x, y, dz in samples],
            "design": "Retained game tree on adjacent soil outside the new walk and road."
        }
    return records
