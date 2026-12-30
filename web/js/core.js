// Shared state, data loading, terrain queries and a small geometry builder.
import * as THREE from '../vendor/three.module.min.js';
export { THREE };
export const HALF = 5500, N = 2048, PX = 2 * HALF / N, LIMIT = 5000;
export const D = {};                       // loaded data
export const env = {                       // uniforms shared by every material
  uWet: { value: 0 }, mist: 0, spots: [],
  uTime: { value: 0 }, uNight: { value: 0 }, uSeason: { value: 0 }, uLevel: { value: 0 },
  uSun: { value: new THREE.Vector3(.4, .8, .3) }, uSunCol: { value: new THREE.Color(1, 1, 1) },
  uTop: { value: new THREE.Color() }, uHor: { value: new THREE.Color() }, uFog: { value: .0002 },
  uCenter: { value: new THREE.Vector2() }, uQ: { value: new THREE.Vector2(1, 140) }, uCut: { value: new THREE.Vector4() }, // uCut: patch where a real rice field stands in for the generic grass
  tA: { value: null }, tB: { value: null }, tH: { value: null }, tC: { value: null },
  tD: { value: null }, tN: { value: null }, uAvg: { value: [] }, tSky: { value: null }, tU: { value: null }, uNear: { value: new THREE.Vector3(0, 0, 55) },
};
export const clamp = (v, a, b) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t;
export const smooth = (a, b, v) => { v = clamp((v - a) / (b - a), 0, 1); return v * v * (3 - 2 * v); };
export const rng = s => () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const lin = new Map(), C = new THREE.Color();
// a colour may carry a photo material as a 4th number: 1 tin, 2 rusty tin, 3 clay tile, 4 plaster, 5 smooth plaster, 6 peeling paint, 7 concrete, 8 asphalt, 9 concrete floor, 10 mud and leaves, 11 grass, 12 thin grass, 13 mud, 14 planks, 15 shutter, 16 dirt, 17 red square tiles, 18 glossy blue tiles
export const mat = (h, l) => [...col(h), l];
export const col = h => { let c = lin.get(h); if (!c) { C.set(h); lin.set(h, c = [C.r, C.g, C.b]); } return c; };

