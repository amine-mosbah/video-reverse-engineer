// score-kit.js: a small synth kit for coded, original film scores in Web Audio.
// No samples and no licences to clear: every sound is an oscillator or seeded noise.
// render_music.mjs loads this file, then the production's music/arrangement.js, which defines
//   function arrange(k, C) { ... }   // k = the kit below, C = the film's cues (cues.json "cues")
// and renders it offline (OfflineAudioContext) to a 48 kHz stereo WAV.
// Everything is deterministic: the noise comes from a seeded generator, never Math.random().
function createKit(ac, opts) {
  const SR = ac.sampleRate, B = opts.beat || 0.5;
  let seed = opts.seed || 1;
  const rnd = () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const hz = (m) => 440 * Math.pow(2, (m - 69) / 12);
  const NOTE = { C: 0, Db: 1, D: 2, Eb: 3, E: 4, F: 5, Gb: 6, G: 7, Ab: 8, A: 9, Bb: 10, B: 11 };
  const m = (n) => { const r = /^([A-G]b?)(-?\d)$/.exec(n); if (!r) throw new Error("bad note " + n); return 12 * (+r[2] + 1) + NOTE[r[1]]; };
  const ms = (a) => a.map(m);

  // ---- buses: master (glue compressor), reverb, tempo delay, and a "pump" bus the kick ducks ----
  const master = ac.createGain(); master.gain.value = opts.master || 0.5;
  const comp = ac.createDynamicsCompressor(); comp.threshold.value = -15; comp.ratio.value = 3; comp.attack.value = 0.008; comp.release.value = 0.22;
  master.connect(comp); comp.connect(ac.destination);
  const noiseBuf = (() => { const b = ac.createBuffer(1, SR * 2, SR), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = rnd() * 2 - 1; return b; })();
  const verb = ac.createConvolver();
  verb.buffer = (() => { const len = SR * 3, b = ac.createBuffer(2, len, SR); for (let c = 0; c < 2; c++) { const d = b.getChannelData(c); for (let i = 0; i < len; i++) d[i] = (rnd() * 2 - 1) * Math.pow(1 - i / len, 2.8); } return b; })();
  const verbOut = ac.createGain(); verbOut.gain.value = 0.34; verb.connect(verbOut); verbOut.connect(master);
  const dly = ac.createDelay(2); dly.delayTime.value = B * 0.75; const fb = ac.createGain(); fb.gain.value = 0.26; const dlyOut = ac.createGain(); dlyOut.gain.value = 0.28;
  const dlp = ac.createBiquadFilter(); dlp.type = "lowpass"; dlp.frequency.value = 4200;
  dly.connect(dlp); dlp.connect(fb); fb.connect(dly); dlp.connect(dlyOut); dlyOut.connect(master); dlyOut.connect(verb);
  const pump = ac.createGain(); pump.connect(master);
  const sfxBus = ac.createGain(); sfxBus.gain.value = opts.sfx === undefined ? 1 : opts.sfx; sfxBus.connect(master);

  // route a node: dry to dest, plus reverb and delay sends, with a pan
  const send = (node, v = 0, d = 0, pan = 0, dest = master) => {
    const p = ac.createStereoPanner(); p.pan.value = pan; node.connect(p); p.connect(dest);
    if (v) { const g = ac.createGain(); g.gain.value = v; p.connect(g); g.connect(verb); }
    if (d) { const g = ac.createGain(); g.gain.value = d; p.connect(g); g.connect(dly); }
  };
  const env = (g, t, a, peak, hold, rel) => { g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(peak, t + a); g.gain.setValueAtTime(peak, t + a + hold); g.gain.exponentialRampToValueAtTime(0.0001, t + a + hold + rel); };
  const noise = (t, dur, type, f, q, gainEnv, dest, v = 0, pan = 0) => {
    const s = ac.createBufferSource(), fl = ac.createBiquadFilter(), g = ac.createGain(); s.buffer = noiseBuf; s.loop = true;
    fl.type = type; fl.frequency.value = f; fl.Q.value = q; gainEnv(g, fl); s.connect(fl); fl.connect(g); send(g, v, 0, pan, dest);
    s.start(t, rnd()); s.stop(t + dur + 0.05);
  };

  // ---- drums ----
  function kick(t, v = 1, duck = true) {
    const o = ac.createOscillator(), g = ac.createGain(); o.frequency.setValueAtTime(130, t); o.frequency.exponentialRampToValueAtTime(42, t + 0.14);
    env(g, t, 0.002, 0.85 * v, 0.03, 0.36); o.connect(g); send(g); o.start(t); o.stop(t + 0.55);
    if (duck) { pump.gain.setValueAtTime(1, t); pump.gain.linearRampToValueAtTime(0.4, t + 0.012); pump.gain.linearRampToValueAtTime(1, t + 0.3); }
  }
  function snap(t, v = 1) { noise(t, 0.2, "bandpass", 2600, 1.4, (g) => env(g, t, 0.001, 0.3 * v, 0, 0.09), master, 0.35, 0.1); }
  function clap(t, v = 1) { [0, 0.012, 0.024].forEach((o, i) => noise(t + o, 0.25, "bandpass", 1500, 0.9, (g) => env(g, t + o, 0.001, (i === 2 ? 0.32 : 0.18) * v, 0, i === 2 ? 0.16 : 0.03), master, 0.3)); }
  function shaker(t, v = 1, pan = 0.3) { noise(t, 0.1, "bandpass", 7000, 0.8, (g) => { g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.05 * v, t + 0.012); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.07); }, master, 0.05, pan); }
  function hat(t, v = 1, open = false) { noise(t, open ? 0.35 : 0.08, "highpass", 8000, 0.7, (g) => env(g, t, 0.001, 0.06 * v, 0, open ? 0.28 : 0.04), master, 0.05, 0.15); }

  // ---- tonal ----
  function sub(t, note, dur, v = 1) { const o = ac.createOscillator(), g = ac.createGain(); o.type = "sine"; o.frequency.value = hz(note); env(g, t, 0.01, 0.26 * v, dur * 0.6, dur * 0.4); o.connect(g); send(g, 0, 0, 0, pump); o.start(t); o.stop(t + dur + 0.1); }
  function bass(t, note, dur, v = 1) {
    const o = ac.createOscillator(), o2 = ac.createOscillator(), lp = ac.createBiquadFilter(), g = ac.createGain();
    o.type = "triangle"; o.frequency.value = hz(note); o2.type = "sawtooth"; o2.frequency.value = hz(note); o2.detune.value = 6;
    lp.type = "lowpass"; lp.Q.value = 2; lp.frequency.setValueAtTime(700, t); lp.frequency.exponentialRampToValueAtTime(160, t + dur);
    env(g, t, 0.005, 0.17 * v, dur * 0.4, dur * 0.6); o.connect(lp); o2.connect(lp); lp.connect(g); send(g, 0, 0, 0, pump);
    o.start(t); o2.start(t); o.stop(t + dur + 0.1); o2.stop(t + dur + 0.1);
  }
  function pad(t0, t1, notes, v = 1, cut = 1200, att = 0.6, rel = 0.6) {
    const g = ac.createGain(), lp = ac.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.value = cut; lp.Q.value = 0.5;
    g.gain.setValueAtTime(0, t0); g.gain.linearRampToValueAtTime(0.045 * v, t0 + att); g.gain.setValueAtTime(0.045 * v, Math.max(t0 + att, t1 - rel)); g.gain.linearRampToValueAtTime(0, t1);
    notes.forEach((n) => [-9, 0, 9].forEach((det) => { const o = ac.createOscillator(); o.type = det ? "sawtooth" : "triangle"; o.frequency.value = hz(n); o.detune.value = det; o.connect(lp); o.start(t0); o.stop(t1 + 0.05); }));
    lp.connect(g); send(g, 0.6, 0, 0, pump);
  }
  function keys(t, note, v = 1, pan = 0, len = 1.4) { // soft FM electric piano
    const car = ac.createOscillator(), mod = ac.createOscillator(), mg = ac.createGain(), g = ac.createGain();
    car.frequency.value = hz(note); mod.frequency.value = hz(note) * 2; mg.gain.setValueAtTime(hz(note) * 1.6, t); mg.gain.exponentialRampToValueAtTime(hz(note) * 0.1, t + 0.6);
    mod.connect(mg); mg.connect(car.frequency); env(g, t, 0.004, 0.06 * v, 0.02, len); car.connect(g); send(g, 0.45, 0.12, pan);
    car.start(t); mod.start(t); car.stop(t + len + 0.1); mod.stop(t + len + 0.1);
  }
  function pluck(t, note, v = 1, pan = 0, cut = 3000) { // short glassy blip for arps
    const o = ac.createOscillator(), o2 = ac.createOscillator(), lp = ac.createBiquadFilter(), g = ac.createGain(), g2 = ac.createGain();
    o.type = "sine"; o2.type = "square"; o.frequency.value = hz(note); o2.frequency.value = hz(note + 12) * 1.002; g2.gain.value = 0.18;
    o2.connect(g2); g2.connect(lp); o.connect(lp); lp.type = "lowpass"; lp.frequency.setValueAtTime(cut, t); lp.frequency.exponentialRampToValueAtTime(500, t + 0.16);
    env(g, t, 0.002, 0.05 * v, 0, 0.2); lp.connect(g); send(g, 0.3, 0.45, pan); o.start(t); o2.start(t); o.stop(t + 0.3); o2.stop(t + 0.3);
  }
  function bell(t, note, v = 1, pan = 0) { [1, 2.76, 5.4].forEach((r, i) => { const o = ac.createOscillator(), g = ac.createGain(); o.frequency.value = hz(note) * r; env(g, t, 0.003, (0.05 / (i + 1)) * v, 0, 1.8 / (i + 1)); o.connect(g); send(g, 0.6, 0.3, pan); o.start(t); o.stop(t + 2.2); }); }
  function swell(t0, t1, v = 1) { // reversed air into a hit
    noise(t0, t1 - t0, "bandpass", 500, 1.6, (g, f) => { f.frequency.setValueAtTime(500, t0); f.frequency.exponentialRampToValueAtTime(5200, t1); g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(0.12 * v, t1 - 0.02); g.gain.linearRampToValueAtTime(0, t1); }, master, 0.3);
  }
  function boom(t, v = 1, f = 62) { const o = ac.createOscillator(), g = ac.createGain(); o.frequency.setValueAtTime(f, t); o.frequency.exponentialRampToValueAtTime(30, t + 1.2); env(g, t, 0.004, 0.8 * v, 0.05, 1.7); o.connect(g); send(g, 0.35); o.start(t); o.stop(t + 2.1); }

  // ---- synthesised UI sound effects (go to sfxBus; level them with opts.sfx) ----
  function tick(t, v = 1, pan = 0) { // one key press
    noise(t, 0.05, "bandpass", 3200 + rnd() * 1800, 2.2, (g) => env(g, t, 0.0008, 0.16 * v, 0, 0.025), sfxBus, 0.04, pan);
    const o = ac.createOscillator(), g = ac.createGain(); o.frequency.value = 180 + rnd() * 40; env(g, t, 0.001, 0.05 * v, 0, 0.03); o.connect(g); send(g, 0, 0, pan, sfxBus); o.start(t); o.stop(t + 0.06);
  }
  function typing(t0, t1, cps, v = 1) { for (let t = t0, i = 0; t < t1; t += 1 / cps, i++) tick(t + (rnd() - 0.5) * 0.012, v * (0.7 + 0.3 * rnd()), (i % 3 - 1) * 0.15); }
  function click(t, v = 1) { // mouse click: a short bright transient and a low body
    noise(t, 0.04, "highpass", 2500, 0.8, (g) => env(g, t, 0.0005, 0.35 * v, 0, 0.018), sfxBus, 0.05);
    const o = ac.createOscillator(), g = ac.createGain(); o.frequency.setValueAtTime(900, t); o.frequency.exponentialRampToValueAtTime(240, t + 0.03); env(g, t, 0.0005, 0.12 * v, 0, 0.04); o.connect(g); send(g, 0.05, 0, 0, sfxBus); o.start(t); o.stop(t + 0.08);
  }
  function pop(t, v = 1, pitch = 1) { const o = ac.createOscillator(), g = ac.createGain(); o.type = "sine"; o.frequency.setValueAtTime(420 * pitch, t); o.frequency.exponentialRampToValueAtTime(980 * pitch, t + 0.05); env(g, t, 0.002, 0.14 * v, 0.01, 0.09); o.connect(g); send(g, 0.2, 0, 0, sfxBus); o.start(t); o.stop(t + 0.18); }
  function whoosh(t, dur = 0.6, v = 1, up = true) {
    noise(t, dur, "bandpass", 600, 1.1, (g, f) => { f.frequency.setValueAtTime(up ? 400 : 3500, t); f.frequency.exponentialRampToValueAtTime(up ? 3500 : 400, t + dur); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.16 * v, t + dur * 0.55); g.gain.exponentialRampToValueAtTime(0.0001, t + dur); }, sfxBus, 0.25);
  }
  function shimmer(t, v = 1, root = 84) { [0, 4, 7, 11, 14, 19].forEach((iv, i) => { const tt = t + i * 0.045, o = ac.createOscillator(), g = ac.createGain(); o.frequency.value = hz(root + iv); env(g, tt, 0.003, 0.03 * v, 0, 1.2); o.connect(g); send(g, 0.7, 0.4, (i % 2 ? 0.4 : -0.4), sfxBus); o.start(tt); o.stop(tt + 1.4); }); }
  function thud(t, v = 1) { const o = ac.createOscillator(), g = ac.createGain(); o.frequency.setValueAtTime(110, t); o.frequency.exponentialRampToValueAtTime(48, t + 0.12); env(g, t, 0.002, 0.4 * v, 0.01, 0.18); o.connect(g); send(g, 0.1, 0, 0, sfxBus); o.start(t); o.stop(t + 0.3); }

  return { ac, SR, B, rnd, hz, m, ms, master, verb, dly, pump, sfxBus, send, env,
    kick, snap, clap, shaker, hat, sub, bass, pad, keys, pluck, bell, swell, boom,
    tick, typing, click, pop, whoosh, shimmer, thud };
}

