// Route finding: along the roads and over the ferries for people and vehicles, along the water for boats.
// A route is a list of [x, z, kind] where kind is how you get to that point: 0 road or river, 1 ferry, 2 off the road on foot.
import { D, HALF, waterDepth, clamp } from './core.js';
let G, W;
function heap() { const K = [], V = []; return { get n() { return K.length; }, put(k, v) { let i = K.length; K.push(k); V.push(v); while (i) { const p = i - 1 >> 1; if (K[p] <= k) break; K[i] = K[p]; V[i] = V[p]; i = p; } K[i] = k; V[i] = v; }, get() { const r = [K[0], V[0]], k = K.pop(), v = V.pop(), n = K.length; if (n) { let i = 0; for (;;) { let c = 2 * i + 1; if (c >= n) break; if (c + 1 < n && K[c + 1] < K[c]) c++; if (k <= K[c]) break; K[i] = K[c]; V[i] = V[c]; i = c; } K[i] = k; V[i] = v; } return r; } }; }
export function graph() {
  if (G) return G; const n = [], e = [], id = new Map(), g = 5, key = (x, z) => Math.round(x / g) + '_' + Math.round(z / g), add = p => { id.set(key(p[0], p[1]), n.length); n.push([p[0], p[1]]); e.push([]); return n.length - 1; };
  const node = p => { for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) { const q = id.get(key(p[0] + i * g, p[1] + j * g)); if (q != null && Math.hypot(n[q][0] - p[0], n[q][1] - p[1]) < 5) return q; } return add(p); };
  const dist = (a, b) => Math.hypot(n[a][0] - n[b][0], n[a][1] - n[b][1]), link = (a, b, w, t = 0) => { e[a].push([b, w, t]); e[b].push([a, w, t]); }, ends = [];
  for (const r of D.roads) { let a = -1, s = -1; const slow = /footway|track|path/.test(r.c) ? 1.7 : /service|residential|unknown/.test(r.c) ? 1.25 : 1; for (const p of r.p) { const b = node(p); if (a >= 0 && a !== b) link(a, b, dist(a, b) * slow); a = b; if (s < 0) s = b; } ends.push(s, a); }
  const N = n.length, up = Int32Array.from({ length: N + 40 }, (_, i) => i), root = i => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; }, join = (a, b) => { up[root(a)] = root(b); }; for (let i = 0; i < N; i++) for (const [b] of e[i]) join(i, b);
  // roads the survey left a few metres apart
  const Q = 65, sq = new Map(), qk = (a, b) => a * 4096 + b; for (let i = 0; i < N; i++) { const k = qk(Math.floor(n[i][0] / Q), Math.floor(n[i][1] / Q)); (sq.get(k) || sq.set(k, []).get(k)).push(i); } // 65 m squares, so that only neighbours are compared
  const by = (i, R, f) => { const a = Math.floor(n[i][0] / Q), b = Math.floor(n[i][1] / Q), w = Math.ceil(R / Q); for (let x = a - w; x <= a + w; x++) for (let y = b - w; y <= b + w; y++) { const l = sq.get(qk(x, y)); if (l) for (const j of l) f(j); } };
  const gap = R => { for (const a of ends) { let b = -1, m = R; const ra = root(a); by(a, R, i => { const d = dist(i, a); if ((d < m || d === m && i < b) && root(i) !== ra) { m = d; b = i; } }); if (b >= 0) { link(a, b, m * 1.7); join(a, b); } } }; gap(16);
  for (const f of D.ferry) { const q = f.ends.map(p => { let b = 0, m = 1e9; for (let i = 0; i < N; i++) { const d = Math.hypot(n[i][0] - p.x, n[i][1] - p.z); if (d < m) { m = d; b = i; } } n.push([p.x, p.z]); e.push([]); link(n.length - 1, b, m * 1.3, m > 14 ? 2 : 0); join(n.length - 1, b); return n.length - 1; }); link(q[0], q[1], dist(q[0], q[1]) * 1.5 + 150, 1); join(q[0], q[1]); }
  // lanes with no mapped link to any road: a short walk across, never across water
  const dry = (a, b) => { const d = dist(a, b); for (let t = 4; t < d; t += 6) { const k = t / d; if (waterDepth(n[a][0] + (n[b][0] - n[a][0]) * k, n[a][1] + (n[b][1] - n[a][1]) * k) > .6) return false; } return true; };
  const comp = new Map(); for (let i = 0; i < N; i++) { const r = root(i); if (!comp.has(r)) comp.set(r, []); comp.get(r).push(i); } for (const c of [...comp.values()].sort((a, b) => a.length - b.length).slice(0, -1)) { let a = -1, b = -1, m = 260; const rc = root(c[0]); for (const i of c) by(i, m, j => { const d = dist(i, j); if (d < m && root(j) !== rc && dry(i, j)) { m = d; a = i; b = j; } }); if (a >= 0) { link(a, b, m * 3, 2); join(a, b); } }
  return G = { n, e, root, N };
}
const near = (x, z, ok) => { let b = -1, m = 1e18; for (let i = 0; i < G.N; i++) { const p = G.n[i], d = (p[0] - x) ** 2 + (p[1] - z) ** 2; if (d < m && (!ok || ok(i))) { m = d; b = i; } } return b; };
export function path(x0, z0, x1, z1) {
  graph(); const s = near(x0, z0); let q = near(x1, z1); const T = new Float64Array(G.n.length).fill(1e18), pr = new Int32Array(G.n.length).fill(-1), kd = new Uint8Array(G.n.length), H = heap(); if (G.root(q) !== G.root(s)) q = near(x1, z1, i => G.root(i) === G.root(s));
  T[s] = 0; H.put(0, s); while (H.n) { const [d, u] = H.get(); if (d > T[u]) continue; if (u === q) break; for (const [v, w, t] of G.e[u]) if (d + w < T[v]) { T[v] = d + w; pr[v] = u; kd[v] = t; H.put(d + w, v); } }
  const o = [[x1, z1, Math.hypot(x1 - G.n[q][0], z1 - G.n[q][1]) > 9 ? 2 : 0]]; for (let u = q; u >= 0; u = pr[u]) o.push([G.n[u][0], G.n[u][1], u === s ? Math.hypot(x0 - G.n[u][0], z0 - G.n[u][1]) > 9 ? 2 : 0 : kd[u]]); o.push([x0, z0, 0]); return o.reverse();
}
// boats: a grid of the water that is deep enough, keeping off the banks where the river is wide
const S = 12, M = Math.floor(2 * HALF / S);
export function river(x0, z0, x1, z1, season) {
  if (!W || W.s !== season) { const a = new Uint8Array(M * M), b = new Uint8Array(M * M); for (let j = 0; j < M; j++) for (let i = 0; i < M; i++) a[j * M + i] = waterDepth((i + .5) * S - HALF, (j + .5) * S - HALF) > .55 ? 1 : 0; for (let j = 2; j < M - 2; j++) for (let i = 2; i < M - 2; i++) { const k = j * M + i; if (a[k]) b[k] = a[k - 2] && a[k + 2] && a[k - 2 * M] && a[k + 2 * M] ? 1 : a[k - 1] && a[k + 1] && a[k - M] && a[k + M] ? 2 : 3; } W = { s: season, b }; }
  const b = W.b, cell = v => clamp(Math.floor((v + HALF) / S), 2, M - 3), spot = (x, z, R) => { const ci = cell(x), cj = cell(z); let q = -1, m = 1e9; for (let r = 0; r <= R && r * r <= m; r++) for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i += Math.abs(j) === r ? 1 : 2 * r || 1) { const I = ci + i, J = cj + j; if (I < 2 || J < 2 || I > M - 3 || J > M - 3 || !b[J * M + I]) continue; const d = i * i + j * j; if (d < m) { m = d; q = J * M + I; } } return q; };
  const s = spot(x0, z0, 6), q = spot(x1, z1, 170); if (s < 0 || q < 0) return null; const T = new Float32Array(M * M).fill(1e9), pr = new Int32Array(M * M).fill(-1), H = heap(), qi = q % M, qj = q / M | 0; let best = s, bd = 1e9; T[s] = 0; H.put(0, s);
  while (H.n) { const [, u] = H.get(), i = u % M, j = u / M | 0, h = Math.hypot(i - qi, j - qj); if (h < bd) { bd = h; best = u; if (u === q) break; } if (i < 2 || j < 2 || i > M - 3 || j > M - 3) continue; for (let y = -1; y < 2; y++) for (let x = -1; x < 2; x++) { if (!x && !y) continue; const v = u + y * M + x; if (!b[v] || x && y && !(b[u + x] && b[u + y * M])) continue; const d = T[u] + (x && y ? 1.414 : 1) * [0, 1, 1.5, 2.2][b[v]]; if (d < T[v] - 1e-4) { T[v] = d; pr[v] = u; H.put(d + Math.hypot(i + x - qi, j + y - qj), v); } } }
  let o = []; for (let u = best; u >= 0; u = pr[u]) o.push([(u % M + .5) * S - HALF, ((u / M | 0) + .5) * S - HALF, 0]); o.reverse(); for (let k = 0; k < 3; k++) o = o.map((p, i) => i && i < o.length - 1 ? [(o[i - 1][0] + p[0] * 2 + o[i + 1][0]) / 4, (o[i - 1][1] + p[1] * 2 + o[i + 1][1]) / 4, 0] : p);
  o.unshift([x0, z0, 0]); o.push([x1, z1, Math.hypot(x1 - o.at(-1)[0], z1 - o.at(-1)[1]) > 18 ? 2 : 0]); return o;
}
