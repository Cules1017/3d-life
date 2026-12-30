import json,math,glob,re,numpy as np,sys
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import lsqr
from shapely.geometry import LineString,Point
from shapely.strtree import STRtree
S=(sys.argv[1] if len(sys.argv)>1 else 'data/align').rstrip('/')+'/' # folder with roads_old.json and gm/p{zoom}_{x}_{z}.png
R=json.load(open(S+'roads_old.json'))
V=[]
for f in glob.glob(S+'gm/p1*_*.png'):
    K,X,Z=map(int,re.match(r'.*/p(\d+)_(-?\d+)_(-?\d+)',f).groups());m=156543.03*math.cos(math.radians(10.8036))/2**K
    I=np.array(Image.open(f).convert('RGB')).astype(int);c=np.zeros(I.shape[:2],bool)
    for k in((184,200,216),(200,210,224),(178,196,214),(181,197,213)): c|=np.abs(I-np.array(k)).sum(2)<22
    c[:112,:410]=0;c[870:,:110]=0;c[880:,1130:]=0;V.append((K,X,Z,m,c))
print('views',len(V))
off=[];N=0
for r in R: off.append(N);N+=len(r['p'])
P0=np.array([p[:2] for r in R for p in r['p']],float);rid=np.concatenate([[i]*len(r['p']) for i,r in enumerate(R)])
D=np.zeros((N,2))
def views(x,z):
    c=[v for v in V if 45<675+(x-v[1])/v[3]<1380 and 45<480+(z-v[2])/v[3]<985 and not(675+(x-v[1])/v[3]<430 and 480+(z-v[2])/v[3]<130)]
    return sorted(c,key=lambda v:(-v[0],math.hypot(x-v[1],z-v[2])))[:2]
VV=[views(*p) for p in P0];print('covered',sum(1 for v in VV if v),'/',N)
def meas(i,p,n,rng):
    for K,X,Z,m,c in VV[i]:
        t=np.arange(-rng-6,rng+6.1,.5);px=np.rint(675+(p[0]+t*n[0]-X)/m).astype(int);pz=np.rint(480+(p[1]+t*n[1]-Z)/m).astype(int)
        if px.min()<0 or pz.min()<0 or px.max()>=c.shape[1] or pz.max()>=c.shape[0]:continue
        s=c[pz,px];e=np.flatnonzero(np.diff(np.concatenate([[0],s.astype(int),[0]])));runs=[(t[a],t[b-1]) for a,b in zip(e[::2],e[1::2])]
        runs=[((a+b)/2,b-a+.5) for a,b in runs if 2<=b-a+.5<=15 and a>t[0] and b<t[-1] and abs((a+b)/2)<=rng]
        if runs:return min(runs,key=lambda q:abs(q[0]))[0]
    return None
# ties: road ends that touch another road
G=[LineString([p[:2] for p in r['p']]) for r in R];T=STRtree(G);ties=[]
for i,r in enumerate(R):
    for e in(0,len(r['p'])-1):
        q=Point(r['p'][e][:2])
        for j in T.query(q.buffer(2)):
            if j==i or G[j].distance(q)>1.5:continue
            P=np.array([p[:2] for p in R[j]['p']]);k=int(np.argmin(np.hypot(P[:,0]-q.x,P[:,1]-q.y)));ties.append((off[i]+e,off[j]+k))
print('ties',len(ties))
for it,rng in enumerate((24,18,14,10,8)):
    P=P0+D;rows=[];cols=[];val=[];rhs=[];n_=0;M=[]
    for r,o in zip(R,off):
        L=len(r['p'])
        for k in range(L):
            i=o+k;a,b=P[o+max(0,k-1)],P[o+min(L-1,k+1)];d=b-a;l=math.hypot(*d) or 1;n=np.array([-d[1]/l,d[0]/l])
            if not VV[i] or r['p'][k][3] and r['c']!='primary' and it==0:continue
            v=meas(i,P[i],n,rng)
            if v is None:continue
            M.append((i,n,v+float(D[i]@n)))
    w=np.ones(len(M))
    for irls in range(6):
        rows=[];cols=[];val=[];rhs=[];k=0
        def add(cs,b):
            global k
            for c,v in cs:rows.append(k);cols.append(c);val.append(v)
            rhs.append(b);k+=1
        for (i,n,o),q in zip(M,w):s=math.sqrt(q);add([(2*i,s*n[0]),(2*i+1,s*n[1])],s*o)
        for r,o in zip(R,off):
            for j in range(len(r['p'])-1):
                for a in(0,1):add([(2*(o+j)+a,1.1),(2*(o+j+1)+a,-1.1)],0)
        for a_,b_ in ties:
            for a in(0,1):add([(2*a_+a,12.),(2*b_+a,-12.)],0)
        for i in range(2*N):add([(i,.06)],0)
        A=coo_matrix((val,(rows,cols)),shape=(k,2*N)).tocsr();x=lsqr(A,np.array(rhs),iter_lim=900,atol=1e-6,btol=1e-6,x0=D.ravel())[0].reshape(-1,2)
        res=np.array([o-x[i]@n for i,n,o in M]);sc=max(1.3,5-irls*1.2-it);w=1/(1+(res/sc)**2)**1.5
    D=x;print(it,'measured',len(M),'residual med',np.median(abs(res)),'p90',np.percentile(abs(res),90),'shift med',np.median(np.hypot(*D.T)),'max',np.hypot(*D.T).max())
out=[[[round(float(a),1),round(float(b),1)] for a,b in (P0+D)[o:o+len(r['p'])]] for r,o in zip(R,off)]
json.dump(out,open(S+'gm/road_fix.json','w'),separators=(',',':'))
np.save(S+'gm/D.npy',D)