// 16 bit stereo WAV of the first `dur` seconds with a short fade out, as base64 (so it crosses the page boundary).
function encodeWav(buf, dur, fadeS) {
  const SR = buf.sampleRate, L = buf.getChannelData(0), R = buf.getChannelData(1);
  const n = Math.min(L.length, Math.floor(dur * SR)), dv = new DataView(new ArrayBuffer(44 + n * 4));
  const ws = (o, s) => { for (let i = 0; i < s.length; i++) dv.setUint8(o + i, s.charCodeAt(i)); };
  ws(0, "RIFF"); dv.setUint32(4, 36 + n * 4, true); ws(8, "WAVE"); ws(12, "fmt "); dv.setUint32(16, 16, true); dv.setUint16(20, 1, true); dv.setUint16(22, 2, true);
  dv.setUint32(24, SR, true); dv.setUint32(28, SR * 4, true); dv.setUint16(32, 4, true); dv.setUint16(34, 16, true); ws(36, "data"); dv.setUint32(40, n * 4, true);
  const fo = Math.floor((fadeS || 0.5) * SR);
  for (let i = 0; i < n; i++) { const k = i > n - fo ? (n - i) / fo : 1; dv.setInt16(44 + i * 4, Math.max(-1, Math.min(1, L[i] * k)) * 32767, true); dv.setInt16(46 + i * 4, Math.max(-1, Math.min(1, R[i] * k)) * 32767, true); }
  const bytes = new Uint8Array(dv.buffer); let bin = ""; for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
  return btoa(bin);
}

window.renderMusic = async function (C, opts) {
  const SR = 48000, ac = new OfflineAudioContext(2, Math.ceil((C.duration + 2) * SR), SR);
  const k = createKit(ac, { seed: opts.seed, beat: C.beat, sfx: opts.sfx, master: opts.master });
  await arrange(k, C); // defined by the production's music/arrangement.js
  const buf = await ac.startRendering();
  return encodeWav(buf, C.duration, opts.fade);
};
