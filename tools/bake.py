# Turns the raw open data (Overture, Google building heights, Sentinel-2) into the game's world files.
# Local metres: x = east, z = south, origin = Nhà Vườn Văn Nhân.
import json,math,os,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from shapely.geometry import shape,LineString,Point,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely import affinity
from pyproj import Transformer
R='data/raw/';OUT='web/data/'
L0,A0=105.093603,10.803557;MX,MZ=109348.,110610.;HALF=5500;N=2048;PX=2*HALF/N
X=lambda lon:(lon-L0)*MX
Z=lambda lat:-(lat-A0)*MZ
def loc(g):return affinity.affine_transform(shape(g),[MX,0,0,-MZ,-L0*MX,A0*MZ])
def feats(n):return json.load(open(f'{R}ov_{n}.geojson'))['features']
def nm(p):return (p.get('names') or {}).get('primary')
W=box(-HALF-60,-HALF-60,HALF+60,HALF+60)
geoms=lambda g:[x for x in getattr(g,'geoms',[g]) if not x.is_empty]
def raster(gs,val=1,line=0):
    S=2;im=Image.new('L',(N*S,N*S),0);d=ImageDraw.Draw(im);q=lambda c:((c[0]+HALF)/PX*S,(c[1]+HALF)/PX*S)
    for g in gs:
        for p in geoms(g):
            if p.geom_type=='Polygon':
                d.polygon([q(c) for c in p.exterior.coords],fill=255)
                for h in p.interiors:d.polygon([q(c) for c in h.coords],fill=0)
    return np.asarray(im.resize((N,N),Image.BOX))>127
# ---------- roads
HW={'primary':4.5,'secondary':3.6,'tertiary':3.1,'residential':2.4,'unclassified':2.4,'service':1.9,'track':1.6,'footway':1.2,'unknown':1.6}
roads=[]
for f in feats('segment'):
    p=f['properties']
    if p.get('subtype')!='road':continue
    for g in geoms(loc(f['geometry']).intersection(W)):
        if g.geom_type=='LineString' and g.length>6:roads.append(dict(g=g,c=p['class'],n=nm(p) or '',hw=HW[p['class']]))
# OpenStreetMap's lines sit 2-9 m off in places, which used to push houses aside. align/road_fix.json holds each road's points moved onto
# the carriageway (measured against Google Maps, see align/fit.py); align/lanes.json holds lanes that OpenStreetMap lacks.
fix=json.load(open('tools/align/road_fix.json'));assert len(fix)==len(roads)
for r,f in zip(roads,fix):
    q=[tuple(a) for i,a in enumerate(f) if not i or a!=f[i-1]];r['g']=LineString(q).simplify(.12) if len(q)>1 else r['g']
LANE=json.load(open('tools/align/lanes.json'))
rtree=STRtree([r['g'] for r in roads])
# ---------- water
polyw=[];cl=[]
for f in feats('water'):
    p=f['properties']
    if p.get('class')=='sea':continue
    for g in geoms(loc(f['geometry']).buffer(0).intersection(W) if 'Polygon' in f['geometry']['type'] else loc(f['geometry']).intersection(W)):
        (polyw if 'Polygon' in g.geom_type else cl).append(g)
polyw=unary_union(polyw)
BG=[loc(f['geometry']) for f in feats('building')];BT=STRtree(BG)
def through(g): # metres of a lane that run through mapped houses
    return sum(g.intersection(BG[i]).length for i in BT.query(g))
for l in LANE:
    g=LineString(l['p'])
    if g.intersection(polyw).length<4 and g.distance(Point(20,-40))>30 and all(g.distance(Point(*q))>3 for q in((-762,-1339),(-160,-934),(415,-1443))) and through(g)<max(10,g.length*.3):roads.append(dict(g=g,c='service',n='',hw=l['w']))
