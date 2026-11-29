"""Rebuild the two garden-side paths on the measured surface beside the western houses."""
from pathlib import Path
import json
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / 'rooms'), str(HERE.parent / 'north_lane')]
from build_rooms import Region, SCENE, UVSurface, coordinates
from connect_yards import orient


def build(output):
    stage = Region('western-garden-verge')
    lines = json.loads((HERE.parents[1] / 'street_groups/western_public_30_31_33_49/field.json').read_text())['public_lines']
    for leg in ('30-garden', '31-garden'):
        stage.retired.extend(['COL_Western' + leg + '_OutdoorStoneFlags', 'Western' + leg + '_SteppedMargins'])

    # Both original paths met at the same survey point. One uninterrupted bed eliminates
    # the overlapping lip at that joint. Public approaches on the other side of the hill are separate.
    chain = np.array(lines['31-garden'][::-1] + lines['30-garden'][1:])
    delta = np.diff(chain, axis=0)
    lengths = np.linalg.norm(delta, axis=1)
    at = np.r_[0., lengths.cumsum()]
    unit = delta / lengths[:, None]
    normals = np.c_[-unit[:, 1], unit[:, 0]]
    half = normals[:-1] + normals[1:]
    half /= np.einsum('ij,ij->i', half, normals[1:])[:, None]
    left = np.vstack((normals[0], half, normals[-1]))

    with bpy.data.libraries.load(str(SCENE / 'district_500/outer_district.blend')) as (_, source):
        source.objects = ['COL_Outer500_Surface_00_06', 'COL_Outer500_Surface_00_07', 'COL_Outer500_Frame_30']
    meshes = []
    for obj in source.objects:
        bpy.context.collection.objects.link(obj)
        meshes.append(BVHTree.FromPolygons(coordinates(obj).tolist(), [f.vertices[:] for f in obj.data.polygons]))
    def ground(en):
        found = [tree.ray_cast(Vector((*en, 65.)), Vector((0, 0, -1)), 80.)[0] for tree in meshes[:2]]
        return max(hit.z for hit in found if hit is not None)
    def en_at(s, v):
        i = int(np.clip(np.searchsorted(at, s, 'right') - 1, 0, len(lengths) - 1))
        f = (s - at[i]) / lengths[i]
        return chain[i] + f * delta[i] + v * ((1-f) * left[i] + f * left[i+1])
    def point(s, v, depth=0.):
        en = en_at(s, v)
        # The floor of the existing neighbour overlaps the very last flag.
        # Only support on the same level can supply the toe of this public path.
        h = ground(en)
        if s > at[-1] - 3.6:
            h = max(h, min(30.103, 30.103 - .08 * max(0., at[-1]-s)))
        crown = .012 + .014 * max(0., 1. - (abs(v)/1.4)**2)
        return (*en, h + crown + depth)
    def mapped(label, source, tint):
        root = 'chongqing_district_' + source
        return stage.pbr(label, tint, root+'_diff_2k.jpg', root+'_nor_gl_2k.jpg',
                         root+'_rough_2k.png', tint=tint, ambient=.13)
    bed = mapped('worn mineral bed', 'concrete_floor_worn_001', (.61,.60,.57))
    flags = stage.pbr('walked grey and brown flags', (.84,.84,.82),
        'district_500/acceptance_textures/west-garden-flag-albedo.jpg',
        'chongqing_district_stone_floor_nor_gl_2k.jpg', 'chongqing_district_stone_floor_rough_2k.png',
        tint=(.84,.84,.82), ambient=.13)
    sill = mapped('dressed stone gutter', 'concrete_wall_006', (.70,.71,.68))
    iron = stage.pbr('weathered iron gully', (.27,.27,.25),
        'district_500/acceptance_textures/repair-workshop-steel-albedo.jpg',
        'chongqing_district_rusty_painted_metal_nor_gl_2k.jpg',
        'chongqing_district_rusty_painted_metal_rough_2k.png', tint=(.39,.41,.41), ambient=.12)
    fill = stage.mesh('COL_Player14_ContinuousGardenPaving', UVSurface)
    details = stage.mesh('Player14_FlagJointsGutterAndGrates', UVSurface)
    def top(mesh, corners, finish, up, shift=0.):
        orient(mesh, [point(s,v,up) for s,v in corners], finish,
               [(s/1.65 + shift,v/1.65) for s,v in corners], (0.,0.,1.))
    def rect(mesh,s,t,a,b,finish,h=0.,offset=0.):
        top(mesh, [(s,a),(t,a),(t,b),(s,b)], finish, h, offset)
    half_width=1.4
    knots=np.unique(np.r_[np.arange(0.,at[-1],.32),at])
    for s,t in zip(knots, knots[1:]):
        for v,w in zip([-half_width,-.72,0.,.72],[-.72,0.,.72,half_width]):
            rect(fill,s,t,v,w,bed)
        for side in (-1.,1.):
            v=side*half_width
            a,b=point(s,v),point(t,v)
            points=[(*a[:2],ground(a[:2])-.08),(*b[:2],ground(b[:2])-.08),b,a]
            outward=side * (en_at(s,.1) - en_at(s,0.))
            orient(fill,points,bed,[(s,0),(t,0),(t,.13),(s,.13)],(*outward,0))
    # Wide, gently cross-falling stone courses cover the former elevated bands.
    # The narrow rain channel is flush on the downhill side with three slotted gully tops.
    rng=np.random.default_rng(14)
    for row,(v,w) in enumerate([(-1.38,-1.14),(-1.14,-.66),(-.66,-.15),(-.15,.34),(.34,.85),(.85,1.37)]):
        joints=[0.]
        while joints[-1]<at[-1]:
            joints.append(min(at[-1],joints[-1]+rng.uniform(.64,1.12)))
        for slab,(s,t) in enumerate(zip(joints,joints[1:])):
            if t-s<.035:continue
            # Split across bends without a second artificial mortar seam.
            div=np.unique(np.r_[s+.005,at[(at>s+.005)&(at<t-.005)],t-.005])
            for a,b in zip(div,div[1:]):
                rect(details,a,b,v+.004,w-.004,sill if row==0 else flags,.006,
                     (slab*.37+row*.83)%3.6)
    for center in (2.4,at[-1]*.5,at[-1]-3.1):
        rect(details,center-.20,center+.20,-1.365,-1.155,iron,.012)
        for ds in np.arange(-.16,.18,.054):
            rect(details,center+ds,center+ds+.019,-1.34,-1.18,sill,.015)
    stage.save(output)
    sections = []
    for s in np.linspace(.05,at[-1]-.05,51):
        for offset in [-1.35,0.,1.35]:
            pt=point(s,offset)
            sections.append({'enu':pt,'ground':ground(pt[:2]),'offset':offset})
    routes={}
    for key in ('30-garden','31-garden'):
        routes[key]=[[*en, float(ground(en)+.038)] for en in lines[key]]
    (output/'garden-route.json').write_text(json.dumps({'routes':routes,'sections':sections,'width_m':2.8},indent=1)+'\n')


if __name__ == '__main__':
    destination=Path(sys.argv[sys.argv.index('--')+1]).resolve()
    destination.mkdir(exist_ok=True,parents=True)
    build(destination)
