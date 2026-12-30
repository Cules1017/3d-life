// The river crossings of the real map: which pier faces which, how far the boat runs, and what stands on both banks.
// Positions: OSM ferry terminals and stops, Wikimapia (Vinh Hau - Chau Phong), and a 2024 news item placing the Vinh Hau - Co Tuc crossing
// at Vinh Binh hamlet, Vinh Truong. A far landing that no source maps is put on the opposite bank.
import { D, env, THREE, N, HALF, PX, landH, roadAt, mat, col } from './core.js';
import { text, pad, solid, spot, lamps } from './landmarks.js';
const V = Math.PI, LINES = [ // near landing, its position, far landing, its position, where the boat goes, where it comes back to
  ['Bến đò An Phú', [-211, -1635], 'Bến đò Vĩnh Lộc', [0, -1714], 'Vĩnh Lộc', 'An Phú'],
  ['Bến đò Chợt 3', [2087, 3967], 'Bến Chợt 3, bờ Vĩnh Trường', null, 'Vĩnh Trường', 'Đa Phước'],
  ['Bến đò Châu Phong', [4831, 3988], 'Bến đò Vĩnh Trường - Châu Phong', [4300, 4005], 'Vĩnh Trường', 'Châu Phong'],
  ['Bến đò Vĩnh Hậu - Châu Phong', [4700, 3668], 'Bến Châu Phong đi Vĩnh Hậu', [4945, 3805], 'Châu Phong', 'Vĩnh Hậu'],
  ['Bến đò Cỏ Túc', [2838, 1508], 'Bến đò Vĩnh Trường', [2505, 1600], 'Vĩnh Trường', 'Vĩnh Hậu'],
  ['Bến đò xã Vĩnh Lộc', [-1513, -3745], 'Bến đò Phước Hưng', null, 'Phước Hưng', 'Vĩnh Lộc'],
  ['Bến đò Dung Thăng', [-2964, 1732], null, [-2769, 1732], 'bờ bên kia', 'Vĩnh Hội Đông'], // Google Maps, December 2026
  ['Bến đò Chùa Phật', [-2998, 762], null, null, 'bờ bên kia', 'Vĩnh Hội Đông'],
  ['Bến đò Phú Hội', [-1286, -411], null, [-1201, -464], 'bờ bên kia', 'Phú Hội'],
];
const DEEP = -.8, off = (p, c, s, r) => [p[0] + c * r, p[1] + s * r];
function shore(p, c, s, max) { for (let r = -14; r < max; r += 1) { const q = off(p, c, s, r); if (landH(...q) < DEEP) return r; } return null; }
function opposite(p) { let best = null; for (let i = 0; i < 72; i++) { const a = i * V / 36, c = Math.cos(a), s = Math.sin(a), r0 = shore(p, c, s, 90); if (r0 == null) continue; let l = r0; while (l < 760 && landH(...off(p, c, s, l)) < DEEP) l += 3; if (l - r0 > 55 && l < 750 && landH(...off(p, c, s, l + 12)) > .3 && (!best || l + r0 * 2 < best.m)) best = { m: l + r0 * 2, q: off(p, c, s, l + 5) }; } return best?.q; }
// keep the photographed or built entrance clear of map trees
export function clearTrees(x, z, R) { const i0 = (x + HALF) / PX, j0 = (z + HALF) / PX, r = R / PX; for (let j = Math.floor(j0 - r); j <= j0 + r; j++) for (let i = Math.floor(i0 - r); i <= i0 + r; i++) if (i >= 0 && j >= 0 && i < N && j < N && Math.hypot(i + .5 - i0, j + .5 - j0) < r + .5) { D.tree[j * N + i] = 0; D.bare[j * N + i] = 1; } }
export function clearEntrances() { for (const p of D.places) if (p.r && !['home', 'park', 'bridge', 'ferry'].includes(p.k)) { const d = Math.hypot(p.r[0] - p.x, p.r[1] - p.z), n = Math.ceil(d / 5); if (d < 90) for (let i = 0; i <= n; i++) clearTrees(p.x + (p.r[0] - p.x) * i / n, p.z + (p.r[1] - p.z) * i / n, 7); } for (const [x, z] of [[-157, -935], [-148, -929], [-118, -1016], [-108, -1020], [-68, -1188], [-61, -1193]]) clearTrees(x, z, 11); }
// A lane from every landing to the road behind it, picked to pass the fewest houses; the ones it does cross make way.
const obb = (b, x, z) => { const c = Math.cos(b[4] / 1000), s = Math.sin(b[4] / 1000), dx = x - b[0] / 10, dz = z - b[1] / 10; return Math.hypot(Math.max(0, Math.abs(dx * c + dz * s) - b[2] / 20), Math.max(0, Math.abs(-dx * s + dz * c) - b[3] / 20)); };
function lane(e) {
  const ca = Math.cos(e.a), sa = Math.sin(e.a), H0 = off([e.x, e.z], ca, sa, -13), H1 = off([e.x, e.z], ca, sa, -22), pts = [], near = []; D.buildings.forEach((b, i) => { if (Math.abs(b[0] / 10 - e.x) < 460 && Math.abs(b[1] / 10 - e.z) < 460) near.push(i); });
  for (const r of D.roads) if (r.c !== 'footway' && !r.pier && !r.lane) for (const p of r.p) { const d = Math.hypot(p[0] - H1[0], p[1] - H1[1]); if (!p[3] && d < 420) pts.push([d, p]); } pts.sort((a, b) => a[0] - b[0]); if (!pts.length) return; let best = null;
  const trace = T => { const L = []; for (const [A, B] of [[H0, H1], [H1, T]]) { const d = Math.hypot(B[0] - A[0], B[1] - A[1]), n = Math.max(1, Math.round(d / 6)); for (let i = L.length ? 1 : 0; i <= n; i++) L.push([A[0] + (B[0] - A[0]) * i / n, A[1] + (B[1] - A[1]) * i / n]); } return L; };
  for (const [d, p] of pts.filter(q => q[0] < pts[0][0] * 1.7 + 25).filter((_, i, a) => i % Math.ceil(a.length / 40) === 0)) { const L = trace(p), hit = new Set(); let c = d; for (const q of L) { if (landH(...q) < .25) c += 60; for (const i of near) if (obb(D.buildings[i], q[0], q[1]) < 3.4) hit.add(i); } c += hit.size * 28; if (!best || c < best.c) best = { c, L, p, d }; }
  const gone = D.cleared ||= new Set(); for (const q of best.L) for (const i of near) if (obb(D.buildings[i], q[0], q[1]) < 3.4) gone.add(i); for (let u = 1; u > -21; u -= 3) for (const w of [-7, -3.5, 0, 3.5, 7]) { const x = e.x + ca * u - sa * w, z = e.z + sa * u + ca * w; for (const i of near) if (obb(D.buildings[i], x, z) < 1.2) gone.add(i); }
  const n = best.L.length, y0 = Math.max(landH(...H0), 1.1) + .05, P = best.L.map((q, i) => { const k = i / (n - 1), y = Math.max(landH(...q) + .06, y0 + (best.p[2] - y0) * k); return [q[0], q[1], y, 0]; }); P[n - 1] = [best.p[0], best.p[1], best.p[2], 0]; if (best.d > 3) D.roads.push({ c: 'service', w: 2.3, p: P, pier: 1 }); e.r = [best.p[0], best.p[1]]; e.rd = best.d; e.lane = P;
}
// no rice through the tarmac: field cells touching a road become a grass verge, those under a landing or its lane bare ground
function clearCrops() {
  const at = (x, z, R, v) => { const i0 = (x + HALF) / PX - .5, j0 = (z + HALF) / PX - .5, r = R / PX; for (let j = Math.ceil(j0 - r); j <= j0 + r; j++) for (let i = Math.ceil(i0 - r); i <= i0 + r; i++) if (i >= 0 && j >= 0 && i < N && j < N && Math.hypot(i - i0, j - j0) <= r) { const k = j * N + i; if (v === 0 || D.cls[k] === 1) D.cls[k] = v; } };
  for (const r of D.roads) for (let i = 0; i < r.p.length - 1; i++) { const [a, b] = [r.p[i], r.p[i + 1]]; if (a[3] && b[3]) continue; const n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 3) || 1; for (let k = 0; k <= n; k++) at(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n, r.w + 2.8, 2); }
  for (const f of D.ferry) for (const e of f.ends) { for (let u = 4; u > -26; u -= 4) at(...off([e.x, e.z], Math.cos(e.a), Math.sin(e.a), u), 10, 0); for (let i = 1; i < (e.lane || []).length; i++) for (const k of [0, .5, 1]) at(...[0, 1].map(j => e.lane[i - 1][j] + (e.lane[i][j] - e.lane[i - 1][j]) * k), 5, 0); }
  for (let q = 0; q < 2; q++) { const lone = []; for (let k = N + 1; k < N * N - N - 1; k++) if (D.cls[k] === 1) { let c = 0; for (const o of [1, N - 1, N, N + 1]) c += (D.cls[k + o] === 1) + (D.cls[k - o] === 1); if (c < 3) lone.push(k); } for (const k of lone) D.cls[k] = 2; } // a single tuft is not a field
  const t = env.tC.value; for (let i = 0; i < N * N; i++) t.image.data[i] = D.cls[i] * 50; t.needsUpdate = true;
}
// Lanes that the open map does not have, checked by eye on Google Maps (December 2026): [[x, z], ...] from the main road inwards
const LANES = [
  { n: 'Hẻm Nhà Vườn Văn Nhân', w: 1.1, to: 'Nhà Vườn Văn Nhân', p: [[109, -45.2], [83, -45.2], [49, -45.3], [30, -44.6], [5, -43.5], [-3, -42.6], [-7.4, -39.5], [-8.6, -34], [-8.9, -27], [-8.2, -19.6]] },
  { n: '', w: 1.3, p: [[-5, -42.4], [-9, -43.6], [-23, -42.8], [-42, -40.6], [-60, -37], [-79, -32.2]] }, // farm track behind the garden, seen on the satellite picture
];
function layLanes() { for (const q of LANES) { let b = null; for (const r of D.roads) if (r.c !== 'footway') for (const p of r.p) { const d = Math.hypot(p[0] - q.p[0][0], p[1] - q.p[0][1]); if (!p[3] && (!b || d < b.d)) b = { d, p }; } if (!b || b.d > 14) { console.warn('lane', q.n, b?.d); continue; }
    const L = [[...b.p.slice(0, 3), 0]]; let s = 0; for (let i = 1; i < q.p.length; i++) { const A = L.at(-1), B = q.p[i], x0 = A[0], z0 = A[1], d = Math.hypot(B[0] - x0, B[1] - z0), n = Math.max(1, Math.round(d / 6)); for (let k = 1; k <= n; k++) { const x = x0 + (B[0] - x0) * k / n, z = z0 + (B[1] - z0) * k / n; s += d / n; const g = Math.max(landH(x, z), 1.2) + .06, t = Math.max(0, 1 - s / 18); L.push([x, z, g + (Math.max(b.p[2], g) - g) * t, 0]); } }
    for (let k = 0; k < 3; k++) for (let i = 1; i < L.length - 1; i++) L[i][2] = Math.max(L[i][2], (L[i - 1][2] + L[i + 1][2]) / 2);
    D.roads.push({ c: 'service', n: q.n, w: q.w, p: L, lane: 1 }); for (const p of L) clearTrees(p[0], p[1], 2.6); const h = D.places.find(p => p.n === q.to); if (h) h.r = [b.p[0], b.p[1]]; } }
