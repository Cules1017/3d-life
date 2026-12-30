# Curated named places. Each is pinned to its real coordinate and to the closest real building footprint.
# Listings that look like private homes, spam ads or wrong locations are left out on purpose.
import json,math
from shapely.geometry import shape,Point,Polygon
from shapely import affinity
L0,A0=105.093603,10.803557;MX,MZ=109348.,110610.
loc=lambda g:affinity.affine_transform(shape(g),[MX,0,0,-MZ,-L0*MX,A0*MZ])
nm=lambda f:(f['properties'].get('names') or {}).get('primary')
F=[f for n in('place','infrastructure','land_use') for f in json.load(open(f'data/raw/ov_{n}.geojson'))['features'] if nm(f)]
# source name (prefix match) -> shown name, kind, blurb, check-in?
T='''Chùa Hưng Sơn|Chùa Hưng Sơn|pagoda|1
Chùa Tây An|Chùa Tây An|pagoda|1
Chùa Vĩnh Phước Tự|Chùa Vĩnh Phước|pagoda|1
tháng thất An Phú|Thánh thất An Phú|pagoda|1
đình giao khẩu|Đình Giao Khẩu|pagoda|1
Chợ An Phú|Chợ An Phú|market|1
Chợ Vĩnh Hội Đông|Chợ Vĩnh Hội Đông|market|1
Trung Tâm Thương Mại AN PHÚ|Trung tâm thương mại An Phú|shop|0
Ủy Ban Nhân Dân Huyện An Phú|Ủy ban nhân dân An Phú|gov|1
Tòa Án Nhân Dân Huyện An Phú|Tòa án nhân dân An Phú|gov|0
Công An Huyện An Phú|Công an An Phú|gov|0
Bưu Điện An Phú|Bưu điện An Phú|gov|1
Quỹ Tín Dụng Nhân Dân An Phú|Quỹ tín dụng An Phú|gov|0
ĐỒN BiÊN PhÒNg|Đồn biên phòng Vĩnh Hội Đông|gov|1
Trường Trung học phổ thông An Phú|Trường THCS An Phú|school|1
Trường Trung học cơ sở An Phú|Trường học Thoại Ngọc Hầu|school|0
Tiểu học A An Phú|Trường Tiểu học A An Phú|school|0
TT Giáo dục thường xuyên|Trung tâm GDTX An Phú|school|0
Trường THCS Vĩnh Hội Đông|Trường THCS Vĩnh Hội Đông|school|1
Trường Tiểu Học Phú Hội A|Trường Tiểu học A Phú Hội|school|1
Trường Tiểu Học B|Trường Tiểu học B|school|0
Trung tâm Y tế huyện An Phú|Trung tâm Y tế An Phú|hospital|1
Trạm Y Tế xã Vĩnh Trường|Trạm y tế Vĩnh Trường|hospital|1
Công viên huyện An Phú|Công viên An Phú|park|1
trạm xe hùng cường|Trạm xe Hùng Cường|station|1
trạm xe Huệ nghĩa|Trạm xe Huệ Nghĩa|station|0
Đò Vĩnh Lộc|Bến đò Vĩnh Lộc|ferry|1
Đò An Phú|Bến đò An Phú|ferry|1
B.đò chợt 3|Bến đò Chợt 3|ferry|1
bến đò xã .vĩnh lọc|Bến đò xã Vĩnh Lộc|ferry|1
cầu an phú|Cầu An Phú|bridge|1
cầu vĩnh trường|Cầu Vĩnh Trường|bridge|1
Nha may nuoc Đ phuoc|Nhà máy nước Đa Phước|gov|0
đài giản|Đài Giản|station|0
Trai cay minh dan|Trái cây Minh Dân|shop|0
Hoa và mâm quả An Phú|Hoa và mâm quả Ngọc Bông|shop|0
Trại Ăn Nhậu Ông Voi|Trại ăn nhậu Ông Voi|food|0
Quán Ăn Sân Vườn 68|Quán ăn Sân Vườn 68|food|1
Nhà Hàng Thủy Lộc|Nhà hàng Thủy Lộc|food|1
Quán Nhậu Dương Kha|Quán nhậu Dương Kha|food|0
Bánh Mì Ngọc Bích|Bánh mì Ngọc Bích|food|1
Rau Má Đậu Daisy|Rau má đậu Daisy|food|0
Trà sữa Mio|Trà sữa Mio|food|0
Trà Sữa Kỳ Duyên|Trà sữa Kỳ Duyên|food|0
Hồng Trà Ngô Gia|Hồng trà Ngô Gia|food|0
Win Coffee|Win Coffee|food|0
Rita Coffee|Rita Coffee|food|0
Coffee Gió Sông|Coffee Gió Sông|food|1
Cà Phê Thanh Duy|Cà phê Thanh Duy|food|0
Coffee 1992|Coffee 1992|food|1
Mì Rau Củ Thanh Phương|Mì rau củ Thanh Phương|food|0
Tiệm vàng Thanh Khang|Tiệm vàng Thanh Khang|shop|0
FPT Shop An Phú|FPT Shop|shop|0
Siêu thị Điện máy XANH|Điện máy XANH|shop|0
Nhà Thuốc FPT Long Châu|Nhà thuốc Long Châu|shop|0
Con Cưng|Con Cưng|shop|0
Sacombank|Sacombank|shop|0
Ngân Hàng Nông Nghiệp|Agribank An Phú|shop|0
VinFast Ngọc Yến|VinFast Ngọc Yến|shop|0
Shop Thời Trang Anh Đào|Thời trang Anh Đào|shop|0
New Life Gym|New Life Gym|shop|0
Studio Áo Cưới XUYÊN Á ÂU|Áo cưới Xuyên Á Âu|shop|0
VLXD Tám Bình|VLXD Tám Bình|shop|0
Đại Lý Thức Ăn LÊ VĂN CHÍ|Đại lý thức ăn Lê Văn Chí|shop|0
Huỳnh Hậu Mobile|Huỳnh Hậu Mobile|shop|0
Phụ Tùng ThanhVinh|Phụ tùng Thanh Vinh|shop|0
Karaoke nhã phương|Karaoke Nhã Phương|shop|0'''
path='web/data/buildings.json';B=json.load(open(path));B=[b[:9] for b in B];used=set();out=[dict(n='Nhà Vườn Văn Nhân',k='home',x=0,z=0,c=1)];miss=[]
roads=json.load(open('web/data/roads.json'));RP=[(p[0],p[1],p[2]) for r in roads if r['c']!='footway' for p in r['p'] if not p[3]]
K={'school':4,'hospital':5,'pagoda':6,'market':7,'gov':8}
for l in T.split('\n'):
    s,n,k,c=l.split('|');c_=[f for f in F if nm(f).lower().startswith(s.lower())]
    c_.sort(key=lambda f:(0 if 'Polygon' in f['geometry']['type'] else 1,-(f['properties'].get('confidence') or 0)))
    if not c_:miss.append(s);continue
    g=loc(c_[0]['geometry']);p=g.representative_point();x,z=p.x,p.y
    if math.hypot(x,z)>5000:miss.append(s+' (outside)');continue
    d=dict(n=n,k=k,x=round(x,1),z=round(z,1),c=int(c))
    if 'Polygon' in g.geom_type:
        g=max(getattr(g,'geoms',[g]),key=lambda q:q.area);d['poly']=[[round(a,1),round(b,1)] for a,b in g.simplify(1.5).exterior.coords]
        big=None
        for i,b in enumerate(B):
            if g.contains(Point(b[0]/10,b[1]/10)):
                b[6]=K[k];used.add(i)
                if big is None or b[2]*b[3]>B[big][2]*B[big][3]:big=i
        if big is not None:d['b']=big
    elif k not in('ferry','bridge','park'):
        want=dict(pagoda=90,market=250,gov=90,school=110,hospital=90).get(k,45);best=None
        for i,b in enumerate(B):
            if i in used:continue
            q=math.hypot(b[0]/10-x,b[1]/10-z);a=b[2]*b[3]/100
            if q<75:
                s_=q+max(0,want-a)*.35
                if best is None or s_<best[0]:best=(s_,i)
        if best:
            i=best[1];used.add(i);d['b']=i
            if k in K:B[i][6]=K[k]
            elif B[i][6]==1:B[i][6]=0
            d['x'],d['z']=B[i][0]/10,B[i][1]/10
    if k=='bridge': # snap onto the closest real bridge deck
        q=min((math.hypot(p[0]-x,p[1]-z),p) for r in roads for p in r['p'] if p[3]);d['x'],d['z']=q[1][0],q[1][1];d['off']=round(q[0])
    q=min(RP,key=lambda p:(p[0]-d['x'])**2+(p[1]-d['z'])**2);d['r']=[q[0],q[1]]
    out.append(d)
