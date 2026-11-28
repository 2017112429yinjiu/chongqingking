"""Build the household furniture and trim only the crowns entering plot 45.
Blender 4.3.2 --background --factory-startup --python-exit-code 1 --python build_rooms.py -- OUTPUT
"""
import json
from math import cos, exp, pi, radians, sin, sqrt
from pathlib import Path
from random import Random
import re
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
ACCEPT = HERE.parents[1] / 'acceptance'
SCENE = HERE.parents[2]
sys.path[:0] = [str(ACCEPT), str(SCENE / 'shancheng_courts/library_books')]
from build import ASSETS, Region, box, read
from bindings import Volumes
from east.textured_goods import UVSurface

G = ASSETS / 'district_500'
BEDROOMS = {12, 34, 41, 42, 43}  # Live frames in the parent's normal first_shift.
LAYOUT = {p['plot_id']: p for p in read(G / 'layout.json')['plots']}


class Frame:
    def __init__(self, p):
        self.p = p
        self.e, self.n = p['east_north']
        self.z = p['height']
        self.c, self.s = cos(p['bearing']), sin(p['bearing'])
        self.front = -p['depth'] / 2
        self.side = 1 if p['door_u'] < 0 else -1
        self.edge = self.side * (p['width'] / 2 - .27)

    def world(self, u, v, h):
        return (self.e + u*self.c - v*self.s, self.n + u*self.s + v*self.c, self.z + h)

    def local(self, enu):
        d = enu - (self.e, self.n, self.z)
        return np.column_stack((d[:, 0]*self.c + d[:, 1]*self.s,
                                -d[:, 0]*self.s + d[:, 1]*self.c, d[:, 2]))

    def along(self, a):
        return self.edge - self.side * a


def coordinates(obj, transform=None):
    bpy.context.view_layer.update()
    xyz = np.empty(len(obj.data.vertices)*3, dtype=np.float32)
    obj.data.vertices.foreach_get('co', xyz)
    points = xyz.reshape((-1, 3)).astype(float)
    m = np.array(transform if transform is not None else obj.matrix_world)
    return points @ m[:3,:3].T + m[:3,3]


def face_extents(obj, points):
    loops = np.empty(len(obj.data.loops), dtype=np.int32)
    obj.data.loops.foreach_get('vertex_index', loops)
    starts = np.empty(len(obj.data.polygons), dtype=np.int32)
    obj.data.polygons.foreach_get('loop_start', starts)
    corners = points[loops]
    return np.minimum.reduceat(corners, starts), np.maximum.reduceat(corners, starts)


def delete_faces(obj, mask):
    count = int(mask.sum())
    if count:
        mesh = bmesh.new()
        mesh.from_mesh(obj.data)
        mesh.faces.ensure_lookup_table()
        bmesh.ops.delete(mesh, geom=[mesh.faces[int(i)] for i in np.flatnonzero(mask)], context='FACES')
        mesh.to_mesh(obj.data)
        mesh.free()
        obj.data.update()
    return count


def upright_box(x0, x1, v0, v1, z0, z1):
    return np.array([min(x0,x1),v0,z0]), np.array([max(x0,x1),v1,z1])


def replace_furniture(scope, record):
    donors = (
        ('Outer500_Street_furniture', ACCEPT / 'acceptance-east.blend', 'acceptance-east.json'),
        ('COL_Outer500_Building_envelopes', ACCEPT.parent / 'street_groups/zhongxing_arcade10/zhongxing-arcade10.blend', 'zhongxing-arcade10.json'),
    )
    for name, library, plan in donors:
        obj = scope.donor(library, name)
        # Slot names in the donor are stable placeholders. Restore materials currently in play.
        scope.borrowed[name] = read(G / plan)['borrowed_materials'][name]
        world = coordinates(obj)
        remove = np.zeros(len(obj.data.polygons), dtype=bool)
        for plot in sorted(BEDROOMS):
            f = Frame(LAYOUT[plot])
            lo, hi = face_extents(obj, f.local(world))
            v = f.front + .24
            x = f.side * (f.p['width']/2 - 1.03)
            boxes = [upright_box(f.along(1.63), f.along(2.92), v+.07, v+.71, .07, 1.98)]
            if name == 'Outer500_Street_furniture':
                boxes.extend([upright_box(f.along(.17), f.along(1.23), v+.08, v+.46, 1.219, 1.771),
                              upright_box(x-.64, x+.64, f.front+.58, f.front+2.43, .44,.66)])
            mask = np.zeros(len(lo), dtype=bool)
            for low, high in boxes:
                mask |= ((lo >= low-.001) & (hi <= high+.001)).all(axis=1)
            assert mask.any(), (name,plot)
            record[str(plot)][name+'_faces_removed'] = int(mask.sum())
            remove |= mask
        delete_faces(obj, remove)


