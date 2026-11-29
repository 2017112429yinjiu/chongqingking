"""Construct road sections from measured ends. All public geometry is in east, north, up."""
from collections import defaultdict
from math import floor
import numpy as np
from shapely import constrained_delaunay_triangles, get_parts
from shapely.geometry import LineString, Polygon, Point, box
from shapely.ops import unary_union

def smooth(t):
    t = min(1.,max(0.,t))
    return t*t*(3.-2.*t)

def hermite(t,h0,h1,m0,m1,length):
    return (2*t**3-3*t*t+1)*h0+(t**3-2*t*t+t)*length*m0+(-2*t**3+3*t*t)*h1+(t**3-t*t)*length*m1

class Terrain:
    def __init__(self, meshes):
        self.bins=defaultdict(list)
        self.edges=defaultdict(list)
        for path,surfaces in meshes.items():
            name=path.split('/')[-1]
            if not name.startswith(('COL_Outer500_Surface','COL_Terrain_200m')): continue
            for surf in surfaces:
                for row in surf['triangles']:
                    tri=np.asarray(row)[:,:3]
                    a,b,c=tri
                    den=np.cross(b[:2]-a[:2],c[:2]-a[:2])
                    if abs(float(den))<1e-7: continue
                    slope=np.linalg.solve(np.column_stack((tri[:,:2],np.ones(3))),tri[:,2])
                    poly=Polygon(tri[:,:2])
                    bounds=poly.bounds
                    rec=(poly,slope)
                    for i in range(floor(bounds[0]/4),floor(bounds[2]/4)+1):
                        for j in range(floor(bounds[1]/4),floor(bounds[3]/4)+1):
                            self.bins[i,j].append(rec)

    def at(self,x,y):
        p=Point(x,y)
        group=self.bins[floor(x/4),floor(y/4)]
        matches=[v for poly,v in group if poly.distance(p)<1e-6]
        if not matches:
            near=[(poly.distance(p),v) for i in range(floor(x/4)-1,floor(x/4)+2) for j in range(floor(y/4)-1,floor(y/4)+2) for poly,v in self.bins[i,j]]
            if not near:raise ValueError(('missing terrain',x,y))
            distance,v=min(near,key=lambda rec:rec[0])
            if distance>2.6:raise ValueError(('outside measured earth',x,y,distance))
            matches=[v]
        return float(max(v[0]*x+v[1]*y+v[2] for v in matches))

    def breaks(self,a,b):
        line=LineString([a[:2],b[:2]])
        if line.length<1e-7:return [0.,1.]
        x0,y0,x1,y1=line.bounds
        seen=set();ts={0.,1.}
        for i in range(floor(x0/4),floor(x1/4)+1):
            for j in range(floor(y0/4),floor(y1/4)+1):
                for poly,_ in self.bins[i,j]:
                    if id(poly) in seen:continue
                    seen.add(id(poly))
                    for part in get_parts(line.intersection(poly.boundary)):
                        for xy in part.coords:
                            ts.add(round(line.project(Point(xy),normalized=True),8))
        return sorted(ts)

def tops(vertices):
    poly=Polygon([v[:2] for v in vertices])
    if not poly.is_valid:poly=poly.buffer(0)
    return poly

