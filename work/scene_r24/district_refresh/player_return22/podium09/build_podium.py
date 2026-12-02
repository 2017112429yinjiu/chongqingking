"""Register the west end of the bowed commercial base to its two independent street controls."""

from math import ceil, pi, sin
from pathlib import Path
import json
import sys

import bpy
import bmesh
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from street_layer import REFRESH, StreetLayer, StreetGround, UVSurface, smooth

DONOR = REFRESH / "riverside/binjiang/binjiang-70-73.blend"
SPECS = json.loads((REFRESH / "riverside/binjiang/site.json").read_bytes())
NW, NE, SE, SW = [Vector(p) for p in SPECS["ways"]["704006726"]["east_north"][:4]]
AXIS = (NE - NW).normalized()
NORMAL = Vector((-AXIS.y, AXIS.x))
LENGTH = (NE - NW).length
SHELL = "COL_Binjiang_704006726_Curved_Podium"
PANES = "COL_Binjiang_73_Continuous_Bowed_Glazing"
MULLIONS = "Binjiang_73_Fine_Mullions_And_Curtains"
CROWN = "Binjiang_73_Pitched_Sills_And_Planted_Cornice"
REGISTER = json.loads(
    (HERE.parent / "zhongxing_r002/evidence/neighbor-streets/observations.json").read_bytes()
)["grid09"]["podium"]["controls"]
C = Vector(REGISTER["outer_cornice"]["estimate_en"])
G = Vector(REGISTER["curved_window_band_end"]["estimate_en"])
END = 8.10


def wave(u):
    t = min(1.0, max(0.0, u / LENGTH))
    return (
        1.18 * sin(pi * t)
        + 1.01 * sin(pi * min(1.0, max(0.0, (t - 0.38) / 0.54))) ** 2
        + 0.53 * sin(pi * min(1.0, t / 0.36)) ** 2
    )


def old(u, v):
    return NW + AXIS * u + NORMAL * (wave(u) + v)


DC = C - old(0, 0.71)
DG = G - old(END, 0.76)


def weight(u, v):
    # Old east bays, south parking openings and both travel lanes keep their surveyed positions.
    return (1 - smooth((u - END) / (17.0 - END))) * smooth((v + 18.0) / 14.0)


def deformation(u, v):
    along = min(1.0, max(0.0, u / END))
    return DC.lerp(DG, along) * weight(u, v)


def where(u, v, h):
    xy = old(u, v) + deformation(u, v)
    rise = 2.65 * smooth((h - 9.0) / 11.5) * weight(u, v)
    return Vector((*xy, h + rise))


def material(scope, label, stem, tint, roughness):
    src = "district_500/jiefang_textures/" + stem + "-"
    return scope.pbr(
        label,
        tint,
        src + "diff.png",
        src + "nor.png",
        src + "rough.png",
        ambient=0.15,
        tint=tint,
        normal_strength=roughness,
        specular=0.46,
    )


def edit_parent(scope, stone, glazing, shop_glass):
    with bpy.data.libraries.load(str(DONOR)) as (source, selected):
        selected.objects = [SHELL, PANES, MULLIONS, CROWN]
    for ob in selected.objects:
        name = ob.name
        bpy.context.collection.objects.link(ob)
        scope.replacement.append(ob)
        scope.preserve_finishes(ob)
        if name == SHELL:
            # Each inherited floor originally had one straight, 40 m long north edge.
            # Subdivide it before the local bend so its core stays behind the recessed shop windows.
            bm = bmesh.new()
            bm.from_mesh(ob.data)
            for i in range(1, 37):
                position = NW + AXIS * (i * 0.5)
                bmesh.ops.bisect_plane(
                    bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces),
                    dist=0.000005, plane_co=Vector((*position, 0)),
                    plane_no=Vector((*AXIS, 0)), clear_inner=False, clear_outer=False,
                )
            bm.to_mesh(ob.data)
            bm.free()
        if name in (PANES, MULLIONS, CROWN):
            # The old glass rounded all the way around the west end. In the street photo the last
            # window abuts a wide opaque end wall. Cut the bays that fall behind that wall.
            bm = bmesh.new()
            bm.from_mesh(ob.data)
            remove = []
            for f in bm.faces:
                mid = f.calc_center_median()
                u = (mid.xy - NW).dot(AXIS)
                if u < END and 14.04 < mid.z < 19.97:
                    remove.append(f)
            bmesh.ops.delete(bm, geom=remove, context="FACES")
            bm.to_mesh(ob.data)
            bm.free()
        for v in ob.data.vertices:
            xy = v.co.xy - NW
            u = xy.dot(AXIS)
            v.co = where(u, xy.dot(NORMAL) - wave(u), v.co.z)
        for i, mat in enumerate(list(ob.data.materials)):
            replacement = None
            if mat.name == "Binjiang warm slate panels":
                replacement = stone
            elif mat.name == "Binjiang Silver blue continuous curved glass":
                replacement = glazing
            elif mat.name == "Binjiang Glazing in shaded doorways":
                replacement = shop_glass
            if replacement:
                ob.data.materials[i] = replacement
                scope.borrowed[name].pop(mat.name, None)
        ob.data.update()