rtree=STRtree([r['g'] for r in roads]);print('lanes added',len(roads)-len(fix),'of',len(LANE))
corr=unary_union([r['g'].buffer(r['hw']+3) for r in roads])
canal=[]
for g in cl:
    g=g.difference(polyw)
    if g.is_empty:continue
    hw=8 if g.length>3500 else 5
    b=g.buffer(hw,cap_style=2);cross=[]
    for i in rtree.query(b):
        x=roads[i]['g'].intersection(g)
        cross+=[q.centroid for q in geoms(x)] if not x.is_empty else []
    keep=unary_union([q.buffer(hw+9) for q in cross]) if cross else Point(1e6,0)
    canal.append(b.difference(corr.difference(keep)))
water=unary_union([polyw]+canal)
inner=water.buffer(-4)
# ---------- bridges: road stretches that really cross water
def ss(t):t=min(1,max(0,t));return t*t*(3-2*t)
for r in roads:
    g=r['g'];base={'primary':3.1,'secondary':3.1,'tertiary':3.0}.get(r['c'],2.75);r['base']=base;r['br']=[]
    x=g.intersection(water) if g.intersects(inner) else None
    for q in (geoms(x) if x is not None else []):
        if q.geom_type!='LineString' or q.length<3 or not q.intersects(inner):continue
        a,b=sorted((g.project(Point(q.coords[0])),g.project(Point(q.coords[-1]))));L=b-a
        if L>600:continue
        r['br'].append([a,b,6.6 if L>90 else 4.6 if L>30 else 3.7])
    br=[]
    for a,b,c in sorted(r['br']):
        if br and a-br[-1][1]<25:br[-1][1]=b;br[-1][2]=max(c,br[-1][2])
        else:br.append([a,b,c])
    r['br']=br;n=max(1,round(g.length/7));P=[]
    for i in range(n+1):
        s=g.length*i/n;y=base;k=0
        for a,b,c in br:
            ramp=max(10,(c-base)*13)
            y=max(y,base+(c-base)*ss(1-max(a-s,s-b,0)/ramp));k|=a-1<=s<=b+1
        p=g.interpolate(s);P.append((p.x,p.y,y,int(k)))
    r['P']=P
# Where roads meet, neighbours share the higher level so no steps appear at bridge ends.
ends={}
for r in roads:
    for e in(0,-1):ends.setdefault((round(r['P'][e][0]),round(r['P'][e][1])),[]).append((r,e))
for v in ends.values():
    top=max(r['P'][e][2] for r,e in v)
    for r,e in v:
        P=r['P'];d=top-P[e][2]
        if d<.05:continue
        o=P if e==0 else P[::-1];s=0;new=[]
        for i,p in enumerate(o):
            if i:s+=math.dist(p[:2],o[i-1][:2])
            new.append((p[0],p[1],max(p[2],p[2]+d*ss(1-s/max(12,d*13))),p[3]))
        r['P']=new if e==0 else new[::-1]
# ---------- satellite in local grid
to=Transformer.from_crs(4326,32648,always_xy=True);iv=np.arange(N)*PX-HALF+PX/2
xx,zz=np.meshgrid(iv,iv);ex,ny=to.transform(L0+xx/MX,A0-zz/MZ)
x0,yb,x1,yt=504677.9305,1188735.4151,515787.783,1199784.6824
def sat(d):
    f=np.load(R+f's2_{d}.npz');t=f['tci'].astype('float32');h,w=t.shape[1:];c=[(yt-ny)/(yt-yb)*h-.5,(ex-x0)/(x1-x0)*w-.5]
    s=lambda a:nd.map_coordinates(a,c,order=3,mode='nearest')
    return np.stack([s(b) for b in t],-1).clip(0,255),s(f['nir'].astype('float32')),t
