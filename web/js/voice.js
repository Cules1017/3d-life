// The spoken lines, all in one file (made once by tools/voice.py). No voice service is called while playing.
// A line that has no recording falls back to the browser's own Vietnamese voice.
import { LINES } from './voices.js';
let pack = null, now = null, want = 0, busy = false;
export const loadVoices = () => pack ||= fetch('a/vo.mp3').then(r => { if (!r.ok) throw Error(r.status); return r.arrayBuffer(); }).catch(e => { console.warn('voices', e); pack = null; return null; });
const fnv = s => { let h = 2166136261; for (const b of new TextEncoder().encode(s)) h = Math.imul(h ^ b, 16777619) >>> 0; return h.toString(16).padStart(8, '0'); };
export const keyOf = (who, text) => fnv(who.toLowerCase().trim() + '|' + text.trim());
export function shush() { want++; busy = false; if (now) { now.pause(); URL.revokeObjectURL(now.src); now = null; } }
export function say(who, text, vol = 1, then) {
  shush(); return play(who, text, vol, then);
}
export const speaking = () => busy;
// several passages one after the other, such as a letter or an ending; what has no recording is passed over
export function read(list, vol = 1) { shush(); const id = want, step = i => { while (i < list.length && !LINES[keyOf(...list[i])]) i++; if (i < list.length && id === want) play(...list[i], vol, () => { busy = i + 1 < list.length; setTimeout(() => step(i + 1), 450); }); else if (id === want) busy = false; }; step(0); }
function play(who, text, vol, then) {
  const at = LINES[keyOf(who, text)]; if (!at) return false; const id = want; busy = true;
  loadVoices().then(b => { if (id !== want) return; const end = () => { if (id === want) { busy = false; then?.(); } }; if (!b) return end(); const a = now = new Audio(URL.createObjectURL(new Blob([new Uint8Array(b, at[0], at[1])], { type: 'audio/mpeg' }))); a.volume = Math.min(1, vol); a.onended = a.onerror = end; a.play().catch(end); }); return true;
}