class RoadMeshes:
    def __init__(self,terrain):
        self.terrain=terrain
        self.parts=defaultdict(lambda:defaultdict(list))
        self.surface=[]
        self.outer=[]
        self.corridors=[]
        self.footway=[]

    def walk_station(self, sample):
        if sample[0] <= 137 and (not self.footway or sample[0]-self.footway[-1][0] > 2.2):
            self.footway.append(np.asarray(sample).round(5).tolist())

    def face(self,name,mat,points,scale=3.,vertical=False):
        if len(points)<3:return
        pts=np.asarray(points,dtype=float)
        normal=np.cross(pts[1]-pts[0],pts[-1]-pts[0])
        if np.linalg.norm(normal)<1e-9:return
        if not vertical and normal[2]<0:pts=pts[::-1]
        if vertical:
            axis=pts[:,:2].max(axis=0)-pts[:,:2].min(axis=0)
            u=pts[:,int(axis[1]>axis[0])]/scale
            tex=np.column_stack((u,pts[:,2]/scale))
        else:tex=pts[:,0:2]/scale
        # Store Blender UV convention; glTF will invert V during export.
        self.parts[name][mat].append(np.column_stack((pts,tex)).round(7).tolist())

    def wall(self,name,material,points,visible_from):
        pts=np.array(points)
        normal=np.cross(pts[1]-pts[0],pts[-1]-pts[0])
        if normal.dot(np.asarray(visible_from)-pts.mean(axis=0))<0:
            pts=pts[::-1]
        self.face(name,material,pts,1.5,True)

    def strip(self,name,mat,prev,row):
        pts=[prev[0],row[0],row[1],prev[1]]
        self.face(name,mat,pts)
        poly=tops(pts)
        if poly.area>1e-8:self.surface.append(poly)

    def join_lip(self,name,old,new,direction):
        # Godot compresses each imported mesh in its own box. Overlap the underside
        # by 32 mm, 4 mm below the old wearing face, to close sub-mm ray leaks.
        normal=np.asarray(direction,dtype=float)
        normal=normal/np.linalg.norm(normal)
        inner=np.asarray(old)-np.r_[normal*.032,.004]
        self.strip(name,'CoreAsphalt',inner,new)

    def side(self,inner0,inner1,out0,out1,name='COL_EastSeam_BatteredShoulder'):
        a,b,c,d=map(lambda t:np.asarray(t,dtype=float),[inner0,inner1,out0,out1])
        boundary=self.terrain.breaks(c,d)
        def rim(t):
            xy=c[:2]*(1-t)+d[:2]*t
            return np.array([*xy,self.terrain.at(*xy)])
        for ta,tb in zip(boundary,boundary[1:]):
            if tb-ta<1e-6:continue
            l,r=a*(1-ta)+b*ta,a*(1-tb)+b*tb
            p,q=rim(ta),rim(tb)
            self.face(name,'Shoulder',[l,r,q,p],1.7)
        poly=tops([a,b,d,c])
        if poly.area>1e-8:self.outer.append(poly)

    def line(self,a,b,offset0,offset1,width,material='RoadPaint'):
        a,b,oa,ob=map(np.asarray,(a,b,offset0,offset1))
        self.face('EastSeam_LanePaint',material,[a-oa*width/2,b-ob*width/2,b+ob*width/2,a+oa*width/2],1.)

def paving_edge(mesh,previous,current):
    f0,p0,o0=map(np.asarray,previous[:3])
    f1,p1,o1=map(np.asarray,current[:3])
    curb0=f0.copy();curb0[2]=previous[3] if len(previous)==4 else p0[2]
    curb1=f1.copy();curb1[2]=current[3] if len(current)==4 else p1[2]
    mesh.wall('COL_EastSeam_Kerb','Kerb',[f0,f1,curb1,curb0],f0+(f0-p0))
    mesh.strip('COL_EastSeam_Walkway','Footway',[curb0,p0],[curb1,p1])
    mesh.side(p0,p1,o0,o1)

def edges_at(core, name, north, level):
    _,vertices,_,_=next(core.surfaces(name))
    pts=np.unique(vertices[(abs(vertices[:,2]-level)<.001)&(abs(vertices[:,1]-north)<6)&(vertices[:,0]>95)].round(6),axis=0)
    return pts[np.argsort(pts[:,1])]