mar,nirm,_=sat('20260315');nov,nirn,_=sat('20261110')
grn=nov[...,1]/255*3558;ndwi=(grn-nirn)/(grn+nirn+1)
ndvi=(nirm-mar[...,0]/255*3558)/(nirm+mar[...,0]/255*3558+1)
# ---------- buildings
H=np.load(R+'heights.npz');hh,hp,(ox,oy,hr)=H['h'],H['p'],H['o']
wat=raster([water]);dw_in=nd.distance_transform_edt(wat)*PX;dw_out=nd.distance_transform_edt(~wat)*PX
at=lambda a,x,z:a[min(N-1,max(0,int((z+HALF)/PX))),min(N-1,max(0,int((x+HALF)/PX)))]
B=[];stat=dict(road=0,moved=0,water=0,noh=0);foot=[]
IDS=[]
for fi,f in enumerate(feats('building')):
    g=loc(f['geometry']);c=g.centroid
    if max(abs(c.x),abs(c.y))>HALF-20 or g.area<9:continue
    if at(dw_in,c.x,c.y)>16:stat['water']+=1;continue
    m=g.minimum_rotated_rectangle;q=list(m.exterior.coords);e1=math.dist(q[0],q[1]);e2=math.dist(q[1],q[2])
    u=(q[1][0]-q[0][0],q[1][1]-q[0][1]) if e1>=e2 else (q[2][0]-q[1][0],q[2][1]-q[1][1]);L,w=max(e1,e2),min(e1,e2)
    k=math.sqrt(max(.55,min(1,g.area/m.area)));L*=k;w*=k;ang=math.atan2(u[1],u[0]);cx,cz=m.centroid.x,m.centroid.y
    rect=lambda:affinity.translate(affinity.rotate(box(-L/2,-w/2,L/2,w/2),ang,use_radians=True,origin=(0,0)),cx,cz)
    raw=[round(L*10),round(w*10),round(ang*1000)];L_,w_,cx_,cy_=L,w,cx,cz
    for k_,lim in((1,2.5),(.85,3),(.7,3.5),(.55,4.5)): # a house that leaves no room for the road is moved a little, then drawn smaller, and only then left out
        L,w,cx,cz=L_*k_,w_*k_,cx_,cy_
        if min(L,w)<2.4 and k_<1:break
        ok=True;moved=False
        for _ in range(3):
            rr=rect();bad=None
            for i in rtree.query(rr.buffer(5)):
                pen=roads[i]['hw']+.7-rr.distance(roads[i]['g'])
                if pen>0 and(bad is None or pen>bad[0]):bad=(pen,i)
            if not bad:break
            g0=roads[bad[1]]['g'];p=g0.interpolate(g0.project(Point(cx,cz)));dx,dz=cx-p.x,cz-p.y;d=math.hypot(dx,dz)
            ext=abs(L/2*(math.cos(ang)*dx+math.sin(ang)*dz)/max(d,.1))+abs(w/2*(-math.sin(ang)*dx+math.cos(ang)*dz)/max(d,.1));need=ext+roads[bad[1]]['hw']+.8-d
            if d<.8 or need>lim:ok=False;break
            cx+=dx/d*need;cz+=dz/d*need;moved=True
        else:ok=False
        if ok:break
    if not ok:stat['road']+=1;continue
    stat['moved']+=moved
    E_,N_=to.transform(L0+c.x/MX,A0-c.y/MZ);r_=max(1,int(w/2/hr));i,j=int((oy-N_)/hr),int((E_-ox)/hr)
    a=hh[max(0,i-r_):i+r_+1,max(0,j-r_):j+r_+1];b=hp[max(0,i-r_):i+r_+1,max(0,j-r_):j+r_+1];v=a[b>.3]
    if v.size:h=float(np.percentile(v,80))
    else:h=3.6+min(1.6,L*w/200);stat['noh']+=1
    B.append([cx,cz,L,w,ang,max(2.8,min(20,h))]);IDS.append([fi,*raw])
