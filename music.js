/* Every sound on the board is made here, live, with the Web Audio API. No samples.
   124 bpm, D major. Twelve bars on a loop: eight with the beat, three floating, one bar of build. */
const Music = (() => {
  const BPM = 124, S = 60 / BPM / 4, BARS = 12;
  const api = { onBeat: null, ahead: .12 };
  let ac, master, bus, tone, fx, duck, verb, echo, noise, timer, on = false, n = 0, next = 0, beats = [], walk = 0, song = 0;
  const hz = m => 440 * 2 ** ((m - 69) / 12);

  //           G maj9            A 6/9             F# m7             B m9
  const BASS = [43, 45, 42, 47];
  const CHORD = [[59, 62, 66, 69], [61, 64, 66, 71], [57, 61, 64, 69], [57, 62, 66, 73]];
  const ARP = [0, , 2, , 3, 1, , 2, , 3, , 1, 2, , 3, ,];
  const HOOK = [{ 0: 78, 3: 81, 6: 83, 10: 81, 14: 78 }, { 0: 76, 3: 78, 6: 81, 10: 76, 12: 74 }];
  const STAB = { 0: 1, 3: .8, 6: .9, 11: .7, 14: .85 };

  function boot() {
    if (ac) { if (ac.state === 'suspended') ac.resume(); return; }
    ac = new (window.AudioContext || window.webkitAudioContext)();
    const g = v => { const x = ac.createGain(); x.gain.value = v; return x; };
    const squash = ac.createDynamicsCompressor(); squash.threshold.value = -16; squash.ratio.value = 3.5; squash.attack.value = .006; squash.release.value = .16;
    const limit = ac.createDynamicsCompressor(); limit.threshold.value = -4; limit.knee.value = 0; limit.ratio.value = 20; limit.attack.value = .001; limit.release.value = .06;
    master = g(.55); bus = g(1); fx = g(.9); duck = g(1);
    tone = ac.createBiquadFilter(); tone.type = 'lowpass'; tone.frequency.value = 20000;
    const thin = ac.createBiquadFilter(); thin.type = 'highpass'; thin.frequency.value = 270; thin.Q.value = .5;
    duck.connect(thin).connect(bus); bus.connect(tone).connect(squash); fx.connect(squash); squash.connect(limit).connect(master).connect(ac.destination);
    const sr = ac.sampleRate; noise = ac.createBuffer(1, sr * 2, sr); const d = noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    // hall: decaying noise, darker as it dies
    const ir = ac.createBuffer(2, sr * 2.4, sr); for (let c = 0; c < 2; c++) { const q = ir.getChannelData(c); let lp = 0; for (let i = 0; i < q.length; i++) { const t = i / q.length, k = .75 - .6 * t; lp += k * ((Math.random() * 2 - 1) - lp); q[i] = lp * (1 - t) ** 2.6; } }
    const cv = ac.createConvolver(); cv.buffer = ir; verb = g(1); const vh = ac.createBiquadFilter(); vh.type = 'highpass'; vh.frequency.value = 260; verb.connect(vh).connect(cv).connect(g(.55)).connect(squash);
    // ping-pong, dotted eighths
    const l = ac.createDelay(1), r = ac.createDelay(1), fb = g(.42), pl = ac.createStereoPanner(), pr = ac.createStereoPanner(), dark = ac.createBiquadFilter(); l.delayTime.value = r.delayTime.value = S * 3; pl.pan.value = -.75; pr.pan.value = .75; dark.type = 'lowpass'; dark.frequency.value = 3800;
    echo = g(1); echo.connect(l); l.connect(r); r.connect(fb).connect(dark).connect(l); l.connect(pl).connect(squash); r.connect(pr).connect(squash);
  }

  /* ---- building blocks ---- */
  const env = (t, peak, decay, attack = .002) => { const g = ac.createGain(); g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(peak, t + attack); g.gain.exponentialRampToValueAtTime(.0001, t + attack + decay); return g; };
  const osc = (type, f, t, len, det = 0) => { const o = ac.createOscillator(); o.type = type; o.frequency.setValueAtTime(f, t); o.detune.value = det; o.start(t); o.stop(t + len); return o; };
  const hiss = (t, len) => { const s = ac.createBufferSource(); s.buffer = noise; s.loop = true; s.start(t, Math.random()); s.stop(t + len); return s; };
  const filt = (type, f, q = .7) => { const b = ac.createBiquadFilter(); b.type = type; b.frequency.value = f; b.Q.value = q; return b; };
  const to = (node, dest, v) => { const g = ac.createGain(); g.gain.value = v; node.connect(g).connect(dest); };

  const kick = (t, v = 1, dest = bus) => {
    const o = osc('sine', 165, t, .42); o.frequency.exponentialRampToValueAtTime(50, t + .085); o.connect(env(t, 1.05 * v, .33)).connect(dest);
    hiss(t, .02).connect(filt('highpass', 2500)).connect(env(t, .22 * v, .012, .0005)).connect(dest);
  };
  const pumpDown = t => { duck.gain.cancelScheduledValues(t); duck.gain.setValueAtTime(.22, t); duck.gain.setTargetAtTime(1, t + .05, .095); };
  const clap = (t, v = 1, dest = bus) => {
    const f = filt('bandpass', 1650, .8), g = ac.createGain(); g.gain.setValueAtTime(0, t);
    [0, .011, .023].forEach(k => { g.gain.setValueAtTime(.62 * v, t + k); g.gain.exponentialRampToValueAtTime(.08 * v, t + k + .01); }); g.gain.setValueAtTime(.5 * v, t + .033); g.gain.exponentialRampToValueAtTime(.0001, t + .2);
    hiss(t, .24).connect(f).connect(g).connect(dest); to(g, verb, .3);
  };
  const hat = (t, v, len) => hiss(t, len + .02).connect(filt('highpass', 8400)).connect(env(t, v, len, .001)).connect(bus);
  const bass = (t, m, len, v = .23) => {
    const f = filt('lowpass', 2000, 3); f.frequency.setValueAtTime(2300, t); f.frequency.exponentialRampToValueAtTime(420, t + .19); const g = ac.createGain(); g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(v, t + .006); g.gain.setValueAtTime(v, t + len - .03); g.gain.linearRampToValueAtTime(.0001, t + len);
    osc('sawtooth', hz(m), t, len).connect(f); to(osc('sine', hz(m - 12), t, len), g, .4); f.connect(g).connect(bus);
  };
  const pad = (t, notes, len, open) => {
    const f = filt('lowpass', open, .6), g = ac.createGain(); f.frequency.setValueAtTime(open * .6, t); f.frequency.linearRampToValueAtTime(open, t + len); g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(.088, t + .09); g.gain.setValueAtTime(.088, t + len - .06); g.gain.linearRampToValueAtTime(.0001, t + len + .12);
    notes.forEach(m => { osc('sawtooth', hz(m), t, len + .14, -8).connect(f); osc('sawtooth', hz(m), t, len + .14, 8).connect(f); }); f.connect(g).connect(duck); to(g, verb, .5);
  };
  const keys = (t, notes, v, len = .34, dest = duck) => notes.forEach((m, i) => {
    const g = env(t + i * .004, .22 * v, len, .003), car = osc('sine', hz(m), t, len + .1), md = osc('sine', hz(m) * 2, t, len + .1), mg = env(t, hz(m) * 1.9 * v, .12, .001);
    md.connect(mg).connect(car.frequency); car.connect(g); to(osc('triangle', hz(m + 12), t, len + .1), g, .3); g.connect(dest); to(g, verb, .22);
  });
  const pluck = (t, m, v, dest = duck) => {
    const f = filt('lowpass', 4200, 2), g = env(t, .27 * v, .2, .002); f.frequency.setValueAtTime(4600, t); f.frequency.exponentialRampToValueAtTime(700, t + .16);
    osc('sawtooth', hz(m), t, .26).connect(f); osc('square', hz(m), t, .26, 6).connect(f); f.connect(g).connect(dest); to(g, echo, .42); to(g, verb, .2);
  };
  const bell = (t, m, v, dest = bus) => {
    const g = env(t, .24 * v, .9, .002), car = osc('sine', hz(m), t, 1), md = osc('sine', hz(m) * 3.5, t, 1), mg = env(t, hz(m) * 2.2, .3, .001); md.connect(mg).connect(car.frequency); car.connect(g); to(osc('sine', hz(m + 12), t, 1), g, .25); g.connect(dest); to(g, echo, .4); to(g, verb, .5);
  };
  const crash = (t, v = 1) => { const g = env(t, .32 * v, 1.7, .002); hiss(t, 1.9).connect(filt('highpass', 5200)).connect(g).connect(bus); to(g, verb, .3); };
  const riser = (t, len) => { const f = filt('bandpass', 400, 1.1), g = ac.createGain(); f.frequency.setValueAtTime(420, t); f.frequency.exponentialRampToValueAtTime(9500, t + len); g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(.2, t + len); g.gain.linearRampToValueAtTime(0, t + len + .02); hiss(t, len + .05).connect(f).connect(g).connect(bus); to(g, verb, .3); };
  const bowl = (t, v = 1, f0 = 293.66) => [[1, .26, 5.5], [1.004, .2, 5.5], [2.77, .13, 3], [2.782, .1, 2.8], [5.15, .045, 1.4], [8.1, .02, .7]].forEach(([r, a, d]) => { const g = env(t, a * v, d, .006); osc('sine', f0 * r, t, d + .1).connect(g).connect(fx); to(g, verb, .5); });

  /* ---- the track, one sixteenth at a time ---- */
  function sixteenth(i, t) {
    const bar = Math.floor(i / 16) % BARS, s = i % 16, c = bar % 4, part = bar < 8 ? 'main' : bar < 11 ? 'break' : 'build', ch = CHORD[c];
    if (s % 4 === 0) { beats.push({ time: t, beat: s / 4, bar, part }); if (beats.length > 64) beats.shift(); }
    if (part === 'main') {
      if (s % 4 === 0) { kick(t); pumpDown(t); }
      if (s === 4 || s === 12) clap(t, 1);
      if (s % 4 === 2) hat(t, .6, .15); else hat(t, s % 2 ? .22 : .3, .035);
      if (s % 4 === 2 || s === 15) bass(t, BASS[c] + (s === 15 ? 12 : 0), S * 1.75);
      if (STAB[s]) keys(t, ch, STAB[s]);
      if (s === 0) pad(t, ch, S * 16, bar < 4 ? 1000 : 1700);
      if (bar >= 4) { if (ARP[s] !== undefined) pluck(t, ch[ARP[s]] + 12, .62); if (HOOK[bar % 2][s]) bell(t, HOOK[bar % 2][s], .75); }
      if (i === 0 || (bar === 0 && s === 0)) crash(t);
    } else {
      if (s === 0) { duck.gain.cancelScheduledValues(t); duck.gain.setTargetAtTime(1, t, .05); pad(t, ch, S * 16, part === 'build' ? 4200 : 2300); if (part === 'break') bass(t, BASS[c], S * 14, .07); }
      if (ARP[s] !== undefined) pluck(t, ch[ARP[s]] + (s % 8 < 4 ? 12 : 24), .75);
      if (part === 'break' && HOOK[bar % 2][s]) bell(t, HOOK[bar % 2][s], 1);
      if (part === 'build') { if (s === 0) riser(t, S * 15.5); if (s < 8 ? s % 2 === 0 : s < 14) clap(t, .22 + s * .03); }
    }
  }
  function schedule() { if (!on) return; while (next < ac.currentTime + api.ahead) { sixteenth(n, next); n++; next += S; } }

  api.start = () => {
    boot(); on = true; n = 0; beats = []; next = ac.currentTime + .05; const t = ac.currentTime;
    [bus.gain, tone.frequency, duck.gain].forEach(p => p.cancelScheduledValues(t)); bus.gain.setValueAtTime(1, t); tone.frequency.setValueAtTime(20000, t); duck.gain.setValueAtTime(1, t);
    clearInterval(timer); timer = setInterval(schedule, 25); schedule();
  };
  api.stop = () => { // filter shuts, beat dies, one singing bowl
    if (!on) return; on = false; clearInterval(timer); beats = []; const t = ac.currentTime;
    tone.frequency.setValueAtTime(9000, t); tone.frequency.exponentialRampToValueAtTime(90, t + .3); bus.gain.setValueAtTime(1, t); bus.gain.linearRampToValueAtTime(0, t + .34); bowl(t + .3, 1);
  };
  api.pump = () => { if (!on) return; const t = ac.currentTime - (ac.outputLatency || 0); while (beats.length && beats[0].time <= t) { const b = beats.shift(); if (api.onBeat) api.onBeat(b); } };
  api.mute = m => { if (master) master.gain.setTargetAtTime(m ? 0 : .55, ac.currentTime, .02); };

  /* ---- what each object sounds like when you tap it ---- */
  const SCALE = [62, 64, 66, 69, 71, 74, 76, 78, 81, 83, 86, 88], TUNE = [69, 69, 71, 69, 74, 73], RUN = [74, 78, 81, 86, 83, 81, 78, 76];
  const thud = (t, f, v) => { const o = osc('sine', f, t, .3); o.frequency.exponentialRampToValueAtTime(f * .4, t + .12); o.connect(env(t, v, .2)).connect(fx); hiss(t, .06).connect(filt('lowpass', 1400)).connect(env(t, v * .5, .04)).connect(fx); };
  const click = (t, f, v, len = .02) => hiss(t, len + .02).connect(filt('bandpass', f, 2.5)).connect(env(t, v, len, .0005)).connect(fx);
  const ting = (t, f, v, d) => [1, 2.32, 4.1].forEach((r, i) => { const g = env(t, v / (i * 1.6 + 1), d / (i + 1), .001); osc('sine', f * r, t, d + .1).connect(g).connect(fx); to(g, verb, .35); });
  const SOUND = {
    bowl: t => bowl(t, 1.1), clock: t => { osc('square', 880, t, .16).connect(filt('lowpass', 2600)).connect(env(t, .16, .14)).connect(fx); }, bib: t => { for (let i = 0; i < 5; i++) click(t + i * .028, 2600 + i * 500, .3, .03); },
    shoes: t => { thud(t, 150, .7); thud(t + S * 2, 170, .7); }, helmet: t => { ting(t, 2350, .16, .5); ting(t + .11, 2350, .14, .7); }, goggles: t => { const f = filt('bandpass', 900, .8), g = env(t, .6, .42, .02); f.frequency.setValueAtTime(1500, t); f.frequency.exponentialRampToValueAtTime(320, t + .4); hiss(t, .5).connect(f).connect(g).connect(fx); to(g, verb, .5); },
    scale: t => { thud(t, 110, .7); osc('sine', 1318, t + .14, .2).connect(env(t + .14, .16, .16)).connect(fx); }, dumbbells: t => { thud(t, 95, 1); ting(t, 620, .1, .3); }, cash: t => { for (let i = 0; i < 9; i++) click(t + i * .02, 3400, .22, .012); ting(t + .21, 1975, .22, .6); ting(t + .27, 2637, .22, .8); },
    laptop: t => { [0, .07, .13, .21].forEach((k, i) => click(t + k, i === 3 ? 1500 : 2600, .5, .018)); pluck(t + .3, 86, .9, fx); }, phone: t => { const o = osc('sine', 700, t, .12); o.frequency.exponentialRampToValueAtTime(1500, t + .05); o.connect(env(t, .3, .09)).connect(fx); bell(t + .09, 90, .5, fx); }, scissors: t => { click(t, 5200, .8, .03); click(t + .09, 3600, .9, .05); },
    vinyl: t => { const f = filt('bandpass', 900, 2.4); [0, .11, .2].forEach((k, i) => { f.frequency.setValueAtTime(i % 2 ? 2400 : 700, t + k); f.frequency.exponentialRampToValueAtTime(i % 2 ? 700 : 2600, t + k + .09); }); hiss(t, .32).connect(f).connect(env(t, .9, .3, .01)).connect(fx); keys(t + .32, CHORD[walk++ % 4], .85, .8, fx); }, midi: t => bell(t, RUN[walk++ % RUN.length], 2.2, fx),
    tattoo: t => { const g = ac.createGain(), l = osc('square', 58, t, .55), lg = ac.createGain(); lg.gain.value = .15; g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(.2, t + .03); g.gain.setValueAtTime(.2, t + .42); g.gain.linearRampToValueAtTime(.0001, t + .52); l.connect(lg).connect(g.gain); osc('sawtooth', 116, t, .55).connect(filt('bandpass', 1500, .7)).connect(g).connect(fx); },
    disco: t => [74, 78, 81, 85, 86, 90].forEach((m, i) => bell(t + i * .055, m, .5, fx)), wristbands: t => { clap(t, .9, fx); clap(t + S * 3, .7, fx); }, chai: t => { ting(t, 2217, .15, .45); ting(t + .09, 2794, .13, .5); }, badge: t => keys(t, [62, 66, 69, 74], 1.5, .9, fx), books: t => { thud(t, 120, .9); click(t, 900, .5, .05); },
    passport: t => { thud(t, 190, .9); click(t, 1300, .7, .03); }, medal: t => [[74, 0], [74, .13], [74, .26], [81, .39]].forEach(([m, k], i) => keys(t + k, [m, m - 5], .95, i === 3 ? 1.1 : .16, fx)), candles: t => bell(t, TUNE[song++ % TUNE.length], 2.2, fx) };
  api.tap = name => {
    boot(); const t = on ? next : ac.currentTime + .01; // while the track plays, taps land on the next sixteenth
    if (name.startsWith('ticket')) return bell(t, SCALE[+name.slice(7) - 1], 2.2, fx);
    (SOUND[name] || SOUND.midi)(t);
  };
  return api;
})();