def low_roads(mesh,core,spec,public_edge):
    ways=spec['ways'];j,n=spec['junction']['en']
    axis_a=np.array(ways['1189963547']['points_en'])[::-1]
    axis_b=np.array(ways['1189963552']['points_en'][:3])[::-1]
    trunk=np.array(ways['49182416']['within_district'])[::-1]
    a=edges_at(core,'COL_Road_1189963547_0_asphalt',-91.127,9.183357)
    b=edges_at(core,'COL_Road_1189963552_0_asphalt',-85.349,10.038838)
    paving=edges_at(core,'COL_Road_1189963552_0_pavement',-85.349,10.138838)
    assert (len(a),len(b),len(paving))==(2,2,4)
    ends={'nanqu':a.tolist(),'zhongxing_south':b.tolist(),'sidewalk_south':paving.tolist()}
    def low_center(x,axis):return float(np.interp(x,axis[:,0],axis[:,1]))
    from scipy.interpolate import PchipInterpolator
    core_turn=PchipInterpolator([paving[0,0],98.10,98.95,99.52,a[1,0]],
                                [paving[0,1],-88.55,-88.34,-88.025,a[1,1]])
    def divider_y(x):
        # Preserve the complete skewed openings. The inner footway narrows where
        # the old crossings in plan almost touch, then follows the shared edge.
        rim=a[1,:2]
        if x<rim[0]:
            return float(core_turn(max(x,paving[0,0])))
        t=smooth((x-rim[0])/(104.5-rim[0]))
        span=a[1,:2]-a[0,:2]
        old_rim=rim[1]-(x-rim[0])*span[0]/span[1]
        mid=(low_center(x,axis_a)+low_center(x,axis_b))/2
        return (1-t)*old_rim+t*mid
    def divider_width(x):
        initial=b[0,1]-divider_y(b[0,0])
        if x<99.05:
            return initial+(.075-initial)*smooth((x-b[0,0])/(99.05-b[0,0]))
        if x<102:
            return .075+.405*smooth((x-99.05)/(102-99.05))
        return .48*(1-smooth((x-102)/9.5))
    def east_height(x):
        # A short common tangent lets the two one-way branches meet on the same surface.
        return 9.10+.012*(x-j)
    s_values=sorted(set([100.,*np.arange(100.125,104.,.125),*np.arange(104.,j,.5),*axis_a[:,0][(axis_a[:,0]>100)&(axis_a[:,0]<j)],*axis_b[:,0][(axis_b[:,0]>100)&(axis_b[:,0]<j)],j]))
    prev=None
    for x in s_values:
        t=smooth((x-100)/6)
        ca=low_center(x,axis_a);cb=low_center(x,axis_b)
        mid=(ca+cb)/2
        separation=max(0.,1-smooth((x-100)/11.5))
        levels=[]
        for old,limit,slope in ((a,110.5,.014),(b,111.5,-.080)):
            h=hermite((x-100)/(limit-100),old[0,2],east_height(limit),slope,.012,limit-100) if x<limit else east_height(x)
            levels.append(h)
        midgap=.58*separation
        an= min(ca+3.30,mid-midgap/2)
        bn= max(cb-3.30,mid+midgap/2)
        def row(edge,i,cross,z):
            return np.array([x+(edge[i,0]-100.)*(1-t),cross*t+(edge[i,1]+(ca-(a[:,1].mean()) if edge is a else cb-(b[:,1].mean())))*(1-t),z])
        l0=row(a,0,ca-3.30,levels[0]);l1=row(a,1,an,levels[0])
        r0=row(b,0,bn,levels[1]);r1=row(b,1,cb+3.30,levels[1])
        if x==100.:
            l0,l1=a.copy()
            r0,r1=b.copy()
            for name,ring in [('COL_EastSeam_Nanqu',a),('COL_EastSeam_ZhongxingSouth',b)]:
                span=ring[1,:2]-ring[0,:2]
                mesh.join_lip(name,ring,ring,[span[1],-span[0]])
        # End old elevated inner footway as a tapering splitter, without a transverse cap.
        ratio=smooth((x-100)/6)
        tip=r0.copy();tip[:2]+=(paving[0,:2]-b[0,:2])*(1-ratio)
        tip[:2]=(1-ratio)*tip[:2]+ratio*l1[:2]
        l1[1]=divider_y(l1[0])
        clearance=divider_width(r0[0])
        r0[1]=divider_y(r0[0])+clearance
        tip[1]=divider_y(tip[0])
        curbheight=.1*separation
        tip[2]+=curbheight
        outside=r1.copy()
        outside[:2]+=(paving[-1,:2]-b[1,:2])*(1-t)+np.array([0,1.15])*t
        outside[2]+=.10
        upper_earth=outside.copy();upper_earth[1]+=.85*min((x-100.)/2.,1.)
        lower_earth=l0.copy();lower_earth[1]-=1.0*min((x-100.)/2.,1.)
        left=(l0,l1);right=(r0,r1);flank=(r1,outside,upper_earth)
        station=(r1+outside)*.5
        station[2]=outside[2]
        mesh.walk_station(station)
        if prev:
            pa,pb,pt,ph,pout,plow=prev
            mesh.strip('COL_EastSeam_Nanqu','CoreAsphalt',pa,left)
            mesh.strip('COL_EastSeam_ZhongxingSouth','CoreAsphalt',pb,right)
            mesh.side(pa[0],l0,plow,lower_earth)
            paving_edge(mesh,pout,flank)
            v0=pb[0].copy();v1=r0.copy();v0[2]+=ph;v1[2]+=curbheight
            mesh.wall('COL_EastSeam_Kerb','Kerb',[pb[0],r0,v1,v0],pb[1])
            mesh.strip('COL_EastSeam_Splitter','Footway',[pt,v0],[tip,v1])
            low0=pt.copy();low0[2]=pa[1][2];low1=tip.copy();low1[2]=l1[2]
            mesh.wall('COL_EastSeam_SplitterWall','Foundation',[pt,tip,low1,low0],pa[0])
            poly=tops([pa[1],l1,low1,low0])
            if poly.area>1e-8:
                mesh.face('COL_EastSeam_Nanqu','CoreAsphalt',[pa[1],l1,low1,low0]);mesh.surface.append(poly)
            for old,now,inside in [(pa,left,.05),(pb,right,.95)]:
                u=old[0]*(1-inside)+old[1]*inside;v=now[0]*(1-inside)+now[1]*inside
                u[2]+=.011;v[2]+=.011
                mesh.line(u,v,[0,1,0],[0,1,0],.072)
            if x<107. and int((x-100)/2.8)%2==0:
                for before,after in [(pa,left),(pb,right)]:
                    u=(before[0]+before[1])/2;v=(after[0]+after[1])/2;u[2]+=.012;v[2]+=.012
                    mesh.line(u,v,[0,1,0],[0,1,0],.085)
        prev=(left,right,tip,curbheight,flank,lower_earth)
    # Continue the only mapped inbound street to the eastern district limit.
    # Centre heights follow the actual pre-existing ground, smoothed longitudinally.
    from scipy.interpolate import PchipInterpolator
    anchors=np.unique(np.r_[j,123.,np.arange(130.,250.,5.),250.])
    levels=[east_height(j),9.20]
    levels.extend(mesh.terrain.at(x,low_center(x,trunk))+.13 for x in anchors[2:])
    grade=PchipInterpolator(anchors,np.array(levels))
    for x in np.r_[np.arange(j+.7,250.,.7),250.]:
        cy=low_center(x,trunk)
        left,right,shoulder,curb_up,station=public_edge.section(x,cy,float(grade(x)),j)
        edge=shoulder+[0,.85,0]
        low=left+[0,-1.,0]
        mesh.walk_station(station)
        if len(prev)==6:
            first=(prev[0][0],prev[1][1]);lastflank=prev[4];lastlow=prev[5]
        else:first,lastflank,lastlow=prev
        mesh.strip('COL_EastSeam_Jiefang','CoreAsphalt',first,(left,right))
        mesh.side(first[0],left,lastlow,low)
        paving_edge(mesh,lastflank,(right,shoulder,edge,curb_up))
        for side in (.05,.95,.5):
            if side==.5 and (right[1]-left[1]<5.8 or x<j+5 or int((x-j)/3.5)%2):continue
            u=first[0]*(1-side)+first[1]*side;v=left*(1-side)+right*side
            u[2]+=.012;v[2]+=.012
            mesh.line(u,v,[0,1,0],[0,1,0],.08)
        prev=((left,right),(right,shoulder,edge,curb_up),low)
    return ends

