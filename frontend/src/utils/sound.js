// Tiny WebAudio synth: no audio files, optional, off-switch in the header.
const KEY = "zumrad.sound";
let ctx;
let enabled = (() => { try { return localStorage.getItem(KEY) !== "off"; } catch { return true; } })();
const subs = new Set();

export const soundEnabled = () => enabled;
export function setSoundEnabled(v) {
  enabled = v;
  try { localStorage.setItem(KEY, v ? "on" : "off"); } catch { /* ignore */ }
  subs.forEach((f) => f(v));
}
export const onSoundChange = (f) => { subs.add(f); return () => subs.delete(f); };

function tone(freq, start, dur, { type = "sine", vol = 0.08 } = {}) {
  const t0 = ctx.currentTime + start;
  const o = ctx.createOscillator(), g = ctx.createGain();
  o.type = type; o.frequency.value = freq;
  g.gain.setValueAtTime(0.0001, t0);
  g.gain.exponentialRampToValueAtTime(vol, t0 + 0.02);
  g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
  o.connect(g).connect(ctx.destination);
  o.start(t0); o.stop(t0 + dur + 0.05);
}

export function play(name) {
  if (!enabled) return;
  try {
    ctx = ctx || new (window.AudioContext || window.webkitAudioContext)();
    if (ctx.state === "suspended") ctx.resume();
    if (name === "correct") { tone(523, 0, 0.14); tone(784, 0.1, 0.22); }
    else if (name === "almost") { tone(440, 0, 0.18, { type: "triangle" }); tone(523, 0.14, 0.2, { type: "triangle" }); }
    else if (name === "wrong") { tone(294, 0, 0.26, { type: "triangle", vol: 0.06 }); } // soft, low, short - never harsh
    else if (name === "done") { [523, 659, 784, 1047].forEach((f, i) => tone(f, i * 0.12, 0.25)); }
    else if (name === "badge") { [784, 988, 1175].forEach((f, i) => tone(f, i * 0.1, 0.3, { vol: 0.07 })); }
    else if (name === "tap") { tone(660, 0, 0.05, { vol: 0.04 }); }
  } catch { /* audio unavailable: silently continue */ }
}