B=np.array(B);bx=[affinity.translate(affinity.rotate(box(-b[2]/2,-b[3]/2,b[2]/2,b[3]/2),b[4],use_radians=True,origin=(0,0)),b[0],b[1]) for b in B]
bl=raster(bx);near=nd.distance_transform_edt(~raster([g.buffer(2) for g in bx]))*PX
# ---------- heights
rng=np.random.default_rng(7);noise=nd.gaussian_filter(rng.standard_normal((N,N)),6);noise/=noise.std()
flood=nd.gaussian_filter(((ndwi>-.12)&(near>25)&~wat).astype('float32'),5)
h=1.75-1.15*np.clip(flood*2.2-.25,0,1)+noise*.05
sm=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
h+=(2.6-h)*sm(1-(near-6)/26)
rh=np.zeros((N,N),'float32');rd=np.full((N,N),99.,'float32')
for r in roads:
    P=r['P']
    for(ax,az,ay,ak),(cx,cz,cy,ck) in zip(P,P[1:]):
        if ak and ck:continue
        pad=r['hw']+14;i0,i1=int((min(az,cz)-pad+HALF)/PX),int((max(az,cz)+pad+HALF)/PX)+1;j0,j1=int((min(ax,cx)-pad+HALF)/PX),int((max(ax,cx)+pad+HALF)/PX)+1
        i0,j0=max(0,i0),max(0,j0)
        if i1<=i0 or j1<=j0 or i0>=N or j0>=N:continue
        gx,gz=xx[i0:i1,j0:j1],zz[i0:i1,j0:j1];l2=max(1e-6,(cx-ax)**2+(cz-az)**2);t=np.clip(((gx-ax)*(cx-ax)+(gz-az)*(cz-az))/l2,0,1)
        d=np.hypot(gx-ax-t*(cx-ax),gz-az-t*(cz-az))-r['hw'];y=ay+(cy-ay)*t;s=rd[i0:i1,j0:j1];m=d<s;s[m]=d[m];rh[i0:i1,j0:j1][m]=y[m]
rw=sm(1-(rd-3.2)/8);h=np.where(rd<14,h+(rh-.12-h)*rw,h)
bank=sm(dw_out/9);h=np.where(wat,-.5-np.minimum(5,dw_in*.16),np.where(rd<2.5,h,-.4+(h+.4)*np.maximum(bank,.12)))
h=np.where(rd<2,h,nd.gaussian_filter(h,.7))
near=np.where((xx>-62)&(xx<4)&(zz>-33)&(zz<36)&~wat,np.minimum(near,10),near) # the orchard of the garden house (satellite picture) is not paddy
# ---------- ground colour: swap roof pixels for yard earth, keep real fields
def ground(img,green):
    m=np.clip(nd.gaussian_filter((near<14).astype('float32'),1.6)*1.15,0,1)[...,None];v=sm(.5+noise*.33)[...,None]
    yard=np.array([133,117,88.])*(1-v)+np.array(green)*v+rng.normal(0,4,(N,N,1));o=np.clip(img*1.22+6,0,255);w=nd.gaussian_filter(wat.astype('float32'),1)[...,None]
    o=o*(1-m)+yard*m;return np.clip(o*(1-w)+np.array([112,98,70.])*w,0,255).astype('uint8')
for n,i,g in(('ground-rice',mar,(86,112,48)),('ground-flood',nov.mean(-1,keepdims=True)*.42+nov*.58*np.array([.93,1,1.05]),(92,110,54))):Image.fromarray(ground(i,g)).save(OUT+n+'.jpg',quality=84)
tree=np.where((near>3)&(near<48)&~wat&(rd>1.5),np.clip((ndvi-.12)*1.9,.10,1)*sm(1-(near-18)/32),0)
tree=np.maximum(tree,np.where((dw_out<16)&(dw_out>3)&~wat&(rd>1.5)&~bl,.22,0))
cls=np.where(wat,0,np.where(rd<.6,3,np.where(bl,4,np.where(near<26,2,1))))
Image.fromarray(np.stack([np.clip((h+8)*12,0,255),tree*255,cls*50],-1).astype('uint8')).save(OUT+'terrain.png',optimize=True)
# ---------- building records
def tint(x,z):
    c=at(mar,x,z);mx,mn=c.max(),c.min();s=(mx-mn)/max(mx,1)
    if s>.16 and mx>90:return 2 if c.argmax()==2 else 1 if c.argmax()==0 else 3 if c[1]>c[0]*1.1 else 0
    return 0
