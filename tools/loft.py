"""Bodywork from measured outlines: a car is an implicit solid (side outline x plan taper x tumblehome, wheel arches cut out),
meshed with surface nets, coloured by outlines traced in the side, front, rear and top view, and written in the format of tools/vehicles.py."""
import numpy as np, json, os
from PIL import Image, ImageDraw, ImageFont
F4 = np.float32
def smax(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.maximum(a, b) + h * h * k * .25
def smin(a, b, k): return -smax(-a, -b, k)
def curve(pts, s=.03):                              # through the points, corners softened over s metres
    p = np.array(sorted(pts), float); lo, hi = p[0, 0] - .5, p[-1, 0] + .5; t = np.arange(lo, hi, .004); v = np.interp(t, p[:, 0], p[:, 1])
    if s > 0: n = int(s * 3 / .004) + 1; w = np.exp(-.5 * (np.arange(-n, n + 1) * .004 / s) ** 2); w /= w.sum(); v = np.convolve(np.pad(v, n, 'edge'), w, 'valid')
    return lambda x: np.interp(x, t, v)
def inside(px, py, poly):                           # even-odd rule
    p = np.array(poly, float); r = np.zeros(px.shape, bool); bb = (px >= p[:, 0].min()) & (px <= p[:, 0].max()) & (py >= p[:, 1].min()) & (py <= p[:, 1].max())
    if not bb.any(): return r
    x, y = px[bb], py[bb]; q = np.zeros(x.shape, bool)
    for (x0, y0), (x1, y1) in zip(p, np.roll(p, -1, 0)):
        if y0 == y1: continue
        q ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    r[bb] = q; return r
def near_line(px, py, pts, w):
    d = np.full(px.shape, 9., F4); p = np.array(pts, float)
    for a, b in zip(p[:-1], p[1:]):
        e = b - a; t = np.clip(((px - a[0]) * e[0] + (py - a[1]) * e[1]) / max(e @ e, 1e-9), 0, 1); d = np.minimum(d, np.hypot(px - a[0] - t * e[0], py - a[1] - t * e[1]))
    return d < w / 2
def spline(pts, n=6):                               # Catmull-Rom through the points of a closed outline
    p = np.array(pts, float); out = []
    for i in range(len(p)):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % len(p)], p[(i + 2) % len(p)]
        for k in range(n): t = k / n; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out
