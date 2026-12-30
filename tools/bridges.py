# Gives every bridge its mapped length, a hump-backed profile and its own look. Run after bake.py; running it again moves points by 0.1 m at most.
# Ends come from OpenStreetMap (checked 2026-12-29), moved with the roads (see align/). Lengths, spans, widths and load limits marked "news" come from Báo An Giang.
import json,math
F='web/data/roads.json';R=json.load(open(F));BASE={'primary':3.1,'secondary':3.1,'tertiary':3.0};R=[r for r in R if not r.get('x')]
# k: look. beam = city bridge with steel rail; post = rural concrete bridge with red and white posts; pipe = grey posts, two pipes, red and white kerb
T=[ # end A, end B, attributes; H = height of the deck in the middle, E = at the ends, w = half width of the whole road
 [(459,892),(304,925),dict(n='An Phú - Vĩnh Trường',k='beam',real=157.12,wide=5.5,sp=[1]*4+[1.4]*3+[1]*4,t=8,H=7.4,E=4.5,w=2.75,lamp=1,asp=1)],   # news, 11 spans, rebuilt 2024
 [(3183,5185),(3261,5085),dict(n='Đa Phước - Vĩnh Trường',k='wall',real=158.22,wide=7,sp=[1]*9,t=13,H=7.8,E=5.0,w=3.5,lamp=1,asp=1,ext=(20,20))],               # news, 9 spans, opened 2025; the map only draws the part over water
 [(-754,-1206),(-720,-1186),dict(n='Tôn Đức Thắng',k='pipe',real=42.71,wide=4.5,sp=[1,1.3,1],t=8,H=5.3,E=4.3,w=2.25,lamp=1,asp=1,old=1)],             # news, opened 2023 beside an older bridge
 [(-1149,-475),(-1103,-418),dict(k='wall',H=6.2,E=4.1,lamp=1,asp=1)],                                                                             # road 957 over Kênh Mới, a street passes below
 [(-407,-1778),(-435,-1822),dict(n='An Phú',k='pipe',H=5.4,E=4.3,lamp=1)],                                                                                   # QL91C over Kênh Mới
 [(-1809,-1030),(-1903,-944),dict(k='post',H=6.8,E=4.4,lamp=1)],                                                                                  # over sông Châu Đốc to Phú Hội
 [(4154,2261),(4247,2303),dict(k='post',H=6.0,E=4.0)],
 [(-3720,-2805),(-3755,-2899),dict(k='post',H=6.0,E=4.0)],[(-2744,50),(-2666,22),dict(k='post',H=5.6,E=4.0)],[(472,-1384),(416,-1441),dict(k='post',H=5.4,E=3.9)],
 [(2372,58),(2334,32),dict(k='post',H=4.9,E=3.7)],[(3892,1270),(3835,1321),dict(k='post',H=5.4,E=3.9)],[(3113,735),(3153,676),dict(k='post',H=5.4,E=3.9)],
 [(-3387,2275),(-3384,2337),dict(k='post',H=5.2,E=3.9)],[(-3098,2749),(-3037,2741),dict(k='post',H=5.2,E=3.9)],[(-2531,476),(-2582,474),dict(k='post',H=5.0,E=3.8)]]
T+=[[a,b,dict(k='post',H=4.3,E=3.7)] for a,b in [((-3783,-5377),(-3770,-5351)),((-2794,-3225),(-2778,-3192)),((-2949,-3172),(-2938,-3149)),((-966,-831),(-950,-853)),((-567,1557),(-552,1583)),
 ((-2882,1842),(-2910,1824)),((2910,1111),(2932,1099)),((3760,3910),(3781,3907)),((4073,4526),(4079,4525)),((3954,4544),(3962,4543)),((3722,4584),(3744,4578))]]
ss=lambda t:(lambda t:t*t*(3-2*t))(min(1,max(0,t)))
def cum(P):
    s=[0]
    for a,b in zip(P,P[1:]):s.append(s[-1]+math.dist(a[:2],b[:2]))
    return s
def proj(P,q):
    S=cum(P);b=(1e9,0)
    for i,(a,c) in enumerate(zip(P,P[1:])):
        dx,dz=c[0]-a[0],c[1]-a[1];l=dx*dx+dz*dz or 1;t=min(1,max(0,((q[0]-a[0])*dx+(q[1]-a[1])*dz)/l));b=min(b,(math.hypot(a[0]+dx*t-q[0],a[1]+dz*t-q[1]),S[i]+t*math.sqrt(l)))
    return b
