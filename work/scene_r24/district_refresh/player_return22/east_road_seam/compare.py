"""Compare independently acquired first-shift profiles and wheel traces (E, N, Up in metres)."""
import argparse
import json
from pathlib import Path

ASPHALT = {'COL_Road_1189963547_0_asphalt', 'COL_Road_1189963552_0_asphalt',
           'COL_NanquGrade_EastApproachingBranch', 'COL_EastSeam_Nanqu', 'COL_EastSeam_Jiefang',
           'COL_EastSeam_ZhongxingNorth', 'COL_EastSeam_ZhongxingSouth'}
DECK = {'COL_Road_59146775_1_asphalt', 'COL_R24_LinkDeck_R24_link_asphalt'}
EARTH = ('COL_Terrain_200m', 'COL_Outer500_Surface')
CUTS = {'-51.786': 'Zhongxing north', '-85.349': 'Zhongxing south', '-91.127': 'Nanqu'}

def load(folder, name):
    return json.loads((folder / name).read_bytes())

def ground(layers):
    return next(([round(z,5), owner] for z,owner,normal in layers
                 if normal > .45 and (owner in ASPHALT or owner.startswith(EARTH))), None)

def sections(data):
    results = {}
    for north, name in CUTS.items():
        line = {e: ground(hits) for e, _, hits in data['sections'][north]}
        near = [line[e] for e in sorted(line) if 99. <= e <= 101.]
        points = {str(e): line[e] for e in (99.875,100.,100.125)}
        results[name] = {'north': float(north), 'e_range': [min(line),max(line)], 'points': len(line),
                         'centre_enu_height_and_owner': points, 'all_17_near_points_asphalt': all(v and v[1] in ASPHALT for v in near),
                         'cross_step_025m_abs_m': round(abs(near[9][0]-near[7][0]),5) if near[9] and near[7] else None,
                         'max_0125m_step_e99_to_101_m': max((round(abs(l[0]-r[0]),5) for l,r in zip(near,near[1:]) if l and r),default=None)}
    return results

def rides(data):
    result = {}
    for route, pair in data['runs'].items():
        result[route] = {}
        for direction, leg in pair.items():
            keys = ('pass','reached','targets','distance_m','airborne_frames','ticks','either_wheel_off_named_road_ticks','wheel_owners')
            val = {k:leg.get(k) for k in keys}
            val['front_back_e100_crossings'] = [len(leg.get('wheel_crossings_e100',{}).get(key,[])) for key in ('front','rear')]
            result[route][direction] = val
    return result

def map_centres(data):
    result = {}
    for wid, rows in data['map'].items():
        vals = []
        for row in rows:
            e, n, layers = row[2]
            if wid == '59146775':
                hit = next(([round(z,5),owner] for z,owner,ny in layers if owner in DECK and ny>.5), None)
            else:
                if e<99.8 or (wid=='1189963552' and (e>146.5 or n>0)): continue
                hit = ground(layers)
            vals.append([e,n,hit])
        result[wid] = vals
    return result

def run(parent, candidate, old_rides, new_rides):
    before, after = [load(folder,'ground.json') for folder in (parent,candidate)]
    bmap, amap = map_centres(before), map_centres(after)
    bridge = '59146775'
    assert [(e,n) for e,n,v in bmap[bridge]] == [(e,n) for e,n,v in amap[bridge]]
    bridged = [(x[2],y[2]) for x,y in zip(bmap[bridge],amap[bridge]) if x[2] or y[2]]
    # Include the original underside and lateral offsets even when no bridge exists at an offset.
    upper_owners=DECK|{'COL_R24_FlyoverBox_R24_link_concrete'}
    upper_columns=[]
    for left,right in zip(before['map'][bridge],after['map'][bridge]):
        for a,b in zip(left,right):
            assert a[:2]==b[:2]
            upper_columns.append(([v for v in a[2] if v[1] in upper_owners],[v for v in b[2] if v[1] in upper_owners]))
    matrix = {}
    for folder in (parent,candidate):
        matrix[folder.name] = [{'uv':r['uv'],'first_visible':r['visible'][0]['owner'] if r['visible'] else None,
                                'first_visible_m':r['visible'][0]['m'] if r['visible'] else None,
                                'physical':r['physical'].get('owner')} for r in load(folder,'09b-rays.json')]
    runs = [rides(load(f,'wheel-rides.json')) for f in (old_rides,new_rides)]
    return {'engine': after['engine'], 'scene':after['scene'], 'sections_m':{'old':sections(before),'new':sections(after)},
            'profile_spacing_m':.125, 'transverse_cuts':{e:len(v) for e,v in after['mouths'].items()},
            'map_centre_road_ownership':{wid:{'count':len(vals),'before':sum(bool(v) and v[1] in ASPHALT for _,_,v in bmap[wid]),
                                               'after':sum(bool(v) and v[1] in ASPHALT for _,_,v in vals),
                                               'unmet':[[round(e,3),round(n,3),v] for e,n,v in vals if not v or v[1] not in ASPHALT]}
                                          for wid,vals in amap.items() if wid!=bridge},
            'original_upper_carriageway':{'all_lateral_columns':len(upper_columns),'columns_hitting_deck_or_soffit':sum(bool(a) for a,b in upper_columns),'exact_hits_including_normals':sum(a==b for a,b in upper_columns),'stations_with_deck':len(bridged),'surveyed':len(amap[bridge]),
                    'identical_up_and_owner':sum(a==b for a,b in bridged), 'all_layer_controls_identical':all(a==b for a,b in bridged)},
            'wheels':{'parent':runs[0],'candidate':runs[1]}, '09b_eye_pixels':matrix}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('parent','candidate','old_rides','new_rides','output'): parser.add_argument(name,type=Path)
    args = parser.parse_args()
    output = run(args.parent,args.candidate,args.old_rides,args.new_rides)
    args.output.write_text(json.dumps(output,indent=1)+'\n')