#            colour sRGB, roughness, metal, takes the paint
MAT = dict(paint=((188, 188, 188), .26, .25, 1), white=((226, 228, 226), .3, .1, 0), black=((40, 41, 44), .52, 0, 0), gloss=((9, 10, 12), .12, 0, 0), glass=((14, 18, 21), .06, .05, 0), pane=((38, 45, 50), .06, .05, 0), rubber=((22, 22, 23), .88, 0, 0), under=((9, 9, 10), .95, 0, 0), chrome=((214, 216, 219), .16, 1, 0), alu=((196, 199, 203), .3, .9, 0), led=((250, 252, 255), .2, 0, 0), lamp=((150, 158, 166), .1, .55, 0), dlamp=((44, 48, 54), .1, .3, 0), red=((150, 14, 18), .14, 0, 0), dred=((70, 8, 12), .14, 0, 0), amber=((214, 118, 22), .2, 0, 0), gap=((16, 16, 17), .8, 0, 0), grey=((92, 95, 98), .55, 0, 0), silver=((160, 163, 166), .4, .5, 0), steel=((30, 31, 33), .45, .4, 0))
class Body:
    def __init__(s, name, top, front, rear, bot, half, belt, roof, wheels, planf=(.30, 2.6), planr=(.22, 3.), crown=.05, k=.09, ra=.4, zin=.5, extra=None, size=1024, ks=.05, waist=(0, .66, .16), wrap=False, big=None, tiles=()):
        s.n, s.T, s.F, s.R, s.B, s.W, s.belt, s.roof, s.w = name, top, front, rear, bot, half, belt, roof, wheels; s.pf, s.pr, s.crown, s.k, s.ra, s.zin, s.extra, s.S, s.ks = planf, planr, crown, k, ra, zin, extra, size, ks
        s.waist = waist; s.wrap = wrap; s.big = big; s.tiles = tiles; s.tr = []; s.creases = []; s.V = [[], [], [], []]; s.I = []; s.nv = 0; s.feat = []; s.mats = dict(MAT); s.sw = {}
    # ---- the solid. Half width at a height: full to the belt line, then leaning in to the roof edge
    def side(s, x, y): b = s.belt(x); return s.W(x) - np.maximum(0, y - b) * s.roof[0] - np.maximum(0, y - b) ** 2 * s.roof[1] - np.maximum(0, s.roof[2] - y) ** 2 * s.roof[3] - s.waist[0] * np.exp(-((y - s.waist[1]) / s.waist[2]) ** 2) * np.exp(-(x / 1.0) ** 4)
    def f0(s, P):
        x, y, z = P[..., 0], P[..., 1], np.abs(P[..., 2]); w = np.maximum(s.side(x, y), .05); q = np.clip(z / w, 0, 1.2); e = .01; T = s.T(x); dT = (s.T(x + e) - s.T(x - e)) / (2 * e); fF = s.F(y); dF = (s.F(y + e) - s.F(y - e)) / (2 * e); fR = s.R(y); dR = (s.R(y + e) - s.R(y - e)) / (2 * e)
        a = (y - T + s.crown * q ** 2.4) / np.sqrt(1 + np.minimum(dT * dT, 9)); b = (x - fF + s.pf[0] * q ** s.pf[1]) / np.sqrt(1 + np.minimum(dF * dF, 9)); c = (fR + s.pr[0] * q ** s.pr[1] - x) / np.sqrt(1 + np.minimum(dR * dR, 9)); d = z - w; g = s.B(x) - y
        r = smax(smax(np.maximum(a, np.maximum(b, c)), d, s.k), g, s.ks); return s.extra(P, r) if s.extra else r
    def f(s, P):
        r = s.f0(P); x, y, z = P[..., 0], P[..., 1], np.abs(P[..., 2])
        for i, w in enumerate(s.w): ra = s.ra[i] if isinstance(s.ra, (list, tuple)) else s.ra; r = np.maximum(r, -np.maximum(np.hypot(x - w[0], y - w[1]) - ra, s.zin - z))
        return r
    def grad(s, P, f=None):
        f = f or s.f0; e = .004; g = np.stack([f(P + np.eye(3)[i] * e) - f(P - np.eye(3)[i] * e) for i in range(3)], -1); return g / np.maximum(np.linalg.norm(g, axis=-1, keepdims=True), 1e-9)
    def ray(s, P, ax, lo, hi, n=26):                # where the surface lies along one axis, coming from outside
        a = np.full(P.shape[:-1], float(lo)); b = np.full(P.shape[:-1], float(hi)); st = np.linspace(hi, lo, 60); found = np.zeros(a.shape, bool); out = np.full(a.shape, float(lo)); Q = P.astype(float).copy(); prev = float(hi)
        for t in st:
            Q[..., ax] = t; q = (s.f0(Q) <= 0) & ~found; a[q] = t; b[q] = prev; found |= q; prev = t
        for _ in range(n): m = (a + b) / 2; Q[..., ax] = m; q = s.f0(Q) <= 0; a = np.where(q, m, a); b = np.where(q, b, m)
        return np.where(found, (a + b) / 2, out)
    def sz(s, x, y): x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); return s.ray(np.stack([x, y, 0 * x], -1), 2, .05, 1.6)
    # ---- meshes
    def add(s, P, N, U, I, wheel=0, paint=1): s.V[0].append(np.asarray(P, F4)); s.V[1].append(np.asarray(N, F4)); s.V[2].append(np.asarray(U, F4)); s.V[3].append(np.tile(np.array([wheel, 255 * paint, 0, 0], 'u1'), (len(P), 1))); s.I.append(np.asarray(I, int).reshape(-1, 3) + s.nv); s.nv += len(P)
    def both(s, P, N, U, I, wheel=0): s.add(P, N, U, I, wheel); m = np.array([1, 1, -1]); s.add(P * m, N * m, U, np.asarray(I).reshape(-1, 3)[:, ::-1], wheel)
    def nets(s, cell):
        lo = np.array([s.R(np.linspace(.1, 2, 90)).min() - .1, .05, -cell * 1.5]); hi = np.array([s.F(np.linspace(.1, 2, 90)).max() + .1, s.T(np.linspace(-9, 9, 900)).max() + .1, s.W(np.linspace(-9, 9, 900)).max() + .2]); n = np.ceil((hi - lo) / cell).astype(int) + 1
        G = np.stack(np.meshgrid(*[lo[i] + np.arange(n[i]) * cell for i in range(3)], indexing='ij'), -1); f = np.concatenate([s.f(G[i:i + 16]) for i in range(0, n[0], 16)]); acc = np.zeros(tuple(n - 1) + (3,)); cnt = np.zeros(tuple(n - 1))
        for ax in range(3):
            A = [slice(None)] * 3; Bq = [slice(None)] * 3; A[ax] = slice(0, -1); Bq[ax] = slice(1, None); a, b = f[tuple(A)], f[tuple(Bq)]; c = (a <= 0) != (b <= 0); ix = np.argwhere(c); t = (a[c] / (a[c] - b[c]))[:, None]; p = lo + ix * cell; p[:, ax] += t[:, 0] * cell; o = [i for i in range(3) if i != ax]
            for da in (0, -1):
                for db in (0, -1):
                    j = ix.copy(); j[:, o[0]] += da; j[:, o[1]] += db; k = ((j >= 0) & (j < n - 1)).all(1); np.add.at(acc, tuple(j[k].T), p[k]); np.add.at(cnt, tuple(j[k].T), 1)
        on = cnt > 0; vid = np.full(cnt.shape, -1); vid[on] = np.arange(on.sum()); P = acc[on] / cnt[on][:, None]; Q = []
        for ax in range(3):
            A = [slice(None)] * 3; Bq = [slice(None)] * 3; A[ax] = slice(0, -1); Bq[ax] = slice(1, None); a, b = f[tuple(A)], f[tuple(Bq)]; c = (a <= 0) != (b <= 0); ix = np.argwhere(c); o = [(ax + 1) % 3, (ax + 2) % 3]; ok = (ix[:, o[0]] > 0) & (ix[:, o[1]] > 0) & (ix[:, o[0]] < n[o[0]] - 1) & (ix[:, o[1]] < n[o[1]] - 1); ix = ix[ok]; sg = (a[c] <= 0)[ok]; q = []
            for da, db in ((-1, -1), (0, -1), (0, 0), (-1, 0)): j = ix.copy(); j[:, o[0]] += da; j[:, o[1]] += db; q.append(vid[tuple(j.T)])
            q = np.stack(q, 1); q = np.where(sg[:, None], q, q[:, ::-1]); Q.append(q)
        Q = np.concatenate(Q)
        for _ in range(4): e = .003; g = np.stack([(s.f(P + np.eye(3)[i] * e) - s.f(P - np.eye(3)[i] * e)) / (2 * e) for i in range(3)], -1); P = P - np.clip(s.f(P)[:, None] * g / np.maximum((g * g).sum(-1, keepdims=True), .3), -cell * .4, cell * .4)
        P[:, 2] = np.maximum(P[:, 2], 0); keep = (P[Q][:, :, 2] > 1e-6).any(1); Q = Q[keep]; return P, Q
    # ---- the sheet: side | top | front, rear, wheel, flat colours
    def layout(s, pts):
        x0, x1 = pts[:, 0].min() - .02, pts[:, 0].max() + .02; h = pts[:, 1].max() + .02; w = pts[:, 2].max() + .02; S = s.S; k = min((S - 8) / (x1 - x0), (S - 40) / (h * 2 + w)); s.px = k; s.x0, s.h, s.hw = x0, h, w; a = 4; b = a + int(h * k) + 6; c = b + int(w * k) + 6; s.reg = dict(side=(4, a, int((x1 - x0) * k), int(h * k)), top=(4, b, int((x1 - x0) * k), int(w * k)), front=(4, c, int(2 * w * k), int(h * k)), rear=(4 + int(2 * w * k) + 6, c, int(2 * w * k), int(h * k))); r = s.reg['rear']; s.wx = r[0] + r[2] + 6; s.wy = c; s.ws = min(S - s.wx - 6, 300, int(h * k) - 74 if S - s.wx < 300 else 300); s.pal = (s.wx, c + s.ws + 6); s.rk = dict.fromkeys(s.reg, 1); s.big and s.long()
    def long(s):
        k = s.px; S = s.S; L = s.reg['side'][2]; b = 4 + int(s.h * k) + 6; t = .4; c = b + int(s.hw * k * t) + 6; K = min(s.big, (S - c - 4) / (s.h * k)); w, h = int(2 * s.hw * k * K), int(s.h * k * K); s.reg = dict(side=(4, 4, L, int(s.h * k)), top=(4, b, int(L * t), int(s.hw * k * t)), front=(4, c, w, h), rear=(10 + w, c, w, h)); s.rk = dict(side=1, top=t, front=K, rear=K); s.wx = 16 + 2 * w; s.wy = c; s.ws = min(S - s.wx - 6, 190); y = b; x = int(L * t) + 12
        for w_, h_ in s.tiles: s.tr.append((x, y, w_, h_)); x += w_ + 6
        s.pal = (s.wx, c + s.ws + 6)
    def uv(s, reg, P):
        X, Y, W, H = s.reg[reg]; k = s.px * s.rk[reg]; x, y, z = P[:, 0], P[:, 1], P[:, 2]
        u, v = dict(side=(x - s.x0, s.h - y), top=(x - s.x0, np.abs(z)), front=(s.hw - z, s.h - y), rear=(z + s.hw, s.h - y))[reg]; return np.stack([(X + u * k) / s.S, (Y + v * k) / s.S], -1)
    def flat(s, mat):
        if mat not in s.sw: s.sw[mat] = len(s.sw)
        i = s.sw[mat]; n = max(1, (s.S - s.pal[0] - 4) // 18); return np.array([(s.pal[0] + i % n * 18 + 8) / s.S, (s.pal[1] + i // n * 18 + 8) / s.S])
    def body(s, cell=.03):
        P, Q = s.nets(cell); s.layout(P); N = s.grad(P, s.f); T = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]); c = P[T].mean(1); n = s.grad(c, s.f); arch = np.any([np.hypot(c[:, 0] - w[0], c[:, 1] - w[1]) < (s.ra[i] if isinstance(s.ra, (list, tuple)) else s.ra) + .12 for i, w in enumerate(s.w)], 0) & (c[:, 2] > s.zin - .12); inn = arch & (s.f0(c) < -.012); score = np.stack([np.abs(n[:, 2]) * 1.12, n[:, 1], n[:, 0], -n[:, 0], -n[:, 1]], 1); r = score.argmax(1); r[(r == 4) & (c[:, 1] > .9)] = np.where(c[(r == 4) & (c[:, 1] > .9), 0] < 0, 3, 2); r[inn] = 4
        for i, reg in enumerate(('side', 'top', 'front', 'rear', None)):
            t = T[r == i]
            if not len(t): continue
            v, j = np.unique(t, return_inverse=True); p, nn = P[v], N[v]; u = s.uv(reg, p) if reg else np.tile(s.flat('under'), (len(p), 1)); j = j.reshape(-1, 3)
            if reg in ('front', 'rear'): s.add(p, nn, u, j); m = np.array([1, 1, -1]); s.add(p * m, nn * m, s.uv(reg, p * m), j[:, ::-1])
            else: s.both(p, nn, u, j)
    def grid(s, P, mat, o, both=True, wheel=0, uv=None, closed=False):   # a sheet of points P[i, j], normals from its shape
        a, b = P.shape[:2]; du = np.gradient(P, axis=0); dv = np.gradient(P, axis=1)
        if closed: dv = (np.roll(P[:, :-1], -1, 1) - np.roll(P[:, :-1], 1, 1)); dv = np.concatenate([dv, dv[:, :1]], 1)
        N = np.cross(du, dv); N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9); i, j = np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing='ij'); q = i * b + j; I = np.stack([q, q + b, q + 1, q + 1, q + b, q + b + 1], -1).reshape(-1, 3)
        if ((P - np.asarray(o, float)) * N).sum() < 0: N = -N                      # outward, seen from a point inside
        U = uv.reshape(-1, 2) if uv is not None else np.tile(s.flat(mat), (a * b, 1)); (s.both if both else s.add)(P.reshape(-1, 3), N.reshape(-1, 3), U, I, wheel)
    def blob(s, c, r, mat, e=.45, nu=9, nv=14, both=True, rot=0, yaw=0, tilt=0, wheel=0):     # rounded box, half sizes r
        u = np.linspace(-np.pi / 2, np.pi / 2, nu)[:, None]; v = np.linspace(-np.pi, np.pi, nv)[None]; p = lambda t: np.sign(t) * np.abs(t) ** e; X = p(np.cos(u)) * p(np.cos(v)); Y = p(np.sin(u)) * np.ones_like(v); Z = p(np.cos(u)) * p(np.sin(v)); P = np.stack([X * r[0], Y * r[1], Z * r[2]], -1)
        n = np.stack([np.sign(X) * np.abs(X) ** (2 / e - 1) / r[0], np.sign(Y) * np.abs(Y) ** (2 / e - 1) / r[1], np.sign(Z) * np.abs(Z) ** (2 / e - 1) / r[2]], -1); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
        def R(q):
            a, b, c_ = q[..., 0], q[..., 1], q[..., 2]; k, m = np.cos(rot), np.sin(rot); a, b = a * k - b * m, a * m + b * k; k, m = np.cos(yaw), np.sin(yaw); a, c_ = a * k + c_ * m, -a * m + c_ * k; k, m = np.cos(tilt), np.sin(tilt); b, c_ = b * k - c_ * m, b * m + c_ * k; return np.stack([a, b, c_], -1)
        P = R(P) + np.array(c); n = R(n); i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1), indexing='ij'); q = i * nv + j; I = np.stack([q, q + nv, q + 1, q + 1, q + nv, q + nv + 1], -1).reshape(-1, 3); a = P.reshape(-1, 3)[I]; g = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); bad = (g * n.reshape(-1, 3)[I].mean(1)).sum(1) < 0; I[bad] = I[bad][:, ::-1]; ok = np.linalg.norm(g, axis=1) > 1e-10; m = mat if callable(mat) else None
        U = np.array([s.flat(m(q)) for q in P.reshape(-1, 3)]) if m else np.tile(s.flat(mat), (nu * nv, 1)); (s.both if both else s.add)(P.reshape(-1, 3), n.reshape(-1, 3), U, I[ok], wheel)
    def arch(s, w, ri, ro, a0, a1, mat='black', out=.022, n=40, deep=.10):        # moulding around a wheel opening; radii may depend on the angle
        t = np.linspace(a0, a1, n); I = ri(t) if callable(ri) else np.full(n, ri); O = ro(t) if callable(ro) else np.full(n, ro); rows = []
        for q, d in ((0, -deep), (0, out * .8), (.12, out), (.88, out * .9), (1, out * .35), (1.01, -.02)): r = I + (O - I) * q; x = w[0] + np.cos(t) * r; y = w[1] + np.sin(t) * r; z = s.sz(x, np.maximum(y, .2)); rows.append(np.stack([x, y, z + d], -1))
        s.grid(np.stack(rows, 0), mat, (w[0], w[1], 0))
    def wheel(s, i, z, width, rim, dish=.03, lip='alu', seg=40):                  # tyre, rim and a face drawn on the sheet
        w = s.w[i]; r = w[2]; t = np.linspace(0, 2 * np.pi, seg + 1); h = width / 2; k = i + 1
        def lathe(pr, mat): s.grid(np.stack([np.stack([w[0] + np.cos(t) * a, w[1] + np.sin(t) * a, np.full(seg + 1, z + b)], -1) for a, b in pr]), mat, (w[0], w[1], z), wheel=k, closed=True)
        lathe([(rim * 1.02, h - .004), (rim * 1.06, h - .001), (rim + (r - rim) * .5, h + .004), (r * .955, h - .006), (r * .99, h - .022), (r, h - .045), (r, -h + .045), (r * .97, -h + .01), (rim, -h)], 'rubber'); lathe([(rim * .93, h - .035), (rim * .95, h - .006), (rim * 1.0, h - .001), (rim * 1.03, h - .006)], lip)
        X, Y, S = s.wx, s.wy, s.ws; rows = np.linspace(0, 1, 5); P = np.stack([np.stack([w[0] + np.cos(t) * a * rim * .94, w[1] + np.sin(t) * a * rim * .94, np.full(seg + 1, z + h - .035 - dish * (.25 if a < .2 else np.sin(np.pi * min(1, a * 1.02)) ** .8))], -1) for a in rows[::-1]]); u = np.stack([np.stack([(X + S / 2 + np.cos(t) * a * S * .485) / s.S, (Y + S / 2 - np.sin(t) * a * S * .485) / s.S], -1) for a in rows[::-1]]); s.grid(P, None, (w[0], w[1], z - 1), wheel=k, uv=u, closed=True)
    def sign(s, i, x, y, w, h, both=True):             # tile i as a plate on the flank, centre x, y, following the metal
        X, Y, W, H = s.tr[i]
        for sd in ((1, -1) if both else (1,)):
            n = 9; t = np.linspace(0, 1, n); P = np.stack([np.stack([x + sd * (t - .5) * w, np.full(n, y + q * h / 2), sd * (s.sz(x + sd * (t - .5) * w, np.full(n, y + q * h / 2)) + .012)], -1) for q in (1, -1)]); u = np.stack([np.stack([(X + t * W) / s.S, np.full(n, (Y + q * H) / s.S)], -1) for q in (0, 1)]); s.grid(P, None, (x, y, 0), both=False, uv=u)
    def box(s, a, b, mat, both=True): a, b = np.array(a, float), np.array(b, float); c = (a + b) / 2; h = (b - a) / 2; V = []; N = []; I = []; [(V.extend([c + h * (np.eye(3)[ax] * d + np.eye(3)[(ax + 1) % 3] * p + np.eye(3)[(ax + 2) % 3] * q) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), N.extend([np.eye(3)[ax] * d] * 4), I.extend([(len(V) - 4, len(V) - 3, len(V) - 2), (len(V) - 4, len(V) - 2, len(V) - 1)])) for ax in range(3) for d in (-1, 1)]; (s.both if both else s.add)(np.array(V), np.array(N), np.tile(s.flat(mat), (24, 1)), np.array(I))
    # ---- colours
    def poly(s, mat, view, pts, gate=None, smooth=0, mirror=True): s.feat.append((mat, view, 'p', spline(pts, smooth) if smooth else pts, gate, mirror))
    def line(s, mat, view, pts, w, gate=None, mirror=True): s.feat.append((mat, view, 'l', (pts, w), gate, mirror))
    def fn(s, mat, g): s.feat.append((mat, None, 'f', g, None, True))
    def text(s, mat, view, t, c, h, font, gate=None, stretch=1, slant=0):
        im = Image.new('L', (10, 10)); f = ImageFont.truetype(font, 120); b = f.getbbox(t); im = Image.new('L', (b[2] - b[0] + 8, b[3] - b[1] + 8)); ImageDraw.Draw(im).text((4 - b[0], 4 - b[1]), t, 255, f); s.feat.append((mat, view, 't', (np.asarray(im) > 127, c, h, h * im.size[0] / im.size[1] * stretch, slant), gate, False))
    def paintmat(s, P, N, base):
        n = P.shape[0]; col = np.zeros((n, 3), F4); rm = np.zeros((n, 3), F4)
        def put(m, q):
            c, r, me, p = s.mats[m] if isinstance(m, str) else m; col[q] = (np.array(c) / 255.) ** 2.2; rm[q] = (r, me, p)
        put(base, slice(None)); x, y, z = P[:, 0], P[:, 1], P[:, 2]
        for m, view, kind, g, gate, mir in s.feat:
            if kind == 'f': q = g(P, N)
            else:
                if view == 'side': a, b, ok = x, y, (np.abs(N[:, 2]) > .42) & (s.wrap | (np.abs(N[:, 2]) >= np.abs(N[:, 0]) * .97))
                elif view == 'front': a, b, ok = (np.abs(z) if mir else -z), y, (N[:, 0] > (.1 if s.wrap else np.maximum(.1, np.abs(N[:, 2]) * .97))) & (x > 0)
                elif view == 'rear': a, b, ok = (np.abs(z) if mir else z), y, (N[:, 0] < -(.1 if s.wrap else np.maximum(.1, np.abs(N[:, 2]) * .97))) & (x < 0)
                else: a, b, ok = x, np.abs(z), (N[:, 1] > .2) & (np.abs(N[:, 2]) <= .42)
                if gate: ok = gate(P, N) & ok
                q = np.zeros(n, bool); i = np.flatnonzero(ok)
                if kind == 'p': q[i] = inside(a[i], b[i], g)
                elif kind == 'l': q[i] = near_line(a[i], b[i], *g)
                else: im, c, h, w, sl = g; v = (c[1] + h / 2 - b[i]) / h; u = (a[i] - sl * (b[i] - c[1]) - c[0] + w / 2) / w; k = (u >= 0) & (u < 1) & (v >= 0) & (v < 1); q[i[k]] = im[(v[k] * im.shape[0]).astype(int), (u[k] * im.shape[1]).astype(int)]
            put(m, q)
        for pts, dp, w in s.creases:                    # pressed folds: the metal below the line is a little darker, fading away
            p = np.array(sorted(pts), float); d = np.interp(x, p[:, 0], p[:, 1]) - y; e = np.clip(np.minimum(x - p[0, 0], p[-1, 0] - x) / .12, 0, 1); col *= 1 - ((np.abs(N[:, 2]) > .6) & (rm[:, 2] > .5) & (d > 0)) [:, None] * (dp * e * np.exp(-np.maximum(d, 0) / w))[:, None]
        return col, rm
    def bake(s, face, out, base='paint', ss=2, shade=True):
        S = s.S; C = np.zeros((S, S, 3), F4); R = np.zeros((S, S, 3), F4); C[:] = .01; R[:] = (.6, 0, 0); xm, ym, zm = s.x0 + s.reg['side'][2] / s.px + .1, s.h + .06, s.hw + .1
        for reg, (X, Y, W, H) in s.reg.items():
            W2, H2 = (W + 4) * ss, (H + 4) * ss; q = 8; px = s.px * s.rk[reg]; gu = np.arange(0, W2 + q, q); gv = np.arange(0, H2 + q, q); u = ((gu + .5) / ss - 2) / px; v = ((gv + .5) / ss - 2) / px; U, V = np.meshgrid(u, v); O = 0 * U
            if reg == 'side': P = np.stack([U + s.x0, s.h - V, O], -1); P[..., 2] = s.ray(P, 2, 0, zm)
            elif reg == 'top': P = np.stack([U + s.x0, O, V], -1); P[..., 1] = s.ray(P, 1, .5, ym)
            elif reg == 'front': P = np.stack([O, s.h - V, s.hw - U], -1); P[..., 0] = s.ray(P, 0, 0, xm)
            else: P = np.stack([O, s.h - V, U - s.hw], -1); Q = P.copy(); P[..., 0] = -s.rayback(Q, xm)
            N = s.grad(P); iu, iv = np.arange(W2) / q, np.arange(H2) / q; a, b = iu.astype(int), iv.astype(int); fu, fv = (iu - a)[None, :, None], (iv - b)[:, None, None]; up = lambda A: ((A[b][:, a] * (1 - fu) + A[b][:, a + 1] * fu) * (1 - fv) + (A[b + 1][:, a] * (1 - fu) + A[b + 1][:, a + 1] * fu) * fv)   # the surface is smooth: solve it coarsely, paint it finely
            P, N = up(P), up(N); c, r = s.paintmat(P.reshape(-1, 3), N.reshape(-1, 3), base)
            if shade: y = P[..., 1].reshape(-1); c = c * (1 - .38 * np.exp(-np.maximum(y - s.B(0.), 0) / .09))[:, None]
            c = c.reshape(H + 4, ss, W + 4, ss, 3).mean((1, 3)); r = r.reshape(H + 4, ss, W + 4, ss, 3).mean((1, 3)); y0, x0 = Y - 2, X - 2; C[y0:y0 + H + 4, x0:x0 + W + 4] = c[:S - y0, :S - x0]; R[y0:y0 + H + 4, x0:x0 + W + 4] = r[:S - y0, :S - x0]
        for (X, Y, W, H), (bg, L) in zip(s.tr, s.texts):
            im = Image.new('RGB', (W * 4, H * 4), bg); d = ImageDraw.Draw(im)
            for t, col, font, cx, cy, hh in L:
                f = ImageFont.truetype(font, int(hh * H * 4)); q = f.getbbox(t); k = min(1, W * 3.9 / (q[2] - q[0])); f = ImageFont.truetype(font, int(hh * H * 4 * k)); d.text((cx * W * 4, cy * H * 4), t, col, f, anchor='mm')
            C[Y:Y + H, X:X + W] = (np.asarray(im.resize((W, H), Image.LANCZOS)) / 255.) ** 2.2; R[Y:Y + H, X:X + W] = (.35, 0, 0)
        n = s.ws; t = (np.arange(n * 3) + .5) / (n * 3) * 2 - 1; U, V = np.meshgrid(t / .97, -t / .97); c = np.zeros((n * 3, n * 3, 3), F4); r = np.zeros((n * 3, n * 3, 3), F4)
        for m, q in face(np.hypot(U, V), np.arctan2(V, U), U, V): a, b, d, p = s.mats[m] if isinstance(m, str) else m; c[q] = (np.array(a) / 255.) ** 2.2; r[q] = (b, d, p)
        C[s.wy:s.wy + n, s.wx:s.wx + n] = c.reshape(n, 3, n, 3, 3).mean((1, 3)); R[s.wy:s.wy + n, s.wx:s.wx + n] = r.reshape(n, 3, n, 3, 3).mean((1, 3))
        for m, i in s.sw.items():
            u = (s.flat(m) * S - 8).round().astype(int); a, b, d, p = s.mats[m]; C[u[1]:u[1] + 17, u[0]:u[0] + 17] = (np.array(a) / 255.) ** 2.2; R[u[1]:u[1] + 17, u[0]:u[0] + 17] = (b, d, p)
        os.makedirs(out, exist_ok=True); Image.fromarray((np.clip(C, 0, 1) ** (1 / 2.2) * 255 + .5).astype('u1')).save(f'{out}/{s.n}.webp', quality=88, method=6); Image.fromarray((np.clip(R, 0, 1) * 255 + .5).astype('u1')).resize((s.S // 2, s.S // 2), Image.BOX).save(f'{out}/{s.n}_m.webp', quality=88, method=6)
    def rayback(s, P, xm): Q = P.copy(); g = s.f0; s.f0 = lambda q: g(q * np.array([-1, 1, 1])); r = s.ray(Q, 0, 0, xm + 2); s.f0 = g; return r
    def save(s, out):
        P, N, U, E = [np.concatenate(a) for a in s.V]; I = np.concatenate(s.I); a = P[I]; ok = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1) > 1e-9; I = I[ok]; a = P[I]; bad = (np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]) * N[I].sum(1)).sum(1) < 0; I[bad] = I[bad][:, ::-1]; sc = float(np.abs(P).max()); blob = b''; off = []
        for q in ((P / sc * 32767).round().astype('<i2'), (N * 127).round().astype('i1'), (np.clip(U, 0, 1) * 65535).round().astype('<u2'), E, I.reshape(-1).astype('<u4' if len(P) > 65535 else '<u2')):
            while len(blob) % 4: blob += b'\0'
            off.append(len(blob)); blob += q.tobytes()
        open(f'{out}/{s.n}.bin', 'wb').write(blob); m = {'w': [[round(float(x), 4) for x in w] for w in s.w], 'lod': [{'v': len(P), 'i': int(I.size), 'o': off, 's': round(sc, 5)}], 'size': [round(float(x), 3) for x in (P.max(0) - P.min(0))[[0, 2, 1]]], 'pl': .5, 'mk': 1}; json.dump(m, open(f'{out}/{s.n}.json', 'w'), separators=(',', ':')); print(s.n, m['size'], len(I), 'triangles', len(P), 'points', flush=True)
