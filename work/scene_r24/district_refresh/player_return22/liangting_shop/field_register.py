"""Register the public side of Liangtingzi. The source photos stay outside the project."""
from pathlib import Path
from hashlib import sha256
from math import radians, tan
import json, sys
import numpy as np

HERE=Path(__file__).resolve().parent
N=HERE.parent
ORIGIN=np.array([105.56,164.43])
AXIS=np.array([3.29,1.62])
AXIS/=np.linalg.norm(AXIS)
INWARD=np.array([-AXIS[1],AXIS[0]])
LEVEL=36.355399
FIELDS={
    '43-front-street-eye':('09029200121906291519265961L',329),
    '43-west-street-eye':('09029200121906291519229851L',287),
    '43-east-street-eye':('09029200121906291519293591L',22)}
def camera(view):
    eye=np.array(view['eye_enu'])
    direction=np.array(view['target_enu'])-eye
    direction/=np.linalg.norm(direction)
    right=np.cross(direction,[0,0,1]);right/=np.linalg.norm(right)
    return eye,direction,right,np.cross(right,direction)
def ray(view,pixel):
    eye,fw,right,up=camera(view)
    w,h=view['resolution'];f=h/2/tan(radians(view['fov_deg']/2))
    return eye,fw+right*((pixel[0]-w/2)/f)+up*((h/2-pixel[1])/f)
def project(view,enu):
    eye,fw,right,up=camera(view)
    w,h=view['resolution'];f=h/2/tan(radians(view['fov_deg']/2))
    d=np.asarray(enu)-eye
    return [.5+float(d@right/(d@fw)*f)/w,.5-float(d@up/(d@fw)*f)/h]
def triangulate(views,front,side):
    o,d=ray(views['43-front-street-eye'],front);s,e=ray(views['43-west-street-eye'],side)
    t,k=np.linalg.solve(np.column_stack((d[:2],-e[:2])),s[:2]-o[:2])
    a=o+t*d;b=s+k*e
    delta=a[:2]-ORIGIN
    return {'source_pixels':[front,side],'en':a[:2].tolist(),'along_inward_m':[float(delta@AXIS),float(delta@INWARD)],
            'height_from_each_model_eye_m':[float(a[2]),float(b[2])]}
def generate(parent_guide, parent_sections, output):
    guide=json.loads(parent_guide.read_bytes())
    views={v['id']:v for v in guide['views']}
    obs={'date':'2019-06-29','station_order_west_to_east':['43-east-street-eye','43-front-street-eye','43-west-street-eye'],
         'public_shop':'地块43南街；玩家原返图22，所在25格总览的第24格。','source_rights':'原照片仅作观察。仓储保留链接、手选像素、定位和游戏原生帧。','panoramas':{}}
    for key,(pano,heading) in FIELDS.items():
        v=views[key]
        obs['panoramas'][key]={'id':pano,'heading':heading,'fov_y':70,'pixels':[800,500],
           'link':f'https://mapsv0.bdimg.com/?qt=pr3d&panoid={pano}&heading={heading}&pitch=0&fovy=70&width=800&height=500','eye_enu':v['eye_enu']}
    obs['right_wall_correspondence']={name:triangulate(views,a,b) for name,a,b in [
        ('small_blue_plaque_centre',[632,292],[324,312]),('noticeboard_upper_left',[692,244],[342,287]),
        ('noticeboard_lower_left',[697,315],[344,328]),('pier_at_right_of_gate',[541,235],[297,279])]}
    obs['limits']='同日同一侧街墙的牌心、相邻大牌左两角与门右墩给出平面控制。两台游戏眼复算的高度不完全相合，详见两眼独立值。店内、私门及住宅内装均无现场测绘。'
    obs['sign_ends_en']=[ORIGIN.tolist(),[108.85,166.05]]
    obs['sign_control_leave_one_out_m_approx']=1.2
    obs['player_original']='../evidence/windows/22.png'
    obs['player_original_sha256']=sha256((N/'evidence/windows/22.png').read_bytes()).hexdigest()
    matches=json.loads(parent_sections.read_bytes())['banner_rays']
    for v in views.values():
        labels=['sample_%02d'%k for k in range(len(v['pixels']))]
        for row in matches:
            p=project(v,row['target_enu'])
            if all(0<=x<1 for x in p):
                v['pixels'].append(p);labels.append('sign_%.2f_%.2f'%(row['fraction'],row['height_fraction']))
        if v['id']=='43-front-street-eye':
            for x,y in [(654,365),(678,344),(701,337),(733,355),(757,336),(728,388),(610,386),(405,358),(320,267)]:
                v['pixels'].append([x/800,y/500]);labels.append('apron_%d_%d'%(x,y))
        v['pixel_labels']=labels
    obs['windows_original_file_dimensions']=[2560,1392]
    obs['registered_comparison_size']=list(views['22-south-shop']['resolution'])
    obs['windows_camera_fit']='../registration/public-02-22.json'
    output.mkdir(parents=True,exist_ok=True)
    (output/'stations.json').write_text(json.dumps(guide,ensure_ascii=False,indent=1)+'\n')
    (output/'field.json').write_text(json.dumps(obs,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':
    generate(*(Path(p) for p in sys.argv[1:]))
