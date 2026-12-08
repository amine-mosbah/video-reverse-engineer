// An original score for the music-only demo, written against the film's cues (C) with score-kit.js (k).
// 120 BPM in F major. Sections follow the picture:
//   hook (0 to open)      felt keys over a sub, a ticking shaker, a soft pop for every meeting that drops in
//   open (open to turn)   the groove starts: kick on one and three, bass, the pops keep stacking (the week fills up)
//   turn (turn to plan)   a boom and a half time D minor pad under the typed line, typing ticks
//   plan (plan to end)    four on the floor, a bright pluck arp, a click and a bell chord when the plan runs,
//                         whooshes as the tasks fly in, a click and a shimmer on Approve
//   end                   F add9 bloom, bells climb with the logo, a held tail
// Keep every hit on a cue so picture and sound cannot drift. Change tempo, key and instruments per film.
function arrange(k, C) {
  const B = C.beat, BAR = 4 * B, m = k.m, ms = k.ms;
  const OP = C.open, TU = C.turn, PL = C.plan, AP = C.approve, END = C.end, D = C.duration;
  const prog = [ // F major: I vi IV V (F Dm Bb C), arp tones on top
    { root: m("F1"), pad: ms(["F2", "A2", "C3", "G3"]), arp: ms(["C5", "F5", "A5", "G5"]) },
    { root: m("D1"), pad: ms(["D2", "F2", "A2", "E3"]), arp: ms(["A4", "D5", "F5", "E5"]) },
    { root: m("Bb1"), pad: ms(["Bb1", "D2", "F2", "C3"]), arp: ms(["Bb4", "D5", "F5", "C5"]) },
    { root: m("C2"), pad: ms(["C2", "E2", "G2", "D3"]), arp: ms(["C5", "E5", "G5", "D5"]) },
  ];
  const chordAt = (t, t0) => prog[Math.floor((t - t0) / BAR + 1e-6) % 4];

  // hook: felt keys, sub, a quiet shaker like a ticking clock
  k.pad(0, OP + 0.2, ms(["F2", "C3", "A3", "E4"]), 0.85, 800, 0.05, 0.4);
  k.sub(0, m("F1"), OP, 0.7);
  ["A4", "C5", "F5"].forEach((n, i) => k.keys(0.02, m(n), 0.7 - 0.1 * i, -0.2 + 0.2 * i, 2.4));
  k.keys(C.hookEnd, m("G4"), 0.55, 0.2, 1.6);
  for (let t = B, i = 0; t < OP - 0.05; t += B / 2, i++) k.shaker(t, i % 2 ? 0.3 : 0.6, i % 2 ? 0.3 : -0.3);
  k.typing(C.hookType, C.hookEnd, C.cpsHook, 0.8);

  // open: the groove starts; every meeting that lands gets a pop, pitched up as the week fills
  for (let t = OP, i = 0; t < TU - 0.01; t += B, i++) {
    const ch = chordAt(t, OP);
    if (i % 2 === 0) k.kick(t, 0.75);
    k.shaker(t + B / 2, 0.8); k.hat(t + B / 2, 0.5);
    k.bass(t + B / 2, ch.root + 12, B * 0.42, 0.7);
  }
  for (let t = OP; t < TU; t += BAR) k.pad(t, Math.min(t + BAR, TU) + 0.05, chordAt(t, OP).pad, 0.8, 1300, 0.05, 0.1);
  C.meetings.forEach((mt, i) => { k.pop(mt.t + 0.04, 0.75, 1 + i * 0.035); k.thud(mt.t + 0.08, 0.35); });
  k.swell(TU - 1.0, TU - 0.04, 0.9);

  // turn: half time, darker, the typed line
  k.boom(TU, 0.9, 58);
  k.whoosh(TU - 0.35, 0.6, 0.8, false);
  k.pad(TU, PL + 0.2, ms(["D2", "A2", "F3", "C4", "E4"]), 1.1, 900, 0.1, 0.3);
  k.sub(TU, m("D1"), PL - TU, 0.85);
  for (let t = TU + 2 * B; t < PL - 0.05; t += 2 * B) k.kick(t, 0.5);
  k.typing(C.turnType, C.turnEnd, C.cpsTurn, 0.9);
  [0, 2].forEach((b, j) => k.keys(C.turnType + b * B, ms(["A4", "C5"])[j], 0.65, -0.2 + 0.4 * j, 1.6));
  k.swell(PL - 0.8, PL - 0.04, 0.7);
  k.whoosh(PL - 0.25, 0.55, 0.7, true);

  // plan and approve: the bright groove, a pluck arp, the clicks land on the cursor
  k.boom(PL, 0.45);
  for (let t = PL, i = 0; t < END - 0.01; t += B, i++) {
    const ch = chordAt(t, PL);
    k.kick(t, 0.85); if (i % 2 === 1) k.clap(t, 0.7);
    k.shaker(t + B / 2, 0.9); k.hat(t + B / 2, 0.6, i % 4 === 3);
    k.bass(t, ch.root, B * 0.3, 0.7); k.bass(t + B / 2, ch.root + 12, B * 0.4, 0.8);
    for (let j = 0; j < 4; j++) if (t + j * B / 4 >= C.click) k.pluck(t + j * B / 4, ch.arp[(i * 4 + j) % 4] + (j === 3 ? 12 : 0), 0.7, j % 2 ? 0.4 : -0.4, 2400);
  }
  for (let t = PL; t < END; t += BAR) k.pad(t, Math.min(t + BAR, END) + 0.05, chordAt(t, PL).pad, 0.95, 1700, 0.05, 0.1);
  k.click(C.click, 1); ["F5", "A5", "C6"].forEach((n, j) => k.bell(C.click + 0.03 + j * 0.06, m(n), 0.55, -0.3 + 0.3 * j));
  C.tasks.forEach((t) => k.whoosh(t.t - 0.05, 0.5, 0.6, true));
  C.tasks.forEach((t, i) => k.pop(t.t + 0.6, 0.6, 1.3 + 0.1 * i));
  k.typing(C.approveType, C.approveEnd, C.cpsApprove, 0.8);
  k.click(C.click2, 1); k.shimmer(C.approved + 0.02, 0.9, m("F6") - 12);
  k.swell(END - 0.9, END - 0.04, 0.7);

  // end: F add9 bloom, bells climb with the logo, a held tail
  k.boom(END, 0.75);
  k.whoosh(END - 0.3, 0.6, 0.7, true);
  k.pad(END, D + 0.6, ms(["F2", "C3", "G3", "A3", "C4", "E4"]), 1.5, 2100, 0.4, 2.6);
  k.sub(END, m("F1"), 3.2, 0.8);
  ms(["C5", "F5", "G5", "A5", "C6", "E6"]).forEach((n, i) => k.bell(C.endLogo + 0.1 + i * 0.13, n, 0.7, -0.5 + i * 0.2));
  k.keys(C.endLineT, m("A4"), 0.6, -0.15, 2.4); k.keys(C.endLineT, m("C5"), 0.5, 0.15, 2.4);
  k.bell(C.endUrlT, m("G6"), 0.45, 0.1);
}
