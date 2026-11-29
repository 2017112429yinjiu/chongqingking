"""Build the same-level short continuation against the actual receiving road and signed terrain."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import sys
import warnings
import numpy as np
from shapely.geometry import LineString, Point
from shapely.ops import unary_union

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'east_road_seam'))
from formation import Terrain, RoadMeshes, hermite, smooth
from prepare import clipped_tiles
from source_mesh import Glb
from kerbstones import terminal_profiles, coping_row, link, end_cap

ASSETS=HERE.parents[3]/'project/chongqing_godot_v05/assets'
ROAD='COL_Residential734_Road'
MOUTH='COL_Residential734_Mouth'
WALK='COL_Residential734_Flags'
KERB='COL_Residential734_Kerb'
BANK='COL_Residential734_Bank'

def roadbed(terrain, control, core):
    raw=np.asarray(control['old_road_ends_enu'])
    signed_flags=np.asarray(control['old_footway_edges_enu'])
    centre=raw.mean(axis=0)
    old_span=raw[1,:2]-raw[0,:2]
    half=np.linalg.norm(old_span)/2
    old_left=old_span/(2*half)
    kerb_controls=terminal_profiles(core,centre,old_left)
    path=LineString([centre[:2],*control['mapped_outer_path_en'][1:]])
    length=path.length
    def frame(s):
        p=np.asarray(path.interpolate(s).coords[0])
        a=np.asarray(path.interpolate(max(0.,s-.50)).coords[0])
        b=np.asarray(path.interpolate(min(length,s+.50)).coords[0])
        d=(b-a)/np.linalg.norm(b-a)
        return p,d,np.array([-d[1],d[0]])
    vertices=np.unique(next(core.surfaces('COL_Road_734116595_0_asphalt'))[1].round(6),axis=0)
    local=vertices[(vertices[:,0]>96.) & (np.abs(vertices[:,1]-centre[1])<7.)]
    heights=sorted(set(local[:,2]))
    neighbour=local[local[:,2]==next(h for h in heights if h>centre[2]+.05)]
    assert len(neighbour)==2
    slope=(centre[2]-neighbour[0,2])/np.linalg.norm(centre[:2]-neighbour.mean(axis=0)[:2])
    assert -.13<slope<-.08
    target=terrain.at(*path.coords[-1])
    terminal_slope=(target-terrain.at(*frame(length-1.0)[0]))
    joint=path.project(Point(control['mapped_outer_path_en'][1]))
    end_c,end_d,end_left=frame(length)
    end_breaks=terrain.breaks(end_c-end_left*half,end_c+end_left*half)
    fractions=sorted(set([0.,.2,.4,.5,.6,.8,1.,*end_breaks]))
    mesh=RoadMeshes(terrain)
    stations=sorted(set([0.,length,joint,length-1.60,*np.arange(.25,length,.25)]))
    sections=[];footway_guides={-1:[],1:[]}
    last_coping={}
    last=None
    for s in stations:
        c,d,left=frame(s)
        join=smooth(s/2.)
        c=c*(join)+((centre[:2]+d*s)*(1.-join))
        left=left*join+old_left*(1.-join)
        blend=smooth((s-length+7.)/5.2)
        base=hermite(s/length,centre[2],target,slope,terminal_slope,length)
        def point_at(offset):
            en=c+left*offset
            crown=-.015*abs(offset)*smooth(s/3.)
            z=(base+crown)*(1.-blend)+terrain.at(*en)*blend
            return np.array([*en,z])
        row=[point_at((2*f-1)*half) for f in fractions]
        if s==0:
            row=[raw[0]*(1-f)+raw[1]*f for f in fractions]
        access=1.-smooth((abs(s-joint)-1.15)/1.45)
        end=smooth((s-length+4.0)/3.7)
        edges={}
        for side in (-1,1):
            surface=row[0] if side==-1 else row[-1]
            rim=surface.copy()
            height=((.10-.018*smooth(s/3.))*(1.-access)+.008*access)*(1.-end)
            rim[2]+=height
            wi=1.15-.22*smooth(s/4.)
            foot=point_at(side*(half+wi))
            foot[2]=rim[2]+.012*wi*(1.-end)
            if end>0:foot[2]=foot[2]*(1.-end)+terrain.at(*foot[:2])*end
            if s==0:
                foot=signed_flags[0 if side==-1 else -1].copy()
                rim=signed_flags[1 if side==-1 else -2].copy()
            margin=(1.12+access*.92)*smooth(s/1.8)*(1.-end)
            outer=foot.copy();outer[:2]+=side*left*margin
            outer[2]=terrain.at(*outer[:2])
            edges[side]=(surface,rim,foot,outer)
            footway_guides[side].append(((rim+foot)/2).round(5).tolist())
            cap=coping_row(kerb_controls[side],(c,left),side,s,length,half,rim[2]-surface[2],access,surface)
            if side in last_coping:link(mesh,last_coping[side],cap)
            else:
                inside=[pt-np.r_[d*.034,slope*.034+.003] for pt in cap]
                link(mesh,inside,cap)
                end_cap(mesh,inside,inside[0]-np.r_[d,0.])
            if s==length:end_cap(mesh,cap,cap[0]+np.r_[d,0.])
            last_coping[side]=cap
        if last:
            p_row,p_edges,prev_s=last
            part=MOUTH if prev_s>=length-1.60001 else ROAD
            for i in range(len(fractions)-1):
                mesh.strip(part,'CoreAsphalt',p_row[i:i+2],row[i:i+2])
            for side in (-1,1):
                a,b,t,g=p_edges[side];aa,bb,tt,gg=edges[side]
                mesh.wall(KERB,'Kerb',[a,aa,bb,b],a+(a-t))
                mesh.strip(WALK,'Footway',[b,t],[bb,tt])
                mesh.side(t,tt,g,gg,BANK)
        if not last:
            for i in range(len(fractions)-1):
                mesh.join_lip(ROAD,row[i:i+2],row[i:i+2],d)
        last=row,edges,s
        sections.append({'s':s,'axis_enu':row[fractions.index(.5)].round(6).tolist(),'edges_enu':[row[0].round(6).tolist(),row[-1].round(6).tolist()]})
    # A shallow overlap under the receiving terrain closes any per-mesh import rounding.
    # Keep its strip out of the terrain cut so the actual mapped host remains the running surface.
    footprint=unary_union(mesh.surface+mesh.outer)
    for a,b in zip(last[0],last[0][1:]):
        tip=[]
        for v in [a,b]:
            xy=v[:2]+end_d*.035
            tip.append(np.array([*xy,terrain.at(*xy)-.004]))
        mesh.strip(MOUTH,'CoreAsphalt',[a,b],tip)
    lane=LineString(control['ways']['734116598']['en'])
    crossing=lane.project(Point(control['mapped_outer_path_en'][1]))
    public_walk=[]
    for offset in (-7.0,-5.4,-3.4,-1.7,0.,1.7,3.4,5.4,7.0):
        point=lane.interpolate(crossing+offset)
        public_walk.append([point.x,point.y,terrain.at(point.x,point.y)])
    return mesh,footprint,{'public_crossing':public_walk,'original_curb_end_distance_and_height_m':kerb_controls,'path_en':list(path.coords),'length_m':length,'half_width_m':half,'original_entry_grade':slope,'in_game_terminal_grade':terminal_slope,
        'in_game_terminal_up':target,'mapped_footpath_station_m':joint,'centres_and_edges':sections,'footway_stations':footway_guides}

def main(parent_geometry,output):
    warnings.filterwarnings('ignore',message='Arrays of 2-dimensional vectors')
    terrain=Terrain(json.loads(parent_geometry.read_bytes()))
    control=json.loads((HERE/'controls.json').read_bytes())
    assets=ASSETS/'district_500'
    mesh,corridor,profile=roadbed(terrain,control,Glb(ASSETS/'chongqing_district.glb'))
    previous=Glb(assets/'east-road-seam-09b.glb')
    base=Glb(assets/'outer_district.glb')
    prior=set(json.loads((assets/'east-road-seam-09b.json').read_bytes())['replacement_meshes'])
    local=clipped_tiles(corridor,mesh,previous,planes=[],only_tiles=prior)
    original=clipped_tiles(corridor,mesh,base,planes=[],only_tiles=set(base.nodes)-prior)
    assert not set(local).intersection(original)
    replaced={**local,**original}
    assert replaced and corridor.bounds[2]<125. and corridor.bounds[3]<2.
    output.mkdir(parents=True,exist_ok=True)
    with gzip.open(output/'formation.json.gz','wt',encoding='utf-8',compresslevel=3) as stream:
        json.dump(mesh.parts,stream,separators=(',',':'))
    info={'geometry_sha256':hashlib.sha256(parent_geometry.read_bytes()).hexdigest(),'bounds_en':corridor.bounds,'plan_area_m2':corridor.area,
          'replacements':replaced,'previous_layer_tiles':sorted(local),'original_tiles':sorted(original),'profile':profile}
    (output/'formation-report.json').write_text(json.dumps(info,indent=1)+'\n')
    print('residential wearing face',profile['length_m'],profile['original_entry_grade'],'cut',corridor.area,sorted(replaced))
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('parent_geometry',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    main(args.parent_geometry,args.output)
