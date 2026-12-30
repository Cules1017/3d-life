# Run after bake.py, before bridges.py. Keeps the building numbers that the game code refers to, puts houses back on their mapped footprint now that
# the roads are right, lays out the block round Nhà Vườn Văn Nhân from the satellite picture, and adds places seen on Google Maps on 2026-12-29.
# usage: merge.py OLD_buildings.json OLD_roads.json OLD_places.json   (the files of the previous version, before bridges.py)
import json,math,sys
import numpy as np
from scipy.spatial import cKDTree
OB,OR,OP=[json.load(open(p)) for p in sys.argv[1:4]];W='web/data/';NB=json.load(open(W+'buildings.json'));NR=json.load(open(W+'roads.json'));FIX=json.load(open('tools/align/road_fix.json'))
n0=len(OB);IDS=json.load(open('data/building_ids.json'));assert len(IDS)==len(NB)
key=lambda b:(b[2],b[3],b[4]);from collections import defaultdict
K=defaultdict(list)
for i,b in enumerate(IDS):K[tuple(b[1:4])].append(i)
used=set();out=[];lost=0;mv=[]
for b in OB:
    c=[(math.hypot(b[0]-NB[i][0],b[1]-NB[i][1]),i) for i in K[key(b)] if i not in used];c=min(c) if c else None
    if c and c[0]<130:
        i=c[1];used.add(i);q=list(NB[i]);q[6]=b[6];q[8]=b[8];q[7]=b[7] if b[6]>=4 else q[7];out.append(q);mv.append(c[0]/10)
    else:out.append([b[0],b[1],0,0,0,0,0,0,0]);lost+=1
new=[i for i in range(len(NB)) if i not in used and not(abs(NB[i][0])<220 and abs(NB[i][1])<190)];out+=[NB[i] for i in new]
print('kept',n0-lost,'dropped',lost,'back on the map',len(new),'moved >1 m',sum(m>1 for m in mv),'>3 m',sum(m>3 for m in mv))
hand=[18760,19479,5148,19093,5225,5226,5266,5267,17369,17370,17372,17571,17576,19021,19022,19045,19060,19063,19087,19120,19123,19124,19125,19551,4978,4981,15140,19559,19556,19555,19540,19561,19083,19033,3148,9236,8655]
for i in hand:
    if not out[i][2]:out[i]=OB[i];print('hand-built kept in place',i,OB[i][:4])
    else:out[i][7]=OB[i][7]
