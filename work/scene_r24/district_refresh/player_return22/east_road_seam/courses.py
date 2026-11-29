"""Write closed-course forward/reverse QA stations on the original mapped lines."""
from pathlib import Path
import sys,json
import numpy as np
from shapely.geometry import Point, LineString
from shapely.ops import substring

HERE=Path(__file__).resolve().parent
def build(parent):
    source=json.loads((HERE/'map.json').read_bytes())['ways']
    observed=json.loads((parent/'ground.json').read_bytes())['map']
    def sub(way,a,b):
        line=LineString(source[way]['within_district'])
        return list(substring(line,line.project(Point(a)),line.project(Point(b))).coords)
    node=source['1189963552']['points_en'][0]
    specs=[
      ('nanqu-across-100','1189963547',sub('1189963547',(85,-88.5),node)+sub('49182416',node,(140,-102))[1:],True),
      ('zhongxing-south-across-100','1189963552',sub('1189963552',(94,-76),node)+sub('49182416',node,(139,-102))[1:],True),
      ('zhongxing-north-across-100','1189963552',sub('1189963552',(93.5,-59),(146,-16)),True),
      ('jiefang-to-east-edge','49182416',sub('1189963547',(109,-93),node)+sub('49182416',node,(247,-133))[1:],False),
      ('existing-upper-bridge','59146775',sub('59146775',(82,-75),(137,-33)),True)]
    obs={k:[row[2] for row in rows] for k,rows in observed.items()}
    measures={}
    for name,wid,path,crossing in specs:
        line=LineString(path);stations=sorted(set([*np.arange(0,line.length,2.6),line.length,*[line.project(Point(p)) for p in path]]))
        points=[]
        for s in stations:
            p=line.interpolate(s)
            if points and np.linalg.norm(np.asarray(points[-1][:2])-[p.x,p.y])<.25 and s!=line.length:continue
            possibilities=obs[wid] if wid=='59146775' else [*obs['1189963552'],*obs['1189963547'],*obs['49182416']]
            e,n,layers=min(possibilities,key=lambda a:(p.x-a[0])**2+(p.y-a[1])**2)
            if wid=='59146775': heights=[v[0] for v in layers if v[1] in ['COL_Road_59146775_1_asphalt','COL_R24_LinkDeck_R24_link_asphalt'] and v[2]>.5]
            else:heights=[v[0] for v in layers if v[2]>.5 and (v[1].startswith(('COL_Outer500_Surface','COL_Terrain_200m','COL_NanquGrade_EastApproachingBranch')) or v[1] in ['COL_Road_1189963552_0_asphalt','COL_Road_1189963547_0_asphalt'])]
            assert heights,(name,e,n,layers)
            points.append([round(p.x,5),round(p.y,5),round(max(heights),5)])
        measures[name]={'road':wid,'points':points,'cross_e100':crossing,'map_length_m':line.length}
    return measures
def margin_courses(courses):
    # Separate closed-course wheel tests near the inner road edges and both flanks at the old north tie.
    specs=[('nanqu-inner','nanqu-across-100',90.,109.,1.15,True),
           ('zhongxing-south-inner','zhongxing-south-across-100',94.,108.,-1.1,True),
           ('zhongxing-north-inner','zhongxing-north-across-100',96.,113.,1.25,True),
           ('north-tie-uphill-side','zhongxing-north-across-100',124.,145.,1.55,False),
           ('north-tie-downhill-side','zhongxing-north-across-100',124.,145.,-1.55,False)]
    result={}
    for name,key,start,stop,offset,crosses in specs:
        reference=np.asarray(courses[key]['points'])
        selection=np.flatnonzero((reference[:,0]>=start)&(reference[:,0]<=stop))
        points=[]
        for i in selection:
            d=reference[min(i+1,len(reference)-1),:2]-reference[max(i-1,0),:2]
            side=np.array([-d[1],d[0]])/np.linalg.norm(d)
            # Follow the narrowing inner margins of the two merging one-way branches.
            lateral=offset
            if name in ('nanqu-inner','zhongxing-south-inner'):
                blend=np.clip((reference[i,0]-100.)/3.5,0.,1.)
                lateral=offset*(1.-.70*blend)
            points.append([*np.round(reference[i,:2]+lateral*side,5),reference[i,2]])
        assert len(points)>3
        result[name]={'road':courses[key]['road'],'points':points,
                      'lateral_offset_m':offset,'cross_e100':crosses}
    return result

if __name__=='__main__':
    routes=build(Path(sys.argv[1]))
    for filename,values in [('courses.json',routes),('margin-courses.json',margin_courses(routes))]:
        (HERE/filename).write_text(json.dumps(values,indent=1)+'\n')
