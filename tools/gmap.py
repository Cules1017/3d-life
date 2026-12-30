# Adds the places that Google Maps shows (checked December 2026) and the game did not have yet. Every one is tied to a real mapped building next to its pin.
# Run once from the project folder: python3 tools/gmap.py
import json, math, re, glob
D = 'web/data/'; B = json.load(open(D + 'buildings.json')); P = json.load(open(D + 'places.json')); R = json.load(open(D + 'roads.json'))
C = {'gas1': ['gas', '#1b50c4', '#ffffff', '#eef2f8'], 'gas2': ['gas', '#a3211b', '#ffd766', '#f1e2c4'], 'plx': ['gas', '#1f5fb8', '#ff8a1e', '#eef2f8'], 'sac': ['sac', '#0f8f86', '#ffffff', '#e9eef0'], 'bus': ['bus', '#23508f', '#ffffff', '#eaf0e6'],
     'vtb': ['bank', '#0f5fa8', '#ffffff', '#e8eef4'], 'lpb': ['bank', '#e8721c', '#ffffff', '#f6efe8'], 'exim': ['bank', '#1a6fb8', '#ffffff', '#e8eef4'], 'msb': ['bank', '#f05a1e', '#ffffff', '#f4eee8'], 'kl': ['bank', '#1f4f9c', '#ffffff', '#e8ecf4'], 'bidv': ['bank', '#0b6b62', '#ffd54a', '#e6efec'],
     'bhx': ['gro', '#1f9a4a', '#ffe600', '#eaf3e6'], 'gro': ['gro', '#c23a2a', '#ffffff', '#f0e8da'], 'drug': ['drug', '#1f8f5a', '#ffffff', '#eef4f0'], 'drug2': ['drug', '#2068b8', '#ffffff', '#eef2f8'], 'ank': ['drug', '#1b8f86', '#ffffff', '#e8f3f2'],
     'hotel': ['hotel', '#8a2a4a', '#ffe9b8', '#efe4d2'], 'hotel2': ['hotel', '#1f5f96', '#ffffff', '#e6ecf0'], 'ev': ['moto', '#1f7a56', '#ffffff', '#e6ece6'], 'ev2': ['moto', '#d0561a', '#ffffff', '#eee6dc'], 'fix': ['moto', '#33475a', '#ffd23f', '#d9dcde'],
     'tech': ['tech', '#1f7fd6', '#ffffff', '#e8eef4'], 'baby': ['tech', '#e0447c', '#ffffff', '#fbeef3'], 'feed': ['feed', '#2f7a34', '#ffe45a', '#e4e2cc'], 'car': ['bus', '#2f6fa8', '#ffffff', '#e8ecee']}