# ---------- the block round the garden house, read off the satellite picture: x0,z0,x1,z1,type,front(0 east,1 south,2 west,3 north),tint(4 grey tin,5 bright red tile,6 pale green tin,1 brown),height
BL='''58.5 -43.2 68.5 -39.3 0 0 4 4|69.5 -43.2 90.5 -40.6 0 1 1 3.8|91 -43.2 98 -39.3 0 0 4 4.6|79.8 -39.2 97 -33.8 0 0 4 4.8|71 -39 79.2 -35 0 0 4 3.8|80.5 -33.1 96.5 -30 0 0 4 4.2
73 -29.4 91.8 -25.2 0 0 4 4.6|92.3 -29.4 99 -25.1 0 0 6 4.6|69 -24.7 86.2 -19.3 0 0 4 4.8|87 -24.2 100 -19.6 0 0 4 4.8|57 -23.6 67.2 -18.9 0 0 4 4.2|62.5 -18.7 84.6 -14.7 0 0 4 4.4|65.5 -13.7 86.2 -9.4 0 0 4 4.4|86.6 -13.9 91.8 -11 0 0 6 3
30.5 -27.2 52.5 -19 0 2 4 4.6|52.9 -28 56.5 -24 0 0 5 3.6|4 -27.4 20 -19.9 0 0 5 5.2|-7 -31 -3 -26.5 0 1 4 2.8|28.5 -34 32.5 -30.2 0 1 5 3.2|23.2 -15 27.4 -10.2 0 0 5 3.2
54 -6 63.5 -.8 0 0 4 4.2|67.3 -4.4 70.2 .6 0 0 4 4|70.6 -4.6 81.5 .6 0 0 1 4|66.8 1 81.3 4.8 0 0 4 4|85 1.2 94.3 5.1 0 0 1 4|69.5 9.3 83.5 14.6 0 0 4 4.4|57 25.2 77.3 29.7 0 0 4 4.4|78 24.9 88 29.7 0 0 4 4.6|57 30.2 75.4 34.8 0 0 4 4.4|62 35.3 76.5 40.8 0 0 1 4.2|50.5 41.6 60 44.7 0 1 1 3.2
56 45.2 72.3 54.4 2 0 0 7|26.5 45.2 52.8 48.8 0 1 4 4|26.5 49.1 37 55 0 1 4 4.2|57.8 55.6 79 59 0 0 4 4.2|46 59.4 67.5 66 2 0 0 6.6|68.3 61 79 65.2 0 0 4 4.4|41.5 60.5 45.4 65 0 0 2 3
119.8 -59.3 142 -54.4 0 2 6 5|116.8 -53.8 126 -45.4 0 2 4 5|127 -53.9 141 -45.2 0 2 4 4.8|120 -44.4 144 -35.6 0 2 4 5.2|113.4 -34.3 121.8 -30.2 0 2 4 4.4|122.5 -34.5 138 -30.4 0 2 4 4.6|113 -29.7 116.8 -24.2 0 2 6 4|117.3 -29.5 133 -24.7 0 2 4 4.6|122.6 -24.2 134 -17 0 2 4 4.6
109.2 -12.2 121.8 -4.5 0 2 4 4.8|122.3 -12 130 -5 0 2 4 4.4|110 -4 128.5 -.2 0 2 4 4.2|112.5 .4 123.7 4.7 0 2 4 4.2|102.4 16 119.3 25.3 0 2 4 5|101.4 25.8 129 35.2 0 2 4 5.2|98.4 37.5 104.5 45.8 0 2 1 4'''
blk=[]
for s in BL.replace('\n','|').split('|'):
    x0,z0,x1,z1,t,f,ti,h=map(float,s.split());blk.append([round((x0+x1)*5),round((z0+z1)*5),round((x1-x0)*10),round((z1-z0)*10),0,round(h*10),int(t),int(f),int(ti)])
blk+=[[288,112,82,76,360,40,0,2,1],[318,186,86,48,150,38,0,3,1],[370,-3,36,42,300,30,0,1,4]]
inb=lambda x,z:-25<x<100 and -46.3<z<70 and not(-25<x<24 and z>25) or 100<=x<131 and -60<z<47
nd=0
for i,b in enumerate(out):
    if i not in hand and b[2] and inb(b[0]/10,b[1]/10):out[i]=[b[0],b[1],0,0,0,0,0,0,0];nd+=1
out+=blk;print('garden block: removed',nd,'laid out',len(blk))
# ---------- places
old=np.array([p[:2] for r in OR for p in r['p']],float);sh=np.array([q for f in FIX for q in f],float)-old[:sum(len(f) for f in FIX)];T=cKDTree(old[:len(sh)])
def shift(x,z):
    d,i=T.query([x,z],k=3);w=1/(d+.5);w=w/w.sum();return float((sh[i,0]*w).sum()),float((sh[i,1]*w).sum()),float(d[0])
RP=np.array([p[:2] for r in NR if r['c']!='footway' for p in r['p'] if not p[3]],float);RT=cKDTree(RP);near=lambda x,z:[float(v) for v in RP[RT.query([x,z])[1]]]
import shapely
from shapely import STRtree
RL=[shapely.LineString([p[:2] for p in r['p']]).buffer(r['w']+.15,cap_style='flat') for r in NR if r['c']!='footway'];RT2=STRtree(RL)
def rect(b):
    c,s,h,w=math.cos(b[4]/1000),math.sin(b[4]/1000),b[2]/20,b[3]/20;return shapely.Polygon([(b[0]/10+u*c-v*s,b[1]/10+u*s+v*c) for u,v in((-h,-w),(h,-w),(h,w),(-h,w))])