def north_road(mesh,core,spec,raw):
    old=edges_at(core,'COL_Road_1189963552_0_asphalt',-51.786,15.011)
    pav=edges_at(core,'COL_Road_1189963552_0_pavement',-51.786,15.111)
    top=next(s for k,v in raw.items() if k.endswith('/COL_NanquGrade_EastApproachingBranch') for s in v if 'aggregate' in s['name'])
    end=np.unique([p[:3] for tri in top['triangles'] for p in tri if abs(p[2]-19.510633)<.004],axis=0)
    end=end[np.argsort(end[:,1])]
    assert (len(old),len(pav),len(end))==(2,4,2)
    start=old.mean(axis=0);finish=end.mean(axis=0)
    way=np.array(spec['ways']['1189963552']['points_en'])
    centers=np.vstack((start[:2],way[(way[:,0]>start[0])&(way[:,0]<finish[0])&(way[:,1]>start[1]),:2],finish[:2]))
    dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(centers,axis=0),axis=1))]
    span=old[1,:2]-old[0,:2]
    mesh.join_lip('COL_EastSeam_ZhongxingNorth',old,old,[span[1],-span[0]])
    span=end[1,:2]-end[0,:2]
    mesh.join_lip('COL_EastSeam_ZhongxingNorth',end,end,[-span[1],span[0]])
    prev=None
    for s in np.unique(np.r_[np.arange(0,dist[-1],.65),dist]):
        u=s/dist[-1];c=np.array([np.interp(s,dist,centers[:,i]) for i in range(2)])
        span=old[1,:2]-old[0,:2];span=(1-u)*span+u*(end[1,:2]-end[0,:2])
        h=hermite(u,start[2],finish[2],.114,.095,dist[-1])
        lo=np.r_[c-span/2,h];hi=np.r_[c+span/2,h]
        extra=(1-smooth((u-.68)/.32));blend=min(1.,s/2.,(dist[-1]-s)/2.)
        sides=[]
        for edge,offset in [(lo,pav[0,:2]-old[0,:2]),(hi,pav[-1,:2]-old[1,:2])]:
            out=edge+np.r_[offset*extra,.10*extra]
            terrain=out+np.r_[offset/np.linalg.norm(offset)*.85*blend,0.]
            sides.append((edge,out,terrain))
        if prev:
            (p0,p1),ps=prev
            mesh.strip('COL_EastSeam_ZhongxingNorth','CoreAsphalt',(p0,p1),(lo,hi))
            for ei in (0,1):paving_edge(mesh,ps[ei],sides[ei])
            for r in (.045,.955,.5):
                if r==.5 and (int(s/3.2)%2 or u>.92):continue
                a=p0*(1-r)+p1*r;b=lo*(1-r)+hi*r;a[2]+=.011;b[2]+=.011
                delta=np.r_[span/np.linalg.norm(span),0.];mesh.line(a,b,delta,delta,.07)
        prev=((lo,hi),sides)
    return {'zhongxing_north':old.tolist(),'sidewalk_north':pav.tolist(),'accepted_branch':end.tolist(),'length':dist[-1]}