export function layFerries() {
  layLanes();
  D.ferry = []; for (const [an, A, bn, B0, far, back] of LINES) { const B = B0 || opposite(A); if (!B) { console.warn('ferry', an); continue; } const d = Math.hypot(B[0] - A[0], B[1] - A[1]), c = (B[0] - A[0]) / d, s = (B[1] - A[1]) / d, a = shore(A, c, s, d), b = shore(B, -c, -s, d); if (a == null || b == null || d - a - b < 30) { console.warn('ferry', an, d, a, b); continue; } const s0 = off(A, c, s, a), s1 = off(B, -c, -s, b);
    const f = { an, bn: bn || 'Bến đò bên kia', far, back, a: Math.atan2(s, c), l: d - a - b - 16, x: s0[0] + c * 8, z: s0[1] + s * 8, ends: [{ n: an, to: far, x: s0[0], z: s0[1], a: Math.atan2(s, c) }, { n: bn || an + ' (bờ bên kia)', to: back, x: s1[0], z: s1[1], a: Math.atan2(-s, -c) }] }; D.ferry.push(f);
    f.ends.forEach((e, i) => { lane(e); e.h = off([e.x, e.z], Math.cos(e.a), Math.sin(e.a), -13); for (const u of [0, -8, -16, -24]) clearTrees(...off([e.x, e.z], Math.cos(e.a), Math.sin(e.a), u), 9); for (const q of e.lane || []) clearTrees(q[0], q[1], 5.5); let p = D.places.find(p => p.n === e.n); if (!p && (i === 0 || bn)) D.places.push(p = { n: e.n, k: 'ferry', c: 1 }); if (p) Object.assign(p, { x: Math.round(e.h[0]), z: Math.round(e.h[1]), r: e.r && e.rd < 220 ? [...e.r] : [...e.h] }); }); }
  clearCrops();
}
// one landing: concrete slope into the water, hut with benches, board with the real name, tyres, posts and life jackets
export function buildFerries(S) { const c = col, W = 4.6, L = 15, con = mat('#a9a49a', 7), wood = mat('#8d7355', 14), tin = mat('#6f97a8', 1), cyl = (a, b, h, n) => new THREE.CylinderGeometry(a, b, h, n);
  for (const f of D.ferry) for (const e of f.ends) { const ca = Math.cos(e.a), sa = Math.sin(e.a), top = Math.max(landH(e.x - ca * L, e.z - sa * L), 1.1) + .08, end = .42, k = (end - top) / L; S.at(e.x - ca * (L / 2 - 1), 0, e.z - sa * (L / 2 - 1), e.a); const y = u => top + k * (u + L / 2), h = L / 2, w = W / 2;
    S.quad([-h, y(-h), w], [h, y(h), w], [h, y(h), -w], [-h, y(-h), -w], con, [0, W, L, W, L, 0, 0, 0]); for (const q of [-w, w]) S.quad([-h, y(-h) - (q < 0 ? 0 : 1.6), q], [h, y(h) - (q < 0 ? 0 : 1.6), q], [h, y(h) - (q < 0 ? 1.6 : 0), q], [-h, y(-h) - (q < 0 ? 1.6 : 0), q], con); S.quad([h, y(h) - 1.6, w], [h, y(h) - 1.6, -w], [h, y(h), -w], [h, y(h), w], con); pad(S, 0, 0, L, W, (top + end) / 2, k);
    for (let u = -h + 1; u < h; u += .55) S.box(u, y(u), 0, .07, .025, W - .5, c('#8f8b83')); // grip ribs
    for (const q of [-1, 1]) { for (let i = 0; i < 4; i++) { const u = h - .6 - i * 1.5; S.geo(new THREE.TorusGeometry(.3, .1, 7, 14), c('#1b1c1e'), u, y(u) - .22, q * (w + .08)); } S.geo(cyl(.13, .15, 2.6, 8), wood, h - .5, y(h) + .3, q * (w - .25)); S.geo(cyl(.16, .16, .08, 8), c('#c23b22'), h - .5, y(h) + 1.4, q * (w - .25)); }
    // board over the head of the ramp
    const g = -h - 1.2, gy = landH(e.x + ca * (g - h + 1), e.z + sa * (g - h + 1)); for (const q of [-1, 1]) { S.box(g, gy - .6, q * 2.9, .16, 4.7, .16, c('#d9dde0')); solid(S, g, q * 2.9, .3, .3); } S.box(g, gy + 3.15, 0, .14, .95, 6, c('#14508f')); text(S, e.n.toUpperCase(), g - .09, gy + 3.76, 0, V, 5.6, .5, { fg: '#ffffff' }); text(S, 'ĐI ' + e.to.toUpperCase(), g - .09, gy + 3.35, 0, V, 4, .3, { fg: '#ffd23f' }); text(S, e.n.toUpperCase(), g + .09, gy + 3.62, 0, 0, 5.6, .5, { fg: '#ffffff' });
    // ticket hut on the drier, emptier side
    let q = 0, bs = -1e9; for (const t of [-1, 1]) { const x = e.x - ca * 12 - sa * t * 5.6, z = e.z - sa * 12 + ca * t * 5.6; let v = Math.min(landH(x, z), 1.5) * 4; if (roadAt(x, z)) v -= 20; for (const b of D.buildings) if (Math.abs(b[0] / 10 - x) < 30 && Math.abs(b[1] / 10 - z) < 30) { const dd = Math.hypot(b[0] / 10 - x, b[1] / 10 - z) - Math.max(b[2], b[3]) / 20 - 2.6; if (dd < 0) v += dd * 5; } if (v > bs) { bs = v; q = t; } } e.side = q;
    const hx = e.x - ca * 12 - sa * q * 5.6, hz = e.z - sa * 12 + ca * q * 5.6, hy = Math.max(landH(hx, hz), .9) + .12; S.at(hx, hy, hz, e.a - q * V / 2); // hut looks at the ramp
    S.box(0, -1.4, 0, 3, 1.4, 4.4, con); pad(S, 0, 0, 3, 4.4, 0, 0); for (const i of [-1.35, 1.35]) for (const j of [-2, 2]) S.box(i, 0, j, .1, i > 0 ? 2.7 : 2.35, .1, c('#5c6a70')); S.quad([1.9, 2.78, 2.5], [1.9, 2.78, -2.5], [-1.8, 2.3, -2.5], [-1.8, 2.3, 2.5], tin, [0, 0, 5, 0, 5, 3.8, 0, 3.8], 0, 8.1); S.quad([-1.8, 2.29, 2.5], [-1.8, 2.29, -2.5], [1.9, 2.77, -2.5], [1.9, 2.77, 2.5], c('#8b9a9f'), [0, 0, 5, 0, 5, 3.8, 0, 3.8]);
    S.box(-1.1, .42, 0, .42, .05, 3.6, wood, false); for (const j of [-1.5, 0, 1.5]) S.box(-1.1, 0, j, .36, .42, .08, wood); S.box(.8, 0, 1.4, .55, .78, 1, wood); S.box(.8, .78, 1.4, .62, .04, 1.1, c('#d8d2c2'), false); S.geo(cyl(.12, .1, .3, 9), c('#2f6fa8'), .8, .97, 1.7);
    for (let i = 0; i < 5; i++) { const j = -1.7 + i * .5; S.box(-1.3, 1.2, j, .12, .62, .36, c('#f0641e')); S.box(-1.23, 1.35, j, .02, .06, .36, c('#e9ecee')); S.box(-1.23, 1.6, j, .02, .06, .36, c('#e9ecee')); } text(S, 'MẶC ÁO PHAO KHI QUA ĐÒ', 1.93, 2.62, 0, 0, 3.4, .26, { fg: '#c3161c', bg: '#ffffff' });
    spot(S, 'pier', .3, 1.4, 0); spot(S, 'crowd', -.75, -.9, 0); lamps.push([hx, hy + 3.1, hz]); S.m = null; }
}