nf=0
for i,b in enumerate(out):
    if not b[2] or i in hand:continue
    q=rect(b)
    if any(q.intersects(RL[j]) for j in RT2.query(q)):out[i]=fit(b);nf+=1
TEMPLE=True;print('houses fitted beside the road',nf)
out[5226]=out[5226][:1]+[out[5226][1]-10,out[5226][2],82]+out[5226][4:] # south wing of the school: 8.2 m deep on the satellite picture, the lane runs along it
P=OP;taken=set(hand)
def fit(b,mg=.9): # a house kept by hand gives way to the road: smaller first, then a step back
    b=list(b);x0,z0,L0,W0=b[:4];c,s=math.cos(b[4]/1000),math.sin(b[4]/1000);seg=[(p,q,r['w']) for r in NR if r['c']!='footway' for p,q in zip(r['p'],r['p'][1:]) if math.dist(p[:2],(x0/10,z0/10))<60]
    def bad(b):
        n=0;X=Z=0
        for i in range(-6,7):
            for j in range(-6,7):
                if max(abs(i),abs(j))<6:continue
                u,v=i/6*b[2]/20,j/6*b[3]/20;x,z=b[0]/10+u*c-v*s,b[1]/10+u*s+v*c
                for p,q,w in seg:
                    dx,dz=q[0]-p[0],q[1]-p[1];t=min(1,max(0,((x-p[0])*dx+(z-p[1])*dz)/(dx*dx+dz*dz or 1)));ex,ez=x-p[0]-t*dx,z-p[1]-t*dz
                    if math.hypot(ex,ez)<w+mg:n+=1;break
        return n
    for k in(1,.92,.85,.78,.7,.62,.55,.48,.42):
        for d in(0,1,2,3,4,6,8):
            for q in range(8 if d else 1):
                b[0],b[1],b[2],b[3]=round(x0+d*10*math.cos(q*.7854)),round(z0+d*10*math.sin(q*.7854)),round(L0*k),round(W0*k)
                if not bad(b):return b
    return [x0,z0,L0,W0]+b[4:]
for p in P:
    if p.get('b') is not None:
        i=p['b'];taken.add(i)
        if not out[i][2]:out[i]=fit(OB[i]);print('place kept',p['n'],OB[i][:4],out[i][:4])
        if abs(p['x']-OB[i][0]/10)<.2 and abs(p['z']-OB[i][1]/10)<.2:p['x'],p['z']=out[i][0]/10,out[i][1]/10
    elif p['k']=='bridge':
        a,b,_=shift(p['x'],p['z']);p['x']=round(p['x']+a,1);p['z']=round(p['z']+b,1)
    if p.get('r'):
        d=min(math.dist(p['r'],q[:2]) for r in OR if r['c']!='footway' for q in r['p'])
        if d<.3:p['r']=near(*p['r'])
        else:a,b,q=shift(*p['r']);p['r']=[round(p['r'][0]+a,1),round(p['r'][1]+b,1)] if q<25 else p['r']
