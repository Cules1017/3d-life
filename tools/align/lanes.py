import sys,json,math,glob,re,numpy as np
from PIL import Image,ImageDraw
from skimage.morphology import skeletonize,remove_small_objects,binary_closing,disk
from scipy import ndimage as nd
from shapely.geometry import LineString,Point
from shapely.strtree import STRtree
S=(sys.argv[1] if len(sys.argv)>1 else 'data/align').rstrip('/')+'/';F=json.load(open(S+'gm/road_fix.json'));R=json.load(open(S+'roads_old.json'))
H=5200;M=np.zeros((2*H,2*H),bool)
for f in glob.glob(S+'gm/p1*_*.png'):
    K,X,Z=map(int,re.match(r'.*/p(\d+)_(-?\d+)_(-?\d+)',f).groups());m=156543.03*math.cos(math.radians(10.8036))/2**K
    if K==17 and (X%1450 or Z%1120) and 0:continue
    I=np.array(Image.open(f).convert('RGB')).astype(int);c=np.zeros(I.shape[:2],bool)
    for k in((184,200,216),(200,210,224),(181,197,213)): c|=np.abs(I-np.array(k)).sum(2)<20
    c[:112,:410]=0;c[870:,:110]=0;c[880:,1130:]=0;c[1010:]=0
    w,h=c.shape[1],c.shape[0];gx=np.arange(math.ceil(X-675*m),math.floor(X+(w-676)*m));gz=np.arange(math.ceil(Z-480*m),math.floor(Z+(h-481)*m))
    gx=gx[abs(gx)<H-1];gz=gz[abs(gz)<H-1];M[np.ix_(gz+H,gx+H)]|=c[np.ix_(np.rint(480+(gz-Z)/m).astype(int),np.rint(675+(gx-X)/m).astype(int))]
M=binary_closing(M,disk(2))
near=Image.new('L',(2*H,2*H),0);d=ImageDraw.Draw(near)
for r,f in zip(R,F):d.line([(a+H,b+H) for a,b in f],fill=1,width=int(2*r['w']+13))
near=np.array(near)>0
W=json.load(open('/home/user/anphu-world/web/data/misc.json'))
U=M&~near;U=remove_small_objects(U,60)
wd=nd.distance_transform_edt(U);lab,n=nd.label(U,np.ones((3,3)));sk=skeletonize(U);print('comps',n)
G=[LineString(f) for f in F];T=STRtree(G);out=[]
sl=nd.find_objects(lab)
def path(P):
    # longest shortest path over the skeleton pixels
    S_={p:i for i,p in enumerate(P)}
    def bfs(s):
        D={s:None};q=[s]
        for u in q:
            for a in(-1,0,1):
                for b in(-1,0,1):
                    v=(u[0]+a,u[1]+b)
                    if v in S_ and v not in D:D[v]=u;q.append(v)
        return q[-1],D
    a,_=bfs(P[0]);b,D=bfs(a);r=[b]
    while D[r[-1]] is not None:r.append(D[r[-1]])
    return r
def trace(P):
    P=set(P);res=[]
    while P:
        L=path(list(P))
        if len(L)>=22 or not res and len(L)>=14:res.append(L)
        c=set(P)
        for y,x in L:
            for a in range(-4,5):
                for b in range(-4,5):P.discard((y+a,x+b))
        if len(P)<14:break
    return res
for i,s in enumerate(sl):
    q=np.argwhere(sk[s]&(lab[s]==i+1))
    if len(q)<12:continue
    q=[(int(a)+s[0].start,int(b)+s[1].start) for a,b in q]
    for L in trace(q):
        w=np.median([wd[p] for p in L])
        if w>4.6:continue
        out.append(dict(p=[(b-H,a-H) for a,b in L],w=float(w)))
# snap ends onto the closest road or lane, then smooth
res=[]
for o in out:
    l=LineString(o['p']).simplify(1.2);o['g']=l
for o in sorted(out,key=lambda o:-o['g'].length):
    P=list(o['g'].coords);tied=0
    for e in(0,-1):
        q=Point(P[e]);b=None
        for g in [G[j] for j in T.query(q.buffer(20))]+[r['g'] for r in res]:
            dd=g.distance(q)
            if dd<18 and(b is None or dd<b[0]):b=(dd,g)
        if b:
            c=b[1].interpolate(b[1].project(q));a=(c.x,c.y)
            if e==0:P=[a]+P
            else:P=P+[a]
            tied+=1
    g=LineString(P)
    if not tied or g.length<32 or math.hypot(*g.centroid.coords[0])>5100:continue
    if g.length>25 and Point(P[0]).distance(Point(P[-1]))<g.length*.25 and g.length<60:continue
    o['g']=g;res.append(o)
print(len(res),'lanes',round(sum(r['g'].length for r in res)/1000,1),'km')
json.dump([dict(w=round(min(2.2,max(1.3,r['w']*.75)),1),p=[[round(a,1),round(b,1)] for a,b in r['g'].coords]) for r in res],open(S+'gm/lanes.json','w'),separators=(',',':'))
def ov(v,K,out,crop):
    X,Z=v;m=156543.03*math.cos(math.radians(10.8036))/2**K;im=Image.open(S+f'gm/p{K}_{X}_{Z}.png').convert('RGB');d=ImageDraw.Draw(im)
    for r in res:
        q=[(675+(a-X)/m,480+(b-Z)/m) for a,b in r['g'].coords]
        if any(0<a<1425 and 0<b<1030 for a,b in q):d.line(q,fill=(255,0,0),width=2);[d.ellipse((a-3,b-3,a+3,b+3),outline=(0,0,255)) for a,b in(q[0],q[-1])]
    im.crop(crop).save(S+out)
ov((-300,-1150),18,'gm/f1.png',(0,0,1425,1030));ov((2300,1200),17,'gm/f2.png',(300,0,1425,1030));ov((-1500,-3600),17,'gm/f3.png',(0,0,1425,1030))
L=sorted(res,key=lambda r:-r['g'].length)[:12];print([(round(r['g'].length),[round(v) for v in r['g'].centroid.coords[0]],r['w']) for r in L])