def at(P,S,s):
    for i in range(len(P)-1):
        if s<=S[i+1]:
            t=(s-S[i])/((S[i+1]-S[i]) or 1);return[P[i][0]+(P[i+1][0]-P[i][0])*t,P[i][1]+(P[i+1][1]-P[i][1])*t]
    return P[-1][:2]
# Nguyễn Hữu Cảnh ends where it meets road 957 at the foot of the bridge (Google Maps); the mapped line ran on underneath it
M=next(r for r in R if '957' in (r['n'] or '') and proj(r['p'],(-1074,-371))[0]<6)
for r in R:
    if r['n']=='Nguyễn Hữu Cảnh' and proj(r['p'],(-1075,-374))[0]<8:
        P=r['p'];n=[i for i,p in enumerate(P) if math.dist(p[:2],(-1070,-360))<60 and proj(M['p'],p)[0]<5]
        if n:
            k=n[-1] if n[0]<len(P)/2 else n[0];r['p']=P[k:] if n[0]<len(P)/2 else P[:k+1];e=0 if n[0]<len(P)/2 else -1;S0=cum(M['p']);r['p'][e][:2]=[round(v,1) for v in at(M['p'],S0,proj(M['p'],P[k])[1])];print('Nguyễn Hữu Cảnh now starts at',r['p'][e][:2],'points',len(P),'->',len(r['p']))
# streets at the north foot, as Google Maps has them: no loop under the bridge, the east street meets Tôn Thất Tùng clear of the ramp
near=lambda p,q,d:math.dist(p[:2],q)<d
for r in R:
    P=r['p']
    if r['c']!='residential' and r['c']!='service':continue
    if any(near(p,(-1138,-465),4) for p in P) and near(P[-1],(-1149,-481),4):r['p']=[p for p in P if not(p[0]>-1153 and near(p,(-1145,-472),16))];print('loop under the bridge removed',len(P),'->',len(r['p']))
    for e in(0,-1):
        if near(P[e],(-1149.1,-481),2) and r['n']=='Tôn Thất Tùng':P[e][:2]=[-1145.5,-485.8]
        if near(P[e],(-1161.7,-487.3),2) and r['c']=='service':r['p']=P[1:] if e==0 else P[:-1]
for r in R: # bridges the table does not know keep the ends found from the water
    if 'b0' not in r:
        S=cum(r['p']);v=[];o=None
        for i,p in enumerate(r['p']+[[0,0,0,0]]):
            if p[3] and o is None:o=i
            if not p[3] and o is not None:v.append([max(0,S[o]-(4 if i-1==o else 0)),min(S[-1],S[i-1]+(4 if i-1==o else 0)),max(3.7,max(q[2] for q in r['p'][o:i]))]);o=None
        r['b0']=v
    r['u']=[]
for a,b,q in T:
    m=((a[0]+b[0])/2,(a[1]+b[1])/2);r=min(R,key=lambda r:max(proj(r['p'],a)[0],proj(r['p'],b)[0],proj(r['p'],m)[0]));s,e=sorted((proj(r['p'],a)[1],proj(r['p'],b)[1]))
    assert proj(r["p"],m)[0]<11,(a,b);r['u'].append((s,e,q));
    if 'w' in q:r['w']=q['w']
    if 'ext' in q:
        x,y=q['ext'] if proj(r['p'],a)[1]<proj(r['p'],b)[1] else q['ext'][::-1];r['u'][-1]=(s-x,e+y,q)