# the garden house gets its own hand-built compound: drop footprints that fall inside it
keep=[i for i,b in enumerate(B) if not(abs(b[0])<220 and abs(b[1])<190)];re={o:i for i,o in enumerate(keep)}
for d in out:
    if 'b' in d:
        if d['b'] in re:d['b']=re[d['b']]
        else:del d['b']
B=[B[i] for i in keep];q=min(RP,key=lambda p:p[0]**2+p[1]**2);out[0]['r']=[q[0],q[1]]
# OpenStreetMap has the school names wrong: a local player corrected them (the compound beside the garden house is the THCS,
# the THPT stands between Nguyễn Văn Cừ, Hồ Thị Kỷ, Nguyễn Thị Minh Khai and Lê Thị Hồng Gấm; the third one's name is unknown)
at=lambda u,v:[round(-714+u*math.cos(.845)-v*math.sin(.845),1),round(-880+u*math.sin(.845)+v*math.cos(.845),1)]
hs=[i for i,b in enumerate(B) if any(math.hypot(b[0]/10-x,b[1]/10-z)<1.5 for x,z in[(-776.8,-913.7),(-780,-881.5),(-755.8,-918.1),(-753.9,-889.4),(-751.3,-859.2),(-709.2,-936.6),(-740.9,-945.5)])]
for i in hs:B[i][6]=4
q=[at(-73.4,-55),at(-4.2,-55),at(-4.2,63.5),at(-73.4,63.5)];c=at(-32,3)
out.insert([d['n'] for d in out].index('Trường THCS An Phú'),dict(n='Trường THPT An Phú',k='school',x=c[0],z=c[1],c=1,poly=q+[q[0]],b=max(hs,key=lambda i:B[i][2]),r=at(0,-5)))
open('web/data/buildings.json','w').write('[\n'+',\n'.join(json.dumps(b,separators=(',',':')) for b in B)+'\n]')
open('web/data/places.json','w').write('[\n'+',\n'.join(json.dumps(d,ensure_ascii=False,separators=(',',':')) for d in out)+'\n]')
print(len(out),'places; missing',miss,'buildings',len(B));print('home road',out[0]['r'])
for d in out:
    if d['k'] in('school','hospital','bridge','ferry','market','pagoda','park'):print(d['n'],d['x'],d['z'],'poly' if 'poly' in d else '',d.get('off',''),[v/10 for v in B[d['b']][2:4]] if 'b' in d else 'NO BLD','road@',round(math.hypot(d['r'][0]-d['x'],d['r'][1]-d['z'])))