def soft_cover(mesh, frame, x, v, width, length, base, rise, kind, finish):
    """Shared-vertex shading is welded after UV assignment. Edge curves close against the layer below."""
    nx, ny = (26, 32) if kind == 'quilt' else (22, 18)
    def sample(i, j):
        a, b = 2*i/nx-1, 2*j/ny-1
        taper = 1 - (.07 if kind=='pillow' else .025)*abs(b)**7
        u = a*width*.5*taper
        y = b*length*.5*(1-.047*abs(a)**8)
        crown = max(0,1-abs(a)**3)*max(0,1-abs(b)**3)
        if kind == 'quilt':
            stitch = exp(-((sin(pi*(a+1)*2.65 + .15*b)/.22)**2))
            crease = .010*sin(8*b+3*a)+.006*sin(16*a+5*b)
            h = base + .016 + rise*crown**.40 + crease*crown - .013*stitch*crown
        else:
            h = base + .016 + rise*crown**.60 + .009*sin(13*a+4*b)*crown
        return frame.world(x+u,v+y,h), (u/.43,y/.43)
    grid=[[sample(i,j) for i in range(nx+1)] for j in range(ny+1)]
    for j in range(ny):
        for i in range(nx):
            quad=(grid[j][i],grid[j][i+1],grid[j+1][i+1],grid[j+1][i])
            mesh.face([p for p,uv in quad],finish,[uv for p,uv in quad])
    perimeter=[*grid[0],*[grid[j][-1] for j in range(1,ny+1)],*grid[-1][-2::-1],*[grid[j][0] for j in range(ny-1,0,-1)]]
    for k, (p, _) in enumerate(perimeter):
        q = perimeter[(k+1)%len(perimeter)][0]
        bottom = frame.z + base - .003
        mesh.face([(p[0],p[1],bottom),(q[0],q[1],bottom),q,p],finish,
                  [(k*.08,0),((k+1)*.08,0),((k+1)*.08,.09),(k*.08,.09)])


def fittings(scope, record):
    woodroot='chongqing_district_wood_table_worn_'
    wood=scope.pbr('oiled timber',(.63,.47,.33),woodroot+'diff_2k.jpg',woodroot+'nor_gl_2k.jpg',woodroot+'rough_2k.png',ambient=.16)
    linen='characters/shopkeeper_r18_cotton_jersey_'
    cotton=scope.pbr('cotton pillow ticking',(.92,.90,.83),linen+'diff_1k.jpg',linen+'nor_gl_1k.jpg',linen+'rough_1k.png',tint=(.92,.90,.83),normal_strength=.29)
    fabric='chongqing_district_fabric_pattern_07_'
    quilt=scope.pbr('quilted woven cover',(.57,.73,.80),fabric+'col_1_2k.jpg',fabric+'nor_gl_2k.jpg',fabric+'rough_2k.png',tint=(.68,.81,.86),normal_strength=.32)
    metal=scope.finish('brushed brass pulls',(.43,.27,.11),metal=.72,rough=.38)
    jacket=scope.finish('printed cloth spines',(.88,.83,.73),'district_500/return22_textures/bookcloth.jpg',.16)
    paper=scope.finish('paper signatures',(.92,.86,.74),'district_500/return22_textures/signatures.png',.12)
    for plot in sorted(BEDROOMS):
        f=Frame(LAYOUT[plot])
        x = f.side*(f.p['width']/2-1.03)
        v = f.front
        cloth=scope.mesh(f'PlayerRoom{plot}_Bedding', UVSurface)
        scope.smooth.add(cloth.name)
        soft_cover(cloth,f,x,v+1.505,1.29,1.88,.437,.116,'mattress',cotton)
        soft_cover(cloth,f,x,v+1.20,1.32,1.34,.501,.132,'quilt',quilt)
        soft_cover(cloth,f,x+.025*f.side,v+2.12,.91,.47,.542,.151,'pillow',cotton)
        cabinet=scope.mesh(f'COL_PlayerRoom{plot}_LowStorage')
        detail=scope.mesh(f'PlayerRoom{plot}_Joinery')
        def boards(mesh,a,b,c,d,low,high,mat):
            a,b=sorted((f.along(a),f.along(b)))
            box(mesh,f.world,a,b,v+c,v+d,low,high,mat)
        boards(cabinet,1.64,2.91,.31,.75,.10,.595,wood)
        boards(cabinet,1.62,2.93,.30,.78,.595,.623,wood)
        for a in (1.71,2.83):
            boards(detail,a,a+.04,.39,.69,.035,.101,wood)
        for a in (1.72,2.30):
            boards(detail,a,a+.53,.751,.771,.147,.547,wood)
            boards(detail,a+.20,a+.32,.773,.801,.463,.483,metal)
        # The shelf runs perpendicular to the glazed street wall, over the bed's solid side.
        boards(detail,.014,.304,.58,1.67,1.291,1.327,wood)
        for along in (.64,1.59):
            boards(detail,.02,.055,along,along+.032,1.11,1.292,metal)
            boards(detail,.025,.27,along,along+.032,1.263,1.292,metal)
        def on_shelf(along,depth,height):
            return f.world(f.along(.284-depth),v+.61+along,1.327+height)
        rng=Random(4200+plot)
        books=Volumes(f'PlayerRoom{plot}_BoundBooks',on_shelf,[jacket,paper])
        advance=.03
        for index in range(8):
            width=rng.uniform(.023,.047)
            books.book((advance,.006+rng.uniform(0,.016),0),(width,rng.uniform(.133,.184),rng.uniform(.185,.255)),
                       (plot*3+index*7)%64,slope=radians(5 if index==7 else 0),aged=index%3==0)
            advance+=width+.004
        books.book((.54,.012,0),(.038,.159,.234),(plot+21)%64,mode='display',yaw=.08)
        books.save()
        scope.attached_art.append(bpy.data.objects[books.name])
        record[str(plot)].update(books=books.count, window_sill_m=min(w['sill'] for w in f.p['street_windows']),
                                 cabinet_top_m=.623, shelf_front_clearance_m=.58-.116)