for r in R:
    base=BASE.get(r['c'],2.75);P=r['p'];S=cum(P);L=S[-1];rest=[(s,e,dict(k='post',H=c,E=c)) for s,e,c in r['b0'] if not any(s<y+30 and e>x-30 for x,y,_ in r['u'])];U=sorted(r['u']+rest,key=lambda u:u[0]);r['b']=[]
    if not U:
        for p in P:p[2]=base;p[3]=0
        r.pop('b')
    else:
        cut=[]
        for s,e,q in U:n=max(1,round((e-s)/6));cut+=[s+(e-s)*i/n for i in range(n+1)]
        st=sorted([s for s in S if not any(x-3<s<y+3 for x,y,_ in U) or s in(0,L) and not any(abs(s-c)<.6 for c in cut)]+cut);N=[]
        for s in st:
            y=base;k=0
            for a,b,q in U:
                H,E=q['H'],q['E']
                if a-1e-6<=s<=b+1e-6:y=max(y,H-(H-E)*(2*(s-a)/(b-a)-1)**2);k=1
                else:
                    d=max(a-s,s-b);room=a if s<a else L-b;y=max(y,base+(E-base)*ss(1-d/max(12,(E-base)*13)))
            N.append([*(round(v,1) for v in at(P,S,s)),round(y,2),k])
        r['p']=N;S2=cum(N)
        for a,b,q in U:
            i=min(range(len(st)),key=lambda i:abs(st[i]-a));j=min(range(len(st)),key=lambda i:abs(st[i]-b));r['b'].append(dict(a=i,b=j,**{k:v for k,v in q.items() if k not in('H','E','w','ext')}))
        if any(q.get('asp') for *_,q in U):r['asp']=1
    r.pop('u')
# the older cable-stayed bridge beside Ton Duc Thang, with its own way up from the two streets (news photo)
def beside(P,u,d): # u metres from the west end of the new deck, d metres to its south side
    S=cum(P);a,b=at(P,S,max(0,min(S[-1],u-3))),at(P,S,max(0,min(S[-1],u+3)));l=math.dist(a,b) or 1;c=at(P,S,max(0,min(S[-1],u)));e=u-max(0,min(S[-1],u));tx,tz=(b[0]-a[0])/l,(b[1]-a[1])/l
    return [round(c[0]+tx*e-tz*d,1),round(c[1]+tz*e+tx*d,1)]
TD=min((r for r in R if r['c']!='footway'),key=lambda r:proj(r['p'],(-738,-1196))[0])['p'];TD=TD if TD[0][0]<TD[-1][0] else TD[::-1];TS=proj(TD,(-758.9,-1207.6))[1]
O=[[-766.6,-1207.6,3.0,0],[-762.6,-1206.1,3.5,0],[-758.9,-1204.8,4.0,1],[-753.9,-1202,4.4,1],[-748.8,-1199.1,4.7,1],[-743.8,-1196.4,4.85,1],[-738.8,-1193.6,4.85,1],[-733.8,-1190.8,4.7,1],[-728.8,-1187.9,4.4,1],[-723.8,-1185.1,4.0,1],[-719,-1182.2,3.5,0],[-713.6,-1179,2.95,0],[-707.6,-1175.9,2.7,0],[-698.6,-1174.3,2.75,0]]
for i,p in enumerate(O[:11]):p[:2]=beside(TD,TS+(i-2)*5.75+(0 if i>1 else (2-i)*1.2),4.4 if 1<i<10 else 5)
R.append(dict(c='footway',n='',w=1.25,p=O,x=1,b=[dict(a=2,b=9,k='stayed')]))
# a street that runs beside a raised road keeps clear of its walls
for r in R:
    if r['c']=='footway' or 'b' not in r or r['w']<3:continue
    B0=BASE.get(r['c'],2.75);up=[p for p in r['p'] if p[2]>B0+.45]
    for q in R:
        if q is r or q['c']=='footway':continue
        n=0
        for i in range(1,len(q['p'])-1):
            p=q['p'][i]
            if p[3] or not any(abs(p[0]-u[0])+abs(p[1]-u[1])<14 for u in up):continue
            j=min(range(len(r['p'])-1),key=lambda k:math.dist(r['p'][k][:2],p[:2]));a,b=r['p'][max(0,j-1)],r['p'][j+1];l=math.dist(a[:2],b[:2]);tx,tz=(b[0]-a[0])/l,(b[1]-a[1])/l
            c,d=q['p'][i-1],q['p'][i+1];m=math.dist(c[:2],d[:2]) or 1
            if r['p'][j][2]<B0+.45 or abs(((d[0]-c[0])*tx+(d[1]-c[1])*tz)/m)<.8:continue
            o=(p[0]-a[0])*-tz+(p[1]-a[1])*tx;need=r['w']+q['w']+.9
            if abs(o)<need:k=(need-abs(o))*(1 if o>0 else -1);p[0]=round(p[0]-tz*k,1);p[1]=round(p[1]+tx*k,1);n+=1
        if n:print('moved beside the ramp',q['n'] or q['c'],n,'points')