export async function load(onProgress, before) {
  const files = ['terrain.png', 'ground-rice.jpg', 'ground-flood.jpg', 'buildings.json', 'roads.json', 'misc.json', 'places.json'];
  const size = [1567e3, 669e3, 673e3, 761e3, 515e3, 9e3, 9e3], total = size.reduce((a, b) => a + b); const got = files.map(() => 0);
  const blobs = await Promise.all(files.map(async (f, i) => {
    const r = await fetch('data/' + f); if (!r.ok) throw Error(f + ' ' + r.status);
    if (!r.body) { const b = await r.blob(); got[i] = size[i]; return b; }
    const rd = r.body.getReader(), parts = [];
    for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); got[i] = Math.min(size[i], got[i] + value.length); onProgress(got.reduce((a, b) => a + b) / total); }
    return new Blob(parts, { type: f.endsWith('png') ? 'image/png' : f.endsWith('jpg') ? 'image/jpeg' : 'text/plain' });
  }));
  const img = b => new Promise((ok, no) => { const m = new Image(); m.onload = () => ok(m); m.onerror = no; m.src = URL.createObjectURL(b); });
  const [t, a, b] = await Promise.all(blobs.slice(0, 3).map(img));
  [D.buildings, D.roads, D.misc, D.places] = await Promise.all(blobs.slice(3).map(async x => JSON.parse(await x.text())));
  D.imgRice = a;
  const cv = document.createElement('canvas'); cv.width = cv.height = N; const cx = cv.getContext('2d', { willReadFrequently: true });
  cx.drawImage(t, 0, 0); const px = cx.getImageData(0, 0, N, N).data, raw = new Float32Array(N * N);
  D.tree = new Uint8Array(N * N); D.bare = new Uint8Array(N * N); D.cls = new Uint8Array(N * N);
  for (let i = 0; i < N * N; i++) { raw[i] = px[i * 4] / 12 - 8; D.tree[i] = px[i * 4 + 1]; D.cls[i] = Math.round(px[i * 4 + 2] / 50); }
  const h = D.h = new Float32Array(N * N);      // soften the 8-bit steps
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const l = x ? x - 1 : x, r = x < N - 1 ? x + 1 : x, u = (y ? y - 1 : y) * N, d = (y < N - 1 ? y + 1 : y) * N, m = y * N;
    h[m + x] = raw[m + x] * .4 + (raw[m + l] + raw[m + r] + raw[u + x] + raw[d + x]) * .15;
  }
  // the bank must not stick out through the approach of a bridge
  for (const r of D.roads) for (const q of r.b || []) for (let i = Math.max(0, q.a - 9); i < Math.min(r.p.length - 1, q.b + 9); i++) { const A = r.p[i], B = r.p[i + 1], l = Math.hypot(B[0] - A[0], B[1] - A[1]), R = r.w + 4; for (let k = 0; k <= l; k += 3) { const t = k / (l || 1), x = A[0] + (B[0] - A[0]) * t, z = A[1] + (B[1] - A[1]) * t, y = A[2] + (B[2] - A[2]) * t - .55, I = (x + HALF) / PX - .5, J = (z + HALF) / PX - .5, n = Math.ceil(R / PX); for (let j = -n; j <= n + 1; j++) for (let u = -n; u <= n + 1; u++) { const a = Math.floor(I) + u, b = Math.floor(J) + j; if (a < 0 || b < 0 || a >= N || b >= N || Math.hypot(a - I, b - J) * PX > R) continue; const m = b * N + a; if (h[m] > y) h[m] = y; } } }
  const half = new Uint16Array(N * N); for (let i = 0; i < N * N; i++) half[i] = THREE.DataUtils.toHalfFloat(h[i]);
  const th = new THREE.DataTexture(half, N, N, THREE.RedFormat, THREE.HalfFloatType); th.minFilter = th.magFilter = THREE.LinearFilter; th.needsUpdate = true;
  const tc = new THREE.DataTexture(D.cls.map(v => v * 50), N, N, THREE.RedFormat, THREE.UnsignedByteType); tc.unpackAlignment = 1; tc.needsUpdate = true;
  const g = m => { const x = new THREE.Texture(m); x.flipY = false; x.colorSpace = THREE.SRGBColorSpace; x.anisotropy = 8; x.needsUpdate = true; return x; };
  // how built-up each spot is, so towns get paving and trodden earth instead of lawn
  let U = new Float32Array(N * N); for (const b of D.buildings) { const i = clamp((b[0] / 10 + HALF) / PX | 0, 0, N - 1), j = clamp((b[1] / 10 + HALF) / PX | 0, 0, N - 1); U[j * N + i] += b[2] * b[3] / 100 / (PX * PX); }
  for (const [sx, sy] of [[1, N], [N, 1], [1, N], [N, 1]]) { const o = new Float32Array(N * N), r = 3; for (let q = 0; q < N; q++) { let s = 0; for (let k = 0; k < N + r; k++) { if (k < N) s += U[q * sy + k * sx]; if (k > 2 * r) s -= U[q * sy + (k - 2 * r - 1) * sx]; if (k >= r) o[q * sy + (k - r) * sx] = s / (2 * r + 1); } } U = o; }
  const tu = new THREE.DataTexture(Uint8Array.from(U, v => Math.min(255, v * 255)), N, N, THREE.RedFormat, THREE.UnsignedByteType); tu.unpackAlignment = 1; tu.minFilter = tu.magFilter = THREE.LinearFilter; tu.needsUpdate = true; env.tU.value = tu;
  env.tH.value = th; env.tC.value = tc; env.tA.value = g(a); env.tB.value = g(b);
  for (const r of D.roads) if (r.n && r.n.includes('Ngọc Hầu')) { r.w = 3.3; r.tar = true; }      // the photographed main street is a two-lane asphalt road
  before?.(); indexRoads(); indexBuildings();
}
// the playable ground: 5 km around the garden house, plus the bend of the river where the Vinh Hau - Chau Phong ferry really lands, and the Da Phuoc - Vinh Truong bridge
const MORE = [[4720, 3850, 780], [3120, 4800, 760]]; export const inside = (x, z) => Math.hypot(x, z) < LIMIT || Math.max(Math.abs(x), Math.abs(z)) < HALF - 30 && MORE.some(e => Math.hypot(x - e[0], z - e[1]) < e[2]);
export function keepIn(P) { if (inside(P.x, P.z)) return false; const R = Math.hypot(P.x, P.z), EXTRA = MORE.reduce((a, b) => Math.hypot(P.x - a[0], P.z - a[1]) - a[2] < Math.hypot(P.x - b[0], P.z - b[1]) - b[2] ? a : b), e = Math.hypot(P.x - EXTRA[0], P.z - EXTRA[1]); if (R - LIMIT < e - EXTRA[2]) { P.x *= LIMIT / R; P.z *= LIMIT / R; } else { const k = Math.min(1, EXTRA[2] / e); P.x = clamp(EXTRA[0] + (P.x - EXTRA[0]) * k, 31 - HALF, HALF - 31); P.z = clamp(EXTRA[1] + (P.z - EXTRA[1]) * k, 31 - HALF, HALF - 31); } return true; }
// ---- terrain
export function landH(x, z) {
  const u = clamp((x + HALF) / PX - .5, 0, N - 1.001), v = clamp((z + HALF) / PX - .5, 0, N - 1.001), i = u | 0, j = v | 0, a = u - i, b = v - j, h = D.h, k = j * N + i;
  return (h[k] * (1 - a) + h[k + 1] * a) * (1 - b) + (h[k + N] * (1 - a) + h[k + N + 1] * a) * b;
}
const cell = (x, z) => clamp((z + HALF) / PX | 0, 0, N - 1) * N + clamp((x + HALF) / PX | 0, 0, N - 1);
export const clsAt = (x, z) => D.cls[cell(x, z)], treeAt = (x, z) => D.tree[cell(x, z)] / 255, bareAt = (x, z) => D.bare[cell(x, z)] > 0;
export const waterDepth = (x, z) => env.uLevel.value - landH(x, z);
// ---- roads
const RG = 30, rgrid = new Map(), key = (i, j) => i * 4096 + j, gi = v => Math.floor((v + HALF + 200) / RG);
export const ROADY = { primary: .1, secondary: .085, tertiary: .07, residential: .05, unclassified: .05, service: .035, unknown: .03, track: .02, footway: .02 };
function indexRoads() {
  D.seg = [];
  D.roads.forEach((r, ri) => { const p = r.p; for (let i = 0; i < p.length - 1; i++) {
    const s = { r, ri, i, a: p[i], b: p[i + 1], br: p[i][3] && p[i + 1][3] }; D.seg.push(s);
    for (let x = gi(Math.min(s.a[0], s.b[0]) - r.w - 1); x <= gi(Math.max(s.a[0], s.b[0]) + r.w + 1); x++) for (let z = gi(Math.min(s.a[1], s.b[1]) - r.w - 1); z <= gi(Math.max(s.a[1], s.b[1]) + r.w + 1); z++) { const k = key(x, z); (rgrid.get(k) || rgrid.set(k, []).get(k)).push(s); }
  } });
}
export const segsNear = (x, z) => rgrid.get(key(gi(x), gi(z))) || [];
const hit = { d: 0, y: 0, s: null, t: 0 };
export function roadAt(x, z, y = 1e9) {     // road surface under a point, ignoring decks far above y
  let best = null; for (const s of rgrid.get(key(gi(x), gi(z))) || []) {
    const dx = s.b[0] - s.a[0], dz = s.b[1] - s.a[1], t = clamp(((x - s.a[0]) * dx + (z - s.a[1]) * dz) / (dx * dx + dz * dz || 1), 0, 1), d = Math.hypot(x - s.a[0] - dx * t, z - s.a[1] - dz * t);
    if (d > s.r.w + .25) continue; const ry = lerp(s.a[2], s.b[2], t) + ROADY[s.r.c];
    if (ry > y + 1.6) continue; if (!best || ry > best.y) { best = hit; hit.d = d; hit.y = ry; hit.s = s; hit.t = t; }
  } return best;
}
// raised floors: terraces, squares, piers.  [x, z, halfL, halfW, cos, sin, y, slope along x]
const pads = new Map(), pk = v => Math.floor((v + 6000) / 30); export function addPad(x, z, L, W, a, y, k = 0) { const p = [x, z, L / 2, W / 2, Math.cos(a), Math.sin(a), y, k], r = Math.hypot(L, W) / 2; for (let i = pk(x - r); i <= pk(x + r); i++) for (let j = pk(z - r); j <= pk(z + r); j++) { const q = i * 1000 + j; (pads.get(q) || pads.set(q, []).get(q)).push(p); } }
export function padAt(x, z, y = 1e9) { const l = pads.get(pk(x) * 1000 + pk(z)); let g = -1e9; if (l) for (const p of l) { const dx = x - p[0], dz = z - p[1], u = dx * p[4] + dz * p[5]; if (Math.abs(u) > p[2] || Math.abs(-dx * p[5] + dz * p[4]) > p[3]) continue; const h = p[6] + u * p[7]; if (h < y + 1 && h > g) g = h; } return g; }
export function groundAt(x, z, y = 1e9) { const h = Math.max(landH(x, z), padAt(x, z, y)), r = roadAt(x, z, y); return r && r.y > h ? r.y : h; }
export function nearestRoad(x, z, ok = () => true) { let b = null, m = 1e18; for (const s of D.seg) { if (!ok(s)) continue; const d = (s.a[0] - x) ** 2 + (s.a[1] - z) ** 2; if (d < m) { m = d; b = s; } } return { s: b, d: Math.sqrt(m) }; }
export function streetName(x, z) { let n = '', m = 90 * 90; for (const s of D.seg) { if (!s.r.n) continue; const d = (s.a[0] - x) ** 2 + (s.a[1] - z) ** 2; if (d < m) { m = d; n = s.r.n; } } return n; }
// ---- buildings: collision grid.  record: [x*10, z*10, len*10, wid*10, ang*1000, h*10, type, frontSide, tint]
const BG = 24, bgrid = new Map(), bi = v => Math.floor((v + HALF + 200) / BG);
export function addSolid(x, z, L, W, a, top = 99, low = -99) {
  const o = { x, z, hl: L / 2, hw: W / 2, c: Math.cos(a), s: Math.sin(a), top, low }, r = Math.hypot(L, W) / 2;
  for (let i = bi(x - r); i <= bi(x + r); i++) for (let j = bi(z - r); j <= bi(z + r); j++) { const k = key(i, j); (bgrid.get(k) || bgrid.set(k, []).get(k)).push(o); }
}
// small things standing in front of houses (jars, pots, tables): round, knee high, walked around
const PG = 8, pgrid = new Map(); export function addProp(x, z, r) { const k = Math.floor(x / PG) * 1e5 + Math.floor(z / PG); (pgrid.get(k) || pgrid.set(k, []).get(k)).push([x, z, r]); }
const pout = { x: 0, z: 0, hit: false }; export function props(x, z, r) { pout.x = x; pout.z = z; pout.hit = false; const i = Math.floor(x / PG), j = Math.floor(z / PG); for (let a = i - 1; a < i + 2; a++) for (let b = j - 1; b < j + 2; b++) for (const q of pgrid.get(a * 1e5 + b) || []) { const dx = pout.x - q[0], dz = pout.z - q[1], R = q[2] + r, l = dx * dx + dz * dz; if (l >= R * R) continue; const d = Math.sqrt(l) || 1e-3; pout.x = q[0] + dx / d * R; pout.z = q[1] + dz / d * R; pout.hit = true; } return pout; }
export const PIN = { police: -1 };            // the wide building beside the police pin
// small footprints that stand inside the market square, which is open ground in the photo
function clearSquare() { const m = D.buildings[18760], a = m[4] / 1000, C = Math.cos(a), N = Math.sin(a), F = m[2] / 20; D.buildings.forEach((b, i) => { if (i === 18760) return; const x = (b[0] - m[0]) / 10, z = (b[1] - m[1]) / 10, u = x * C + z * N, v = -x * N + z * C; if (u > F - 1 && u < F + 41 && Math.abs(v) < 23.5 && b[2] * b[3] < 26000) { D.special.add(i); D.gone.add(i); } }); }
function indexBuildings() { D.gone = new Set(); { let m = 1e9; D.buildings.forEach((b, i) => { const d = Math.hypot(b[0] / 10 - 93, b[1] / 10 + 492); if (b[2] > 240 && d < m) { m = d; PIN.police = i; } }); } D.special = new Set(); [18760, 19479, 5148, 19093, 5225, 5226, 5266, 5267, 17369, 17370, 17372, 17571, 17576, 19021, 19022, 19045, 19060, 19063, 19087, 19120, 19123, 19124, 19125, 19551, 4978, 4981, 15140, 19559, 19556, 19555, 19540, 19561, 19083, 19033, 3148, 9236, 8655, 17589, 17591, 17592, 17595, 17697, 17698, 17703, 17720, 17713, 17710, 17709, 17596, 17597, 17603, 17590, PIN.police].forEach(i => D.special.add(i)); D.places.forEach(p => { if (p.b != null && ['pagoda', 'mosque', 'church'].includes(p.k)) D.special.add(p.b); }); D.buildings.forEach((b, i) => { if (!b[2]) { D.special.add(i); D.gone.add(i); } });
  // small unmapped sheds inside a school yard would stand in the middle of the playground: the yards are built by hand
  for (const p of D.places) if (p.k === 'school' && p.poly) D.buildings.forEach((b, i) => { if (D.special.has(i)) return; const x = b[0] / 10, z = b[1] / 10; let q = false; for (let a = 0, e = p.poly.length - 1; a < p.poly.length; e = a++) { const A = p.poly[a], E = p.poly[e]; if (A[1] > z !== E[1] > z && x < (E[0] - A[0]) * (z - A[1]) / (E[1] - A[1]) + A[0]) q = !q; } if (q) { D.special.add(i); D.gone.add(i); } });
  for (const i of D.cleared || []) { D.special.add(i); D.gone.add(i); }
  D.open = new Set(); for (const p of D.places) if (p.k === 'market' && p.b != null) { D.special.add(p.b); D.open.add(p.b); }
  D.special.add(19020); D.gone.add(19020); // shed on the line of the THCS gate
  clearSquare(); D.buildings.forEach((b, i) => { if (i === 19479 || i === 5148 || i === 19123 || i === 4978 || D.open.has(i) || D.gone.has(i)) return; if (b[6] !== 1) addSolid(b[0] / 10, b[1] / 10, b[2] / 10, b[3] / 10, b[4] / 1000, landH(b[0] / 10, b[1] / 10) + b[5] / 10); else addSolid(b[0] / 10, b[1] / 10, b[2] / 10, b[3] / 10, b[4] / 1000, landH(b[0] / 10, b[1] / 10) + b[5] / 10 + 1); }); }
