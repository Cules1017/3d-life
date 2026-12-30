// Loads the photo materials, scanned people, vehicles and trees made by tools/.
import { THREE, env } from './core.js';
export const A = { people: {}, veh: {}, tree: {} };
let box, dir; const cut = f => { const e = dir[f]; if (!e) throw Error('missing ' + f); return box.slice(e[0], e[0] + e[1]); };
// geometry is stored as gzipped byte planes of differences (tools/lod.mjs); put it back together
async function buf(f) { const e = dir[f], b = cut(f); if (!e[3]) return b; const s = new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()), out = new ArrayBuffer(e[2]), O = { 1: new Uint8Array(out), 2: new Uint16Array(out, 0, e[2] >> 1), 4: new Uint32Array(out, 0, e[2] >> 2) }; for (const [o, n, z, c] of e[3]) { const D = O[z], w = o / z; let p = o; for (let j = 0; j < c; j++, p += z * n) { let last = 0; for (let i = 0, a = w + j; i < n; i++, a += c) { let u = s[p + i]; if (z > 1) u |= s[p + n + i] << 8; if (z > 2) u = (u | s[p + 2 * n + i] << 16 | s[p + 3 * n + i] << 24) >>> 0; last = last + (u >>> 1 ^ -(u & 1)) | 0; D[a] = last; } } } return out; }
async function container(size, tick) { // one download with progress in bytes
  const r = await fetch('a/all.bin'); if (!r.ok) throw Error('all.bin ' + r.status); const d = new Uint8Array(size); let n = 0; if (!r.body) { box = await r.arrayBuffer(); return; }
  for (const q = r.body.getReader(); ;) { const { done, value } = await q.read(); if (done) break; d.set(value, n); n += value.length; tick(n / size); } if (n !== size) throw Error('all.bin cut short'); box = d.buffer;
}
const image = f => new Promise((ok, no) => { const m = new Image(), u = URL.createObjectURL(new Blob([cut(f)], { type: 'image/webp' })); m.onload = () => { URL.revokeObjectURL(u); ok(m); }; m.onerror = () => no(Error(f)); m.src = u; });
export async function texture(f, srgb = true, wrap = true) { const t = new THREE.Texture(await image(f)); t.flipY = false; if (srgb) t.colorSpace = THREE.SRGBColorSpace; if (wrap) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; t.needsUpdate = true; return t; }
async function layers(pre, n, size, srgb) { // stack equal images into one array texture
  const im = await Promise.all(Array.from({ length: n }, (_, i) => image(pre + i + '.webp'))), cv = document.createElement('canvas'); cv.width = cv.height = size; const cx = cv.getContext('2d', { willReadFrequently: true }), d = new Uint8Array(size * size * 4 * n);
  im.forEach((m, i) => { cx.drawImage(m, 0, 0, size, size); d.set(cx.getImageData(0, 0, size, size).data, i * size * size * 4); });
  const t = new THREE.DataArrayTexture(d, size, size, n); t.format = THREE.RGBAFormat; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; t.onUpdate = () => { t.image.data = null; t.onUpdate = null; }; return t; // the card has it now
}
const f32 = (b, o, n, k) => { const s = new Int16Array(b, o, n), r = new Float32Array(n); for (let i = 0; i < n; i++) r[i] = s[i] * k; return r; };
export function geometry(b, l, kind) { // the byte layouts written by tools/people.py, vehicles.py and trees.py
  const g = new THREE.BufferGeometry(), o = l.o, k = kind === 'p' ? 2.2 / 32767 : l.s / 32767; g.setAttribute('position', new THREE.BufferAttribute(f32(b, o[0], l.v * 3, k), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(b, o[1], l.v * 3), 3, true));
  if (kind === 't') g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(b, o[2], l.v * 2), 2)); else g.setAttribute('uv', new THREE.BufferAttribute(new Uint16Array(b, o[2], l.v * 2), 2, true));
  if (kind === 'p') { g.setAttribute('bi', new THREE.BufferAttribute(new Uint8Array(b, o[3], l.v * 4), 4)); g.setAttribute('bw', new THREE.BufferAttribute(new Uint8Array(b, o[4], l.v * 4), 4, true)); }
  if (kind === 'v') g.setAttribute('ex', new THREE.BufferAttribute(new Uint8Array(b, o[3], l.v * 4), 4));
  const io = o[kind === 't' ? 3 : kind === 'v' ? 4 : 5]; g.setIndex(new THREE.BufferAttribute(l.v > 65535 ? new Uint32Array(b, io, l.i) : new Uint16Array(b, io, l.i), 1)); return g;
}
export async function loadAssets(low, tick) {
  const m = await fetch('a/m.json').then(r => r.json()); A.m = m; dir = m.files; await container(Math.max(...Object.values(dir).map(e => e[0] + e[1] + (8 - e[1] % 8) % 8)), p => tick(p * .8)); let n = 0; const all = [], step = p => { all.push(p.then(x => { tick(.8 + .2 * ++n / all.length); return x; })); return p; };
  const S = low ? 256 : 512, N = m.tex.names.length;
  step(layers('m', N, S, true).then(t => { env.tD.value = t; })); step(layers('n', N, S, false).then(t => { env.tN.value = t; })); env.uAvg.value = m.tex.avg.map(a => new THREE.Vector3(...a)); step(texture('sky.webp', false).then(t => { env.tSky.value = t; }));
  step(buf('clips.bin').then(b => { A.clips = b; }));
  for (const [k, p] of Object.entries(m.people)) step(Promise.all([buf(`p_${k}.bin`), texture(`p_${k}.webp`, true, false)]).then(([b, t]) => { A.people[k] = { ...p, map: t, geo: p.lod.map(l => geometry(b, l, 'p')) }; }));
  for (const [k, p] of Object.entries(m.veh)) step(Promise.all([buf(`v_${k}.bin`), texture(`v_${k}.webp`, true, false), texture(`v_${k}_m.webp`, false, false)]).then(([b, t, r]) => { A.veh[k] = { ...p, map: t, orm: r, geo: p.lod.map(l => geometry(b, l, 'v')) }; }));
  for (const [k, p] of Object.entries(m.tree)) step(Promise.all([buf(`t_${k}.bin`), texture(`t_${k}_far.webp`, true, false), ...p.parts.map(q => texture('t_' + q.t))]).then(([b, far, ...t]) => { A.tree[k] = { ...p, farMap: far, near: p.parts.map((q, i) => ({ geo: geometry(b, q, 't'), map: t[i], cut: q.a })) }; }));
  await Promise.all(all); box = null;
}