PAL=[('#1f7a56','#ffffff','#eaf0e6'),('#b3161c','#ffe45a','#f3e2c0'),('#1b50c4','#ffffff','#eef2f8'),('#6a4326','#ffe9b8','#e4d8c2'),('#d5642a','#ffffff','#f4e4cc'),('#8a2a5a','#ffffff','#f6e9ee'),('#2b2f33','#f0c630','#e6e2d8'),('#1f6f8a','#ffffff','#dbe6e6'),('#4f9a3c','#ffffff','#eef3e2'),('#a3211b','#ffd766','#f1e2c4')]
# view centre x, view centre z, zoom, scale and offset of the picture the pixels were read from; then: pixel x, pixel y (centre of the marker), name, what it sells
G=[((-300,-1150,18,1,0,0),'''161 222 Lê An Babyshop|cloth;525 210 Cafe Hữu Tín|cafe;513 303 Bông Cake & Drink 2|cafe;301 343 Chợ nông sản An Phú|fruit;853 325 Nhà thuốc Bình Dân|drug;870 266 Studio Thanh Huyền|wed;1005 199 Cửa hàng Ba Kiên|gro;1046 275 F88 An Phú|bank;818 415 Quán phở 994|eat;195 602 Mì cay Yagami|eat;448 616 Cafe Hoa Sứ|cafe;537 645 Salon tóc Thanh Nhã|cloth;504 690 Bún cua An Phú|eat;186 915 Hoa kiểng Thành Công|flower;159 984 Cà phê võng Thiên Kim|cafe;1221 867 Phi Coffee|cafe;1194 470 Trường mầm non thị trấn|gov;1075 879 Trụ sở thị trấn An Phú|gov'''),
((-300,-1750,18,1,0,0),'''100 112 XN Điện Nước An Phú|gov;377 267 Nội thất Tiến Trí|tech;389 424 Xét nghiệm Chí Tín|drug;244 661 Tạp hóa Kim Phụng|gro;700 674 Bia nước ngọt Thanh Trúc|gro;323 766 Cafe Cội Nguồn|cafe;176 792 May An Phú Garments|part;133 891 Thẩm mỹ viện Huyền Trân|cloth;264 927 Lẩu gà lá é|eat;1245 286 Sửa xe Hưng|moto;1276 273 VTNN Thu Khoa|feed;1285 337 Quầy thuốc Tâm An|drug;1276 478 Trà sữa sinh tố An An|cafe'''),
((-300,-550,18,1,0,0),'''1305 73 Xe máy Mai Thảo|moto;1267 267 Nha khoa An Phú|drug;1361 450 Cá cảnh Tân Phát|gro;1390 500 Vi tính Cao Thiên|tech;1385 563 Xe máy Kim Châu 3|moto;1398 767 Cafe võng Nguyễn Anh|cafe'''),
((100,50,18,1,0,0),'''668 335 Tiệm Trà Én|cafe;704 298 HANA SPA|cloth;706 335 Sửa xe Đức Thắng|moto;684 431 VTNN Văn Út|feed;685 420 Hayin Make Up|cloth;624 471 Nhà nghỉ Kim Ngân|hotel;678 754 SPX Express|part;655 968 Lẩu bò Công Tài|eat'''),
((-1100,-1150,18,1,0,0),'''1213 401 Quán Nhớ Mãi|eat;1213 448 Suri Suri Cafe bờ kênh|cafe;972 571 TT Giáo dục nghề nghiệp|gov;1081 718 Gà quay Hưng Phát|cart;903 841 TT Chính trị An Phú|gov;1276 704 Mầm non Đàn Tôi|gov'''),
((-1100,-550,18,1,0,0),'''639 317 TT Văn hóa Thể thao|gov;736 335 NH Chính sách xã hội|bank;407 381 Thực phẩm Thành Quy|gro;497 442 Vựa cá Hồ Nương|feed;622 577 Hai Nồ Barbershop|cloth;1087 430 Nhà thờ An Phú|church;1162 389 Quán Hưng Phát 79|eat;325 761 Nail Tóc Mỹ Nhân|cloth;401 863 Rửa xe Lý Tưởng|moto;772 935 Tạp hóa Văn Nới|gro'''),
((-2700,800,17,1,0,0),'''529 407 Trạm Y tế Vĩnh Hội Đông|gov;472 465 Đình thần Vĩnh Hội Đông|pagoda;441 567 Long Châu Vĩnh Hội Đông|drug;487 848 Vựa mắm Út Đậm|feed;516 963 Vựa gạo Cẩm Hằng|feed;288 680 Trà sữa Đa Đa|cafe;1360 346 Tạp hóa Diễm Khanh|gro;225 549 Vựa tôm Hà Nhúng|feed;1199 209 Chùa Cô|pagoda;263 445 Cửa khẩu Vĩnh Hội Đông|gov'''),
((-1900,-900,17,1,0,0),'''400 220 Yamaha Phú Hội|moto;569 308 Phú Hội Ink Tattoo|cloth;636 413 Thuốc tây Lê Văn Giang|drug;632 473 Nhà văn hóa Phú Hội|gov;714 222 Bác sĩ Phúc|drug;1061 552 Cafe võng Hải Đăng|cafe'''),
((700,900,17,1,0,0),'''193 115 Nhà nghỉ Đăng Khoa|hotel;275 368 Bia nước ngọt Huỳnh Diệu|gro;298 450 Nội thất Lâm Oanh|tech;497 422 ĐTDĐ Lê Nam|tech;500 455 Huy Barber|cloth;310 594 Mì cay Ba Báo|eat;499 597 Spa Anh Thư|cloth;516 647 VTNN Hoàng Mến|feed;324 769 Trạm Y tế thị trấn|gov;123 861 Cafe Gió Mới|cafe;416 895 Điện lạnh Thiên Hào|tech'''),
((600,-1900,17,1,0,0),'''294 625 Cây xăng Vĩnh Lộc|gas;341 681 Nước mắm Tư Duyên|feed;385 707 Gas gạo Hoàng Vinh|feed;293 752 VLXD Út Viên|yard;349 784 Bún cua Dì Niềm|eat;435 879 Chợ Vĩnh Lợi|market;1194 527 Cafe 3 Muốn|cafe;597 919 Nước mía sinh tố Vĩnh Lợi|cafe'''),
((1900,3500,17,1,0,0),'''263 125 VTNN Thanh Phong|feed;376 291 Tiệm tóc Minh Đô|cloth;522 517 VTNN Hoàng Nhứt|feed;538 604 Quán Nam Sông Hậu|eat;652 676 Cafe võng Thùy Dương|cafe;814 818 Garage Minh Thuận|moto;879 545 VLXD Thủ Ngọc|yard;936 1007 Coffee Ngọc Trinh|cafe'''),
((-1300,1000,17,.7018,4,4),'''609 163 Cà phê Út Biển|cafe;825 466 Tiểu học B An Phú|gov;775 401 Xôi Cô Cúc|cart;832 527 Cà phê Ven|cafe;880 571 Garage An Nhiên|moto'''),
((2300,1200,17,.7018,1012,4),'''1297 182 B.B Ăn Vặt|eat;1376 261 Shop Ngọc Trinh|cloth;1442 351 VTNN Phúc Thảo|feed;1498 451 UBND xã Vĩnh Hậu|gov;1520 451 Nhà văn hóa Vĩnh Trường|gov;1641 594 Tạp hóa Trúc Loan|gro'''),
((850,2200,17,.7018,4,735),'''447 748 Quán cơm Huỳnh Như|eat;500 842 Tạp hóa Xuân Thùy|gro;584 975 VTNN Ba Phụng|feed;656 989 777 Khu ăn nhậu|eat;679 1088 Chùa An Lạc|pagoda;700 1137 VTNN Hữu Tuấn|feed;515 1125 Tiểu học B Thị trấn|gov;540 1176 Tiệm tóc Mỹ An|cloth;605 1243 Nhà trọ Đăng Khoa|hotel;322 838 Ngọc Thảo Nails|cloth;822 1304 Tí Ơi|cafe'''),
((-1500,-3600,17,.7018,1012,735),'''1609 923 Trạm xăng Tỷ Nhỏ|gas;1664 976 Photo Ngọc Châu|tech;1754 1128 Tạp hóa Ba Triều|gro;1582 1209 Thuốc nam Phước Hưng|drug;1627 1320 Trái cây Hoàng Trang|fruit;1861 1347 Bia lạnh Xuân|gro;1604 774 Đồ gỗ Tùng Hoa|yard;1392 973 Tiểu học Phước Hưng|gov;1436 867 Du lịch Tấn Thành|bus;1783 932 Điện tử Anh Văn|tech'''),
((-1250,1900,17,.7018,4,4),'''47 311 Đình thần An Hòa|pagoda;812 516 VTNN Thành Phê 3|feed;608 494 Cà phê Kim Nhanh|cafe;569 576 VTNN Hoàng Huy|feed;561 613 Sửa xe Ngọc Thạch|moto;510 187 Thịt heo Mỹ Hạnh|cart;603 164 Tiểu học B Vĩnh Hội Đông|gov'''),
((900,-350,17,.7018,1012,4),'''1296 322 Chùa Vĩnh Bửu|pagoda;1526 464 Sửa xe Phát|moto;1591 528 Rửa xe Thanh Tuấn|moto;1748 136 Tạp hóa Chính Giàu|gro'''),
((3000,4700,17,.7018,4,735),'''397 1177 VTNN Tiến Đạt|feed;361 1134 Phòng răng Phương|drug;516 1078 Masjid Ar-Rohmah|mosque;538 1102 Thịt bò Saleh|cart;729 1147 Tạp hóa Pha Ty Mah|gro;775 1152 Shop Ta Quơ|cloth;700 1279 Điện gia dụng Út Gừng|tech;567 1370 Cà phê Hoàng Bách|cafe;794 1085 Surau Rahim|mosque;360 1102 Elly Vy|cafe;151 865 Hớt tóc Lý Hoài|cloth;171 902 Cẩm Vi Makeup|cloth'''),
((-2500,-3300,17,.7018,1012,735),'''1246 1216 VTNN Trần Văn Ao|feed;1353 1224 Tiệc cưới Trà Thái Nguyên|wed;1322 1146 Nail Ngọc Giàu|cloth;1270 1274 Văn phòng ấp Phước Khánh|gov''')]
XZ=np.array([b[:2] for b in out],float)/10;BT=cKDTree(XZ);have={p['n'] for p in P};cnt=0;skip=[]
FOOD={'eat','cafe','cart'};WANT=dict(gov=110,pagoda=110,church=110,mosque=110,market=200,hotel=110)
for (X,Z,z,s,ox,oy),L in G:
    m=156543.03*math.cos(math.radians(10.8036))/2**z
    for t in L.split(';'):
        a,b,rest=t.split(' ',2);n,k=rest.split('|');x=X+((float(a)-ox)/s-675)*m;y=Z+((float(b)-oy)/s+13-480)*m;best=None
        if n in have:continue
        want=WANT.get(k,40)
        for i in BT.query_ball_point([x,y],45):
            B=out[i]
            if i in taken or not B[2] or B[6]>=4 and k!='gov':continue
            ar=B[2]*B[3]/100;d=math.hypot(B[0]/10-x,B[1]/10-y);q=max(0,d-math.sqrt(ar)/2)+max(0,want-ar)*(.25 if want>50 else .4)+.35*RT.query([B[0]/10,B[1]/10])[0]*(want<60)
            if min(B[2],B[3])<30:q+=12
            if best is None or q<best[0]:best=(q,i,d)
        if not best or best[2]>40:skip.append(n);continue
        i=best[1];taken.add(i);B=out[i];d=dict(n=n,k='food' if k in FOOD else k if k in('gov','pagoda','market','church','mosque') else 'shop',x=B[0]/10,z=B[1]/10,c=0,b=i,g=1,r=near(B[0]/10,B[1]/10))
        ty=dict(gov=8,pagoda=6,market=7).get(k);B[6]=ty if ty else 0 if B[6]==1 else B[6]
        if k in('church','mosque'):B[6]=6
        if k not in('gov','pagoda','market','church','mosque'):d['s']=[k,*PAL[(i*7+len(n))%10]]
        P.append(d);cnt+=1
print('places added',cnt,'skipped',skip,'total',len(P))
for p in P: # temples have steps and towers in front
    if p['k'] in('pagoda','church','mosque') and p.get('b') is not None:
        o=out[p['b']]
        if p['n']=='Thánh thất An Phú':out[p['b']]=[o[0]-34,o[1]+16]+o[2:];continue
        n=fit(o,3.4 if p['k']=='pagoda' else 2.4)
        if n!=o:print('temple stepped back',p['n'],o[:4],n[:4]);out[p['b']]=n
wr=lambda f,L:open(W+f,'w').write('[\n'+',\n'.join(json.dumps(q,ensure_ascii=False,separators=(',',':')) for q in L)+'\n]')
wr('buildings.json',out);wr('places.json',P);print('buildings',len(out))
