"""Build only the Liangtingzi shop's public frontage, its game rear stair and the adjoining sidewalk."""
import json,sys
from pathlib import Path
import numpy as np
import bpy
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from site_frame import ASSETS, Frame, Shop, materials, read, subtract_faces
from frontage import ground_floor,upper_floors
from public_grade import public_grade
from side_stair import build as stairs
from public_lane import lane,greenery

def build(folder):
    folder.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=Shop();m=materials(s)
    apron=public_grade(s)
    # The last envelope installed on this candidate is the published public-fronts source.
    # Only the old foundation blocking the registered public brick line and the deep shop recess is clipped.
    env='COL_Outer500_Building_envelopes'
    part=s.donor(HERE.parent/'public-fronts.blend',env);bpy.context.view_layer.update()
    s.borrowed[env]=read(ASSETS/'district_500/return22-fronts.json')['borrowed_materials'][env]
    top_before=[tuple(tuple(part.data.vertices[k].co) for k in f.vertices) for f in part.data.polygons if f.normal.z>.9]
    cuts=[]
    for low,high in [([-.095,-.85,-.25],[3.48,2.48,2.47]),([3.48,-2.18,-.39],[10.36,.88,4.695])]:
        removed=subtract_faces(part,Frame(),np.array(low),np.array(high))
        cuts.append({'local_bounds':[low,high],'faces':removed})
    top_after=[tuple(tuple(part.data.vertices[k].co) for k in f.vertices) for f in part.data.polygons if f.normal.z>.9]
    assert top_before==top_after and cuts[1]['faces']
    s.retired=['COL_Player43_StairLandingBearings','Review43_TreadNosesAndMidLandingJoints',
               'Review43_SouthRecessedBrickFrontage','Player43_JoinedMosaicStreetElevation',
               'Player43_RecessedCasementsAndGuards','COL_Player43_ArcadeLoadBearingReturns',
               'Player43_LaneAndShopThreshold','Review43_SouthStepsAndBrickPublicEdge']
    ground_floor(s,m);upper_floors(s,m);rear=stairs(s,m)
    pits=lane(s,m);greenery(s,m,pits)
    s.save(folder)
    name='acceptance-liangting-shop'
    path=folder/(name+'.json');plan=read(path)
    for key in ['COL_Liangtingzi_RearStair_43','Review43_RegisteredGreenFascia']:
        plan['new_meshes'].remove(key);plan['replacement_meshes'].append(key)
    plan['rear_stair']=rear
    plan['player_points']={'liangting-shop':[[105.06,162.10,35.975],[107.20,165.20,38.37]]}
    path.write_text(json.dumps(plan,ensure_ascii=False,indent=1)+'\n')
    for ext in ('.blend','.glb','.json'):(folder/(name+ext)).replace(folder/('liangting-shop'+ext))
    (folder/'cut.json').write_text(json.dumps({'parent':'public-fronts.blend','target':env,'floor_faces_untouched':len(top_before),
        'cuts':cuts,'street_apron':apron,'old_private_walk':read(ASSETS/'district_500/matix_streets.json')['rear_stair'],'installed':rear},indent=1)+'\n')
if __name__=='__main__':build(Path(sys.argv[sys.argv.index('--')+1]).resolve())