main=STRtree([r['g'] for r in roads]);rec=[];town=0
for i,b in enumerate(B):
    x,z,L,w,a,hb=b;j=main.nearest(Point(x,z));rd_=roads[j]['g'].distance(Point(x,z));p=roads[j]['g'].interpolate(roads[j]['g'].project(Point(x,z)))
    dens=((abs(B[:,0]-x)<60)&(abs(B[:,1]-z)<60)).sum();area=L*w
    t=3 if area>420 else 2 if hb>6.3 or(dens>34 and hb>5.2) else 1 if(rd_>17 and(at(dw_out,x,z)<55 or at(wat,x,z) or at(flood,x,z)>.1)) or at(wat,x,z) else 0
    face=math.atan2(p.y-z,p.x-x);k=round((face-a)/(math.pi/2))%4
    rec.append([round(x*10),round(z*10),round(L*10),round(w*10),round(a*1000),round(hb*10),t,k,tint(x,z)])
open(OUT+'buildings.json','w').write('[\n'+',\n'.join(json.dumps(r,separators=(',',':')) for r in rec)+'\n]')
rs=[dict(c=r['c'],n=r['n'],w=r['hw'],p=[[round(p[0],1),round(p[1],1),round(p[2],2),p[3]] for p in r['P']]) for r in roads]
json.dump(IDS,open('data/building_ids.json','w'))
open(OUT+'roads.json','w').write('[\n'+',\n'.join(json.dumps(r,separators=(',',':'),ensure_ascii=False) for r in rs)+'\n]')
inf=feats('infrastructure');tw=[[round(loc(f['geometry']).x,1),round(loc(f['geometry']).y,1)] for f in inf if f['properties'].get('class')=='power_tower']
pl=[[[round(c[0],1),round(c[1],1)] for c in loc(f['geometry']).coords] for f in inf if f['properties'].get('class')=='power_line']
lines=[]
for f in feats('water'):
    if nm(f['properties']) and f['geometry']['type']=='LineString':
        for g in geoms(loc(f['geometry']).intersection(box(-4900,-4900,4900,4900))):
            if g.length>500:lines.append(dict(n=nm(f['properties']),p=[[round(c[0]),round(c[1])] for c in g.simplify(8).coords]))
json.dump(dict(towers=tw,lines=pl,rivers=lines),open(OUT+'misc.json','w'),ensure_ascii=False,separators=(',',':'))
from collections import Counter
print('buildings',len(rec),stat,'types',Counter(r[6] for r in rec),'tint',Counter(r[8] for r in rec))
print('roads',len(rs),round(sum(r['g'].length for r in roads)/1000),'km; bridges',sum(len(r['br']) for r in roads),[ (r['n'],round(b[1]-b[0])) for r in roads for b in r['br']][:60])
print('rivers',Counter(l['n'] for l in lines),'towers',len(tw));os.system('ls -la web/data')
n=[(round(math.hypot(r[0],r[1])/10),[v/10 for v in r[:4]],r[6]) for r in rec if math.hypot(r[0],r[1])<700];print('near home',sorted(n)[:8])
Image.fromarray(((h+6)*18).clip(0,255).astype('uint8')).resize((700,700)).save(R+'v_h.png');Image.open(OUT+'ground-rice.jpg').crop((800,650,1300,1150)).resize((700,700)).save(R+'v_g.png')
