// Score for the narrated template: a calm bed that leaves room for the voice (mix.py ducks it further).
// 96 BPM in D minor into F major. A soft pulse and pad under the lines, a quiet bell as each line starts,
// a swell into the end card, and a major bloom for the logo. Lines come from C.lines (their t0 and t1).
function arrange(k, C) {
  const B = C.beat, BAR = 4 * B, m = k.m, ms = k.ms, END = C.end, D = C.duration;
  const prog = [ms(["D2", "A2", "F3", "C4"]), ms(["Bb1", "F2", "D3", "A3"]), ms(["F2", "C3", "A3", "E4"]), ms(["C2", "G2", "E3", "D4"])];
  const roots = ms(["D1", "Bb0", "F1", "C1"]);
  for (let t = 0, i = 0; t < END - 0.01; t += BAR, i++) {
    const ch = i % 4, t1 = Math.min(t + BAR, END) + 0.05;
    k.pad(t, t1, prog[ch], 0.9, 900, i === 0 ? 0.8 : 0.1, 0.15);
    k.sub(t, roots[ch] + 12, Math.min(BAR, END - t), 0.6);
  }
  for (let t = 0, i = 0; t < END - 0.01; t += B, i++) {
    if (t >= C.lines[0].t0 - 0.05) { if (i % 2 === 0) k.kick(t, 0.45); k.shaker(t + B / 2, 0.5); }
    if (i % 2 === 1) k.pluck(t, prog[Math.floor(t / BAR) % 4][3] + 12, 0.35, i % 4 === 1 ? -0.3 : 0.3, 1800);
  }
  C.lines.filter((l) => !l.end).forEach((l, i) => { k.bell(l.t0 - 0.02, m(["A5", "C6", "D6", "F6"][i % 4]), 0.35, 0); k.whoosh(l.t0 - 0.35, 0.45, 0.35, true); });
  k.swell(END - 1.0, END - 0.04, 0.7);
  k.boom(END, 0.6);
  k.pad(END, D + 0.6, ms(["F2", "C3", "G3", "A3", "C4", "E4"]), 1.4, 2000, 0.4, 2.2);
  ms(["C5", "F5", "G5", "A5", "C6"]).forEach((n, i) => k.bell(END + 0.15 + i * 0.14, n, 0.55, -0.4 + i * 0.2));
  k.shimmer(END + 0.3, 0.6, m("F6") - 12);
}