const out = { x: 0, z: 0, hit: false };
export function collide(x, z, r, y) {        // push a circle out of building boxes
  out.x = x; out.z = z; out.hit = false;
  for (const o of bgrid.get(key(bi(x), bi(z))) || []) {
    if (y > o.top || y + 1.6 < o.low) continue; const dx = out.x - o.x, dz = out.z - o.z, u = dx * o.c + dz * o.s, v = -dx * o.s + dz * o.c, pu = o.hl + r - Math.abs(u), pv = o.hw + r - Math.abs(v);
    if (pu <= 0 || pv <= 0) continue; out.hit = true; let nu = u, nv = v; if (pu < pv) nu += pu * Math.sign(u || 1); else nv += pv * Math.sign(v || 1);
    out.x = o.x + nu * o.c - nv * o.s; out.z = o.z + nu * o.s + nv * o.c;
  } return out;
}
// where a straight line along one axis first meets a model from outside: axis 0 x, 1 y, 2 z, coming from the side of sign s; p and q are the other two coordinates in order
export function hitAxis(g, ax, s, p, q) { const P = g.attributes.position.array, I = g.index?.array, n = I ? I.length : P.length / 3, u = ax === 0 ? 1 : 0, v = ax === 2 ? 1 : 2; let m = null; for (let t = 0; t < n; t += 3) { const a = (I ? I[t] : t) * 3, b = (I ? I[t + 1] : t + 1) * 3, c = (I ? I[t + 2] : t + 2) * 3, au = P[a + u] - p, bu = P[b + u] - p, cu = P[c + u] - p; if (au > 0 && bu > 0 && cu > 0 || au < 0 && bu < 0 && cu < 0) continue; const av = P[a + v] - q, bv = P[b + v] - q, cv = P[c + v] - q; if (av > 0 && bv > 0 && cv > 0 || av < 0 && bv < 0 && cv < 0) continue; const x = bu * cv - bv * cu, y = cu * av - cv * au, z = au * bv - av * bu, D = x + y + z; if (!D || (x < 0 || y < 0 || z < 0) && (x > 0 || y > 0 || z > 0)) continue; const h = (x * P[a + ax] + y * P[b + ax] + z * P[c + ax]) / D; if (m === null || h * s > m * s) m = h; } return m; }
// ---- geometry soup: position, normal, colour, info(u, v, width, code+seed)
const GM = new THREE.Matrix4(), GV = new THREE.Vector3(), GS = new THREE.Vector3(), GQ = new THREE.Quaternion(), GE = new THREE.Euler(), GN = new THREE.Matrix3();
export const lean = g => { g.computeBoundingSphere(); const f = function () { this.array = null; }; for (const k in g.attributes) g.attributes[k].onUpload(f); g.index?.onUpload(f); return g; };
export class Soup {
  constructor(split) { this.split = split; this.fx = []; this.wx = []; this.ly = 0; this.p = []; this.n = []; this.c = []; this.f = []; this.ix = []; this.k = 0; this.m = null; }
  at(x, y, z, a = 0) { const c = Math.cos(a), s = Math.sin(a); this.m = [c, s, x, y, z]; return this; }
  v(x, y, z, nx, ny, nz, c, u = 0, w = 0, W = 0, code = 0) {
    const m = this.m; if (m) { const X = x * m[0] - z * m[1] + m[2], Z = x * m[1] + z * m[0] + m[4], NX = nx * m[0] - nz * m[1]; nz = nx * m[1] + nz * m[0]; nx = NX; x = X; z = Z; y += m[3]; }
    this.p.push(x, y, z); this.n.push(nx, ny, nz); this.c.push(c[0], c[1], c[2], (c[3] ?? this.ly) / 31); this.f.push(u, w, W, code); return this.k++;
  }
  quad(a, b, c, d, cl, uv, W = 0, code = 0) { // counter-clockwise seen from outside
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = d[0] - a[0], vy = d[1] - a[1], vz = d[2] - a[2];
    let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l;
    const q = uv || [0, 0, 0, 0, 0, 0, 0, 0], i = this.k; [a, b, c, d].forEach((p, j) => this.v(p[0], p[1], p[2], nx, ny, nz, cl, q[j * 2], q[j * 2 + 1], W, code));
    this.ix.push(i, i + 1, i + 2, i, i + 2, i + 3);
  }
  tri(a, b, c, cl) { const i = this.k, ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2]; let n = [uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx]; const l = Math.hypot(...n) || 1; n = n.map(q => q / l); for (const p of [a, b, c]) this.v(...p, ...n, cl); this.ix.push(i, i + 1, i + 2); }
  // split soups keep boxes, tubes and merged shapes apart, so that a house far away is drawn as walls and roof only
  fine(f) { if (!this.split) return f(); const k = this.ix; this.ix = this.fx; f(); this.ix = k; }
  far(f) { if (!this.split) return; const k = this.ix; this.ix = this.wx; f(); this.ix = k; }
  box(...a) { this.fine(() => this.box1(...a)); }
  tube(...a) { this.fine(() => this.tube1(...a)); }
  geo(...a) { this.fine(() => this.geo1(...a)); }
  box1(x, y, z, sx, sy, sz, cl, noBottom = true) { // y = bottom
    const a = x - sx / 2, b = x + sx / 2, c = z - sz / 2, d = z + sz / 2, t = y + sy;
    this.quad([a, y, d], [b, y, d], [b, t, d], [a, t, d], cl); this.quad([b, y, c], [a, y, c], [a, t, c], [b, t, c], cl);
    this.quad([b, y, d], [b, y, c], [b, t, c], [b, t, d], cl); this.quad([a, y, c], [a, y, d], [a, t, d], [a, t, c], cl);
    this.quad([a, t, d], [b, t, d], [b, t, c], [a, t, c], cl); if (!noBottom) this.quad([a, y, c], [b, y, c], [b, y, d], [a, y, d], cl);
  }
  tube1(pts, rs, cl, sides = 6) { // tapered tube through points
    for (let i = 0; i < pts.length - 1; i++) { const A = pts[i], B = pts[i + 1], d = new THREE.Vector3(B[0] - A[0], B[1] - A[1], B[2] - A[2]).normalize(), u = new THREE.Vector3(Math.abs(d.y) > .9 ? 1 : 0, Math.abs(d.y) > .9 ? 0 : 1, 0).cross(d).normalize(), w = d.clone().cross(u), st = this.k;
      for (let j = 0; j <= sides; j++) { const t = j / sides * Math.PI * 2, c = Math.cos(t), s = Math.sin(t), nx = u.x * c + w.x * s, ny = u.y * c + w.y * s, nz = u.z * c + w.z * s; this.v(A[0] + nx * rs[i], A[1] + ny * rs[i], A[2] + nz * rs[i], nx, ny, nz, cl); this.v(B[0] + nx * rs[i + 1], B[1] + ny * rs[i + 1], B[2] + nz * rs[i + 1], nx, ny, nz, cl); }
      for (let j = 0; j < sides; j++) { const q = st + j * 2; this.ix.push(q, q + 2, q + 1, q + 1, q + 2, q + 3); } }
  }
  geo1(g, cl, x = 0, y = 0, z = 0, sx = 1, sy = sx, sz = sx, rx = 0, ry = 0, rz = 0) { // merge any THREE geometry
    const e = GM.compose(GV.set(x, y, z), GQ.setFromEuler(GE.set(rx, ry, rz)), GS.set(sx, sy, sz)).elements, t = GN.getNormalMatrix(GM).elements, q = g, P = q.attributes.position, p = P.array, Q = q.attributes.normal.array, st = this.k, plain = P.itemSize === 3 && !P.isInterleavedBufferAttribute && !P.normalized && Q.constructor === Float32Array;
    if (!plain) throw Error('geo'); for (let i = 0, n = P.count * 3; i < n; i += 3) { const X = p[i], Y = p[i + 1], Z = p[i + 2], U = Q[i], V = Q[i + 1], W = Q[i + 2]; let a = t[0] * U + t[3] * V + t[6] * W, b = t[1] * U + t[4] * V + t[7] * W, c = t[2] * U + t[5] * V + t[8] * W; const l = Math.sqrt(a * a + b * b + c * c) || 1; this.v(e[0] * X + e[4] * Y + e[8] * Z + e[12], e[1] * X + e[5] * Y + e[9] * Z + e[13], e[2] * X + e[6] * Y + e[10] * Z + e[14], a / l, b / l, c / l, cl); }
    if (q.index) for (const i of q.index.array) this.ix.push(st + i); else for (let i = 0; i < P.count; i++) this.ix.push(st + i);
  }
  // cut one big soup into squares, so that only the squares in sight are drawn; in each, big faces first and small parts (under .3 m2) last, left out far away
  chop(size) {
    const M = new Map(), p = this.p, ix = this.ix; for (let t = 0; t < ix.length; t += 3) { const a = ix[t] * 3, b = ix[t + 1] * 3, c = ix[t + 2] * 3, i = Math.floor((p[a] + p[b] + p[c]) / 3 / size), j = Math.floor((p[a + 2] + p[b + 2] + p[c + 2]) / 3 / size), k = i + ',' + j;
      let o = M.get(k); if (!o) M.set(k, o = { x: (i + .5) * size, z: (j + .5) * size, h: size / 2, S: new Soup(true), v: new Map() }); const ux = p[b] - p[a], uy = p[b + 1] - p[a + 1], uz = p[b + 2] - p[a + 2], vx = p[c] - p[a], vy = p[c + 1] - p[a + 1], vz = p[c + 2] - p[a + 2], to = Math.hypot(uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx) > .6 ? o.S.ix : o.S.fx;
      for (let e = 0; e < 3; e++) { const q = ix[t + e]; let n = o.v.get(q); if (n === undefined) { const S = o.S; o.v.set(q, n = S.k++); for (let d = 0; d < 3; d++) { S.p.push(p[q * 3 + d]); S.n.push(this.n[q * 3 + d]); } for (let d = 0; d < 4; d++) { S.c.push(this.c[q * 4 + d]); S.f.push(this.f[q * 4 + d]); } } to.push(n); } }
    return [...M.values()]; }
  build() {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    const N = new Int8Array(this.n.length), C = new Uint16Array(this.c.length); for (let i = 0; i < N.length; i++) N[i] = Math.round(this.n[i] * 127); for (let i = 0; i < C.length; i++) { const v = this.c[i]; C[i] = v <= 0 ? 0 : v >= 1 ? 65535 : v * 65535; }
    g.setAttribute('normal', new THREE.BufferAttribute(N, 3, true)); g.setAttribute('color', new THREE.BufferAttribute(C, 4, true));
    const w = this.wx.length, m = w + this.ix.length; if (this.split) { const o = this.ix; this.ix = this.wx; for (const l of [o, this.fx]) for (let i = 0; i < l.length; i++) this.ix.push(l[i]); g.userData = { w, m, n: this.ix.length }; } // draw range: far [0, m), near [w, n)
    g.setAttribute('info', new THREE.Float32BufferAttribute(this.f, 4)); g.setIndex(this.k > 65535 ? new THREE.Uint32BufferAttribute(this.ix, 1) : new THREE.Uint16BufferAttribute(this.ix, 1)); return g;
  }
}