def clear_washroom(scope, record):
    """Use original outdoor roots and registration, cull only cards/branches touching the home envelope."""
    frame = Frame(LAYOUT[45])
    pad = .14
    low = np.array([-frame.p['width']/2-pad, frame.front-pad, -.24])
    high = np.array([frame.p['width']/2+pad, -frame.front+pad, frame.p['roof']-frame.z+.20])
    high[2] = max(high[2], 3.08)
    scope.retired.extend(['Review46_PublicShadeTree_2','Review46_PublicShadeTree_2Leaves'])
    rows = read(G/'liangtingzi-45-46.json')['trees'] + read(G/'acceptance-north.json')['trees']
    for row in rows:
        if row['name'] == 'Review46_PublicShadeTree_2':
            record[row['name']] = {'root_plot_local':frame.local(np.array([row['enu']]))[0].tolist(),
                                   'retired_with_leaves':True}
            continue
        tree = scope.donor(SCENE/'district_500/outer_district.blend',row['donor'])
        tree.name = row['name']
        bpy.context.view_layer.update()
        transform=Matrix.Translation(Vector(row['enu'])) @ Matrix.Rotation(row['yaw'],4,'Z') @ tree.matrix_world.to_3x3().to_4x4() @ Matrix.Scale(row['scale'],4)
        def overlaps():
            lo,hi=face_extents(tree,frame.local(coordinates(tree,transform)))
            return ((hi>=low)&(lo<=high)).all(axis=1)
        cut=delete_faces(tree,overlaps())
        assert not overlaps().any(), row['name']
        record[row['name']]={'root_enu':row['enu'],'faces_pruned':cut,'remaining_overlapping_face_boxes':0,
                             'margin_m':pad}
        if cut:
            scope.borrowed[tree.name]={mat.name:re.sub(r'\.\d{3}$','',mat.name) for mat in tree.data.materials}
        else:
            scope.replacement.remove(tree)
            bpy.data.objects.remove(tree,do_unlink=True)


if __name__ == '__main__':
    dest=Path(sys.argv[sys.argv.index('--')+1]).resolve()
    dest.mkdir(parents=True,exist_ok=True)
    source=Region('player-rooms')
    results={str(i):{} for i in sorted(BEDROOMS)}
    replace_furniture(source,results)
    fittings(source,results)
    clear_washroom(source,results)
    source.save(dest)
    (dest/'measured.json').write_text(json.dumps(results,indent=2)+'\n')