L = '''Trạm sạc xe điện An Phú|sac|-412|-1026|1
Xe khách Quang Huy|bus|-1671|-942|0
Du lịch Út Giỏi|car|140|-441|0
Cây xăng Thanh Liêm|gas1|-1074|296|0
Cây xăng Thu Vân|gas2|-1993|-1562|0
Cây xăng Trương Vũ|gas1|-573|-2006|0
Xăng dầu Tư Thưởng|gas2|128|-484|0
Petrolimex số 28|plx|509|1658|0
VietinBank|vtb|-400|-1423|0
LPBank An Phú|lpb|-506|-1177|0
Eximbank|exim|-189|-1143|0
MSB An Phú|msb|-144|-1081|0
Bách hóa XANH|bhx|-294|-1137|0
Nhà thuốc An Khang|ank|-292|-1140|0
Nhà thuốc Minh Uyên|drug|-462|-999|0
Nhà thuốc Giang Diễm|drug2|-361|-1123|0
Nhà thuốc Hoàng Mai|drug|-850|-608|0
Nhà thuốc Lâm Phương|drug2|-864|-669|0
Nhà thuốc Ngọc Huyền|drug|-171|-1426|0
Nhà thuốc Nhật Tân|drug2|-224|-1508|0
Nhà thuốc Trọng Hiếu|drug|-696|-784|0
Nhà thuốc Minh Phát|drug2|-56|-897|0
Quầy thuốc Vinh Phú|drug|992|-922|0
Thuốc tây Dương Quyền 1|drug2|-2976|946|0
Nhà thuốc Kiều Xuân|drug|-1009|1311|0
Thuốc tây Tú Trinh|drug2|-2683|1727|0
Nhà nghỉ Bình An|hotel|-673|-1069|0
Nhà nghỉ Kim My 1|hotel2|-641|-936|0
Nhà nghỉ Kim My 2|hotel2|-762|-2337|0
Nhà nghỉ Phú Hương|hotel|-264|-1432|0
Xe điện Nguyễn Cưng|ev|-277|-1134|0
Xe điện Thành Lợi|ev2|-649|-1150|0
Xe điện Sài Gòn 6|ev|145|-508|0
Xe điện Sài Gòn 6 (2)|ev|-71|-1239|0
XE ĐIỆN.CO|ev2|77|-828|0
Xe điện Phát Tài|ev2|57|-905|0
Sửa xe Hoàng Nam|fix|257|-1600|0
Sửa xe Minh Hiền|fix|3238|921|0
Mẹ và bé Hạnh Bích|baby|-601|-1260|0
Sữa Minh Duy|gro|-329|-1104|0
Mobifone An Phú|tech|-301|-1141|0
Đại lý bia Ngọc Ngân|gro|-2000|-1494|0
Đại lý Xuân Lan|feed|-1077|-461|0
VTNN Kim Ngân|feed|-3003|-3711|0
VTNN Phương Ngân|feed|4324|1836|0
Phân bón Vĩnh Lợi|feed|304|-1383|0
Tiểu học A Vĩnh Hội Đông|school|-2420|639|0
Tiểu học B Vĩnh Lộc|school|782|-1227|0
Tiểu học A Vĩnh Lộc|school|-1244|-4796|0
Tiểu học Vĩnh Lộc C|school|2252|-3994|0
Tiểu học A Vĩnh Trường|school|3869|3397|0
Tiểu học A Vĩnh Trường, cơ sở 2|school|1811|723|0
Tiểu học B Vĩnh Trường|school|2762|4311|0
Tiểu học A Vĩnh Hậu|school|4250|2857|0
Tiểu học B Vĩnh Hậu|school|3870|1381|0
Trường THCS Phú Hội|school|-3234|-3672|0
Trường THCS Vĩnh Trường|school|3863|3344|0
Mẫu giáo Vĩnh Hội Đông|school|-2871|1099|0
Mẫu giáo Vĩnh Trường|school|2203|1365|0
Mẫu giáo Vĩnh Hậu|school|3551|1538|0
Đội Thuế An Phú|gov|-298|-1601|0
Phật giáo Hòa Hảo An Phú|pagoda|-434|-1493|0
Chùa Phật Vĩnh Hội Đông|pagoda|-3181|780|0
Chùa Cô Phú Hội|pagoda|-1291|259|0
Đình Vĩnh Hậu|pagoda|3823|1347|0
Đình Cổ Túc|pagoda|4810|986|0'''
used = {p['b'] for p in P if 'b' in p} | {int(n) for f in glob.glob('web/js/*.js') for n in re.findall(r'(?<![\d.])(\d{3,5})(?![\d.])', open(f).read())}
polys = [p['poly'] for p in P if 'poly' in p]
def inside(q, x, z): return sum(((a[1] > z) != (b[1] > z)) and x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(q, q[1:] + q[:1])) % 2
seg = [(a, b, r['w']) for r in R if r['c'] != 'footway' for a, b in zip(r['p'], r['p'][1:]) if not (a[3] and b[3])]; HH = {b[0] // 1000 * 9973 + b[1] // 1000: [] for b in B}
for i, b in enumerate(B): HH[b[0] // 1000 * 9973 + b[1] // 1000].append(i)
def around(x, z, r): return [i for u in range(int((x - r) // 100), int((x + r) // 100) + 1) for v in range(int((z - r) // 100), int((z + r) // 100) + 1) for i in HH.get(u * 9973 + v, []) if math.hypot(B[i][0] / 10 - x, B[i][1] / 10 - z) < r]
def ob(i, x, z, m=0):
    b = B[i]; c, s = math.cos(b[4] / 1000), math.sin(b[4] / 1000); dx, dz = x - b[0] / 10, z - b[1] / 10; return abs(dx * c + dz * s) < b[2] / 20 + m and abs(-dx * s + dz * c) < b[3] / 20 + m
def dseg(x, z, S):
    m = 1e9
    for a, b, w in S:
        dx, dz = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz or 1))); m = min(m, math.hypot(x - a[0] - dx * t, z - a[1] - dz * t) - w)
    return m
add = []
for l in L.split('\n'):
    n, k, x, z, c = l.split('|'); x, z = int(x), int(z)
    if any(p['n'] == n for p in P): continue
    gas, kind = k in ('gas1', 'gas2', 'plx'), k if k in ('school', 'gov', 'pagoda') else 'station' if k == 'bus' else 'shop'; r = 110 if gas or kind in ('school', 'pagoda') else 70; S = [s for s in seg if math.hypot(s[0][0] - x, s[0][1] - z) < r + 90]; best = None; N = around(x, z, r + 40)
    for i in N:
        b = B[i]; X, Z = b[0] / 10, b[1] / 10; d = math.hypot(X - x, Z - z)
        if d > r or i in used or b[6] in (4, 5, 6, 7, 8) and kind != 'school' or any(inside(q, X, Z) for q in polys): continue
        if min(b[2], b[3]) < 40: continue
        for f in ([0, 1, 2, 3] if kind in ('shop', 'station') else [b[7]]):
            a = b[4] / 1000 + f * math.pi / 2; h, w = (b[2], b[3]) if f % 2 == 0 else (b[3], b[2]); h /= 20; w /= 20; ca, sa = math.cos(a), math.sin(a); fx, fz = X + ca * h, Z + sa * h; g = None
            for t in range(1, 40):
                if dseg(fx + ca * t, fz + sa * t, S) < 0: g = t; break
            if g is None and kind in ('shop', 'station'): continue
            bad = 0
            need = 11 if gas else 0
            if gas or k == 'sac':
                D_, W_ = (11, 4.5) if gas else (min(g, 5), 3)
                for u in range(1, int(D_) + 1):
                    for v in (-W_, 0, W_): bad += any(j != i and ob(j, fx + ca * u - sa * v, fz + sa * u + ca * v, .3) for j in N)
                if gas and (g < need or bad): bad += 8 if g < 9 else 2
                if k == 'sac': bad += 5 * (g < 4)
            else:
                for u in range(1, (g or 6)): bad += any(j != i and ob(j, fx + ca * u, fz + sa * u) for j in N)
            area = b[2] * b[3] / 100; s = d + (g or 25) * .5 + bad * 25 + (max(0, (260 if k == 'school' and n[:3] in ('Tiể', 'Trư') else 120) - area) * .25 if kind in ('school', 'pagoda') else max(0, 7 - 2 * w) * 6) + (40 if b[6] == 3 else 0)
            if best is None or s < best[0]: best = (s, i, f, d, g, bad, area)
    if not best: print('-- no building', n); continue
    s, i, f, d, g, bad, area = best; used.add(i); X, Z = B[i][0] / 10, B[i][1] / 10; q = min((p for a, b, _ in S for p in (a, b)), key=lambda p: math.hypot(p[0] - X, p[1] - Z), default=None)
    if not q: print('-- no road', n); continue
    if kind in ('school', 'pagoda', 'gov'): B[i][6] = {'school': 4, 'pagoda': 6, 'gov': 8}[kind]
    elif B[i][6] == 1: B[i][6] = 0
    if kind in ('shop', 'station'): B[i][7] = f
    e = dict(n=n, k=kind, x=X, z=Z, c=int(c), b=i, g=1, r=[q[0], q[1]])
    if k in C: e['s'] = C[k]
    P.append(e); add.append(n); print(f'{n:34} {d:5.0f} m from the pin, front {g}, blocked {bad}, {area:.0f} m2, road {math.hypot(q[0]-X,q[1]-Z):.0f} m')
# three schools of the first list: shown as schools, one of them moved to where Google Maps has it; two landings
road = lambda x, z: min((q for r in R if r['c'] != 'footway' for q in r['p']), key=lambda q: math.hypot(q[0] - x, q[1] - z))[:2]
for p in P:
    if p['n'] in ('Tiểu học B Vĩnh Hội Đông', 'Tiểu học B An Phú', 'Tiểu học B Thị trấn') and p['k'] == 'gov':
        p['k'] = 'school'
        if 'Đông' in p['n']:
            taken = {q.get('b') for q in P}; i = min((i for i, b in enumerate(B) if i not in taken and b[6] not in (4, 5, 6, 7, 8) and b[2] * b[3] / 100 > 90), key=lambda i: math.hypot(B[i][0] / 10 + 2972, B[i][1] / 10 - 1732))
            B[p['b']][6] = 0; p.update(b=i, x=B[i][0] / 10, z=B[i][1] / 10); p['r'] = road(p['x'], p['z'])
        B[p['b']][6] = 4
for n, x, z in [('Bến đò Dung Thăng', -2964, 1732), ('Bến đò Chùa Phật', -2998, 762)]:
    if not any(p['n'] == n for p in P): P.append(dict(n=n, k='ferry', x=x, z=z, c=1, r=road(x, z)))
open(D + 'places.json', 'w').write('[\n' + ',\n'.join(json.dumps(p, ensure_ascii=False, separators=(',', ':')) for p in P) + '\n]')
open(D + 'buildings.json', 'w').write('[\n' + ',\n'.join(json.dumps(b, separators=(',', ':')) for b in B) + '\n]'); print(len(add), 'added,', len(P), 'places')