def beam(mesh, f, a, b, front, back, low, high, finish, pitch=0.8):
    """Joined quad strip with real return and soffit; U follows the bowed shopfront."""
    count = max(1, ceil((b - a) / pitch))
    rows = []
    for i in range(count + 1):
        u = a + (b - a) * i / count
        rows.append([f(u, d, z) for d, z in ((front, low), (back, low), (back, high), (front, high))])
    top_normal = (rows[1][2] - rows[0][2]).cross(rows[1][3] - rows[0][2]).z

    def face(points):
        mesh.face(points if top_normal > 0 else points[::-1], finish)

    for A, B in zip(rows, rows[1:]):
        for k in range(4):
            l = (k + 1) % 4
            face([A[k], B[k], B[l], A[l]])
    face(rows[0][::-1])
    face(rows[-1])


def build(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = StreetLayer("podium09", (130, -109, 13.7), (127, -130, 17))
    cladding = material(s, "weathered russet panel", "podium-stone", (0.97, 0.94, 0.90), 0.64)
    window = material(s, "bowed silver glass", "podium-glass", (0.92, 0.98, 1.0), 0.22)
    seam = s.mapped("shadow joints", "concrete_wall_006", (0.22, 0.17, 0.16))
    stone = s.mapped("bevelled pink stone", "stone_floor", (0.68, 0.45, 0.39))
    iron = s.mapped("edge metal", "rusty_painted_metal", (0.39, 0.44, 0.45), metal=True)
    foot = s.pbr("pavement cut stone", (.90,.90,.88),
                 "district_500/binjiang-70-73_Binjiang-small-grey-street-flags.png",
                 "chongqing_district_concrete_floor_worn_001_nor_gl_2k.jpg",
                 "chongqing_district_concrete_floor_worn_001_rough_2k.png",
                 tint=(.90,.90,.88), ambient=.21, normal_strength=.37)
    shop_glass = material(s, "deep ground floor glass", "podium-glass", (.38,.58,.59), .27)
    sign = s.mapped("enamel fascia", "concrete_wall_006", (.19,.36,.39))
    edit_parent(s, cladding, window, shop_glass)
    walls = s.mesh("COL_Grid09_PodiumWestEnd")
    detail = s.mesh("Grid09_MasonrySoffitAndWindowReveals")
    # Two registered ends constrain the west return; the inner, unphotographed depth is a game fit.
    beam(walls, where, -0.02, END + 0.16, 0.42, -0.65, 8.18, 20.34, cladding)
    beam(detail, where, -0.16, END + 0.23, 0.675, 0.22, 19.98, 20.23, stone)
    beam(detail, where, -0.16, END + 0.24, 0.71, 0.32, 20.23, 20.37, seam)

    # Extend the end wall down the already modelled west flank without moving the tower or basement.
    def side(t, d, h):
        return where(-d, -t, h)

    beam(walls, side, -0.42, 13.8, 0.01, -0.44, 7.44, 20.32, cladding)
    beam(detail, side, -0.72, 13.9, 0.23, -0.46, 20.05, 20.32, stone)
    for h in (10.83, 14.05, 17.46):
        beam(detail, where, 0.10, END - 0.09, 0.45, 0.417, h, h + 0.038, seam)
    # Wide punched window next to the solid end. Slender steel sill, recessed lights and a cast shadow.
    beam(detail, where, END + 0.06, 15.12, 0.72, 0.11, 16.78, 17.58, cladding)
    beam(detail, where, END + 0.06, 15.12, 0.97, 0.45, 17.47, 17.60, stone)
    for u in (END + 0.07, 11.03, 13.76, 15.12):
        beam(detail, where, u - 0.041, u + 0.041, 0.83, 0.55, 17.61, 19.92, iron)
    beam(detail, where, END + 0.06, 15.12, 0.81, 0.65, 19.40, 19.45, iron)
    # The low commercial bay has an actual reveal and a heavy lintel; the street survey shows no public entry in the end wall.
    for u in (END + 0.20, 13.2):
        beam(walls, where, u, u + 0.40, 0.23, -1.45, 8.10, 14.04, cladding)
    beam(detail, where, END + 0.20, 15.22, 0.31, -1.47, 12.73, 13.07, stone)
    # Two dark, recessed glazed bays and their stall fascia. No business name or private doorway is assigned.
    for a, b in ((9.05,12.79),(13.78,15.10)):
        beam(detail,where,a,b,-.005,-.40,12.82,13.23,sign)
        beam(detail,where,a,b,.032,-.18,13.22,13.27,iron)
        beam(detail,where,a,b,-1.276,-1.35,11.84,11.89,iron)
        for fraction in (.08,.48,.92):
            centre=a+fraction*(b-a)
            beam(detail,where,centre-.029,centre+.029,-1.265,-1.35,8.42,12.82,iron)
        centre=(a+b)*.50
        for offset in (-.09,.09):
            beam(detail,where,centre+offset-.017,centre+offset+.017,-1.18,-1.29,9.97,10.42,iron)
    terrain = StreetGround(["COL_Outer500_Surface_07_02", "COL_Outer500_Surface_08_02"])
    flags = s.mesh("COL_Grid09_PodiumShopApron", UVSurface)
    horizontal = lambda u, d: where(u, d, 9).xy
    uv = lambda p: ((p - NW).dot(AXIS) / 1.53, (p - NW).dot(NORMAL) / 1.53)
    for i in range(25):
        a = -0.12 + i * 16.55 / 25
        b = -0.12 + (i + 1) * 16.55 / 25
        ring = [horizontal(a, -1.21), horizontal(b, -1.21), horizontal(b, 2.85), horizontal(a, 2.85)]
        terrain.surface(flags, ring, foot, lambda xy: 0.053, uv)
    # Fan a paved pedestrian approach out of the existing strip serving plot 72.
    # The seam uses exactly the same vertices as the streetward edge of the new apron.
    start_i, end_i = 5, 16
    ks = [-0.12 + i * 16.55 / 25 for i in range(start_i, end_i + 1)]
    near0, near1 = Vector((120.78, -115.78)), Vector((123.34, -114.81))
    for i, (a, b) in enumerate(zip(ks, ks[1:])):
        near_a = near0.lerp(near1, i / (end_i - start_i))
        near_b = near0.lerp(near1, (i + 1) / (end_i - start_i))
        terrain.surface(
            flags, [near_a, near_b, horizontal(b, 2.85), horizontal(a, 2.85)], foot, lambda xy: 0.053, uv
        )
    route = [[120.9, -111.0], [122, -115.0], [124, -119.0], [126, -123.0], [127, -125.0], [126.8, -127.1]]
    s.points["podium09"] = [[120.9, -111.0, 8.70], [127.6, -130.1, 14.1]]
    s.deliver(
        out,
        {
            "registration": {
                "corner_en": list(where(0, 0.71, 20.34).xy),
                "window_end_en": list(where(END, 0.76, 19.93).xy),
                "field_controls_en": [list(C), list(G)],
                "west_up_m_game_fit": 2.65,
            },
            "walk_route_en": route,
            "destination_height_m": 9.125,
            "original_footprint": 704006726,
        },
    )


if __name__ == "__main__":
    build(Path(sys.argv[-1]))