# where roads meet, neighbours share the higher level, as in bake.py; a point on a deck is never lifted
ends=[]
for r in R:
    for e in(0,-1):
        v=next((v for v in ends if math.dist(v[0][0]['p'][v[0][1]][:2],r['p'][e][:2])<1.3),None)
        if v is None:ends.append(v:=[])
        v.append((r,e))
for v in ends:
    top=max(r['p'][e][2] for r,e in v)
    for r,e in v:
        P=r['p'];d=top-P[e][2]
        if d<.05:continue
        o=P if e==0 else P[::-1];s=0
        for i,p in enumerate(o):
            if i:s+=math.dist(p[:2],o[i-1][:2])
            if i and p[3]:break
            p[2]=round(p[2]+d*ss(1-s/max(12,d*13)),2)
# a bridge that ends in the side of another road: that road rises to the deck, so no step is left in the crossing
for r in R:
    if r['c']=='footway':continue
    for e in(0,-1):
        x,z,y=r['p'][e][:3]
        for q in R:
            if q is r or q['c']=='footway':continue
            m,s0=proj(q['p'],(x,z))
            if m<1.5:
                S=cum(q['p']);i=min(range(len(S)),key=lambda i:abs(S[i]-s0));d=q['p'][i][2]-y
                if .12<d<2 and not r['p'][e][3]:
                    o=r['p'] if e==0 else r['p'][::-1];s=0
                    for n,p in enumerate(o):
                        if n:s+=math.dist(p[:2],o[n-1][:2])
                        if p[3]:break
                        p[2]=round(p[2]+d*ss(1-s/max(12,d*13)),2)
                    y=r['p'][e][2]
            if m>q['w']+1.5:continue
            Q=q['p'];S=cum(Q)
            if not 1<s0<S[-1]-1:continue
            i=min(range(len(S)),key=lambda i:abs(S[i]-s0));d=y-Q[i][2]
            if d<.12 or Q[i][3]:continue
            0 and print('crossing raised',(round(x),round(z)),round(d,2))
            for w,p in zip(S,Q):
                if not p[3]:p[2]=round(max(p[2],p[2]+d*ss(1-max(0,abs(w-s0)-4)/max(12,d*13))),2)
G='web/data/places.json';Z=json.load(open(G))
for n,x,z in [('Cầu Đa Phước - Vĩnh Trường',3218,5135),('Cầu Tôn Đức Thắng',-738,-1200)]:
    q=next((p for p in Z if p['n']==n),None)
    if not q:q=dict(n=n,k='bridge');Z.append(q)
    w=min((p for r in R if r['c']!='footway' for p in r['p'] if p[3]),key=lambda p:math.hypot(p[0]-x,p[1]-z));q.update({**{k:v for k,v in next(p for p in Z if p['n']=='Cầu Vĩnh Trường').items() if k not in('n','x','z','r','off','q')},'n':n,'x':w[0],'z':w[1]})
    w=min((p for r in R if r['c']!='footway' for p in r['p'] if not p[3]),key=lambda p:math.hypot(p[0]-w[0],p[1]-w[1]));q['r']=w[:2]
for p in Z: # the two older pins move onto the new decks
    if p['k']=='bridge':
        w=min((p2 for r in R for p2 in r['p'] if p2[3]),key=lambda q:math.hypot(q[0]-p['x'],q[1]-p['z']));p['x'],p['z']=w[0],w[1]
json.dump(Z,open(G,'w'),ensure_ascii=False,separators=(',',':'))
json.dump(R,open(F,'w'),ensure_ascii=False,separators=(',',':'))
print('bridges',sum(len(r.get('b',[])) for r in R))
for r in R:
    for b in r.get('b',[]):
        P=r['p'][b['a']:b['b']+1];g=max(abs(q[2]-p[2])/max(.5,math.dist(p[:2],q[:2])) for p,q in zip(r['p'],r['p'][1:]));print(b.get('n') or r['n'] or '-',b['k'],P[0][:2],round(cum(P)[-1]),'m, top',max(p[2] for p in P),'steepest',round(g*100),'%')
