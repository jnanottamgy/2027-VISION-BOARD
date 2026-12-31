// The 365-day race of the 2027 board: the clock, the flag that fills as the year runs, and one stamp a day for each goal.
const GOALS = [   // key, name, how many (0 has no end), its note or its unit
  ["trips", "12 trips", 12],
  ["sub10", "Sub 10% body fat", 1, "By June"],
  ["iron", "Ironman", 1, "226 km in a day"],
  ["lakh", "₹1,00,000 a month", 1, "The business"],
  ["build", "Be known for what I build", 1, "In tech"],
  ["ig", "Blow up on IG", 1, "Like crazy"],
  ["clip", "Clip and get paid", 1, "Every cut"],
  ["tracks", "5 tracks on Spotify", 5],
  ["ink", "3 tattoos", 3],
  ["sit", "Meditate", 0, ["day", "days"]],
  ["live", "Live, not just grind", 0, ["night", "nights"]],
  ["loyal", "Loyal people", 0, ["person", "people"]],
  ["job", "Get placed", 1, "Grind harder"],
  ["uni", "A very good uni", 1, "Master’s or MBA"],
  ["abroad", "1 or 2 trips abroad", 2],
];
const PRIVATE = ["sub10", "lakh"];   // health and money
const DAILY = "New each day", YEAR = 365;
const INK = "#FFFFFF", GROUND = "#0E0F12", LIME = "#DCFF2E", WELL = "#30343C", GRAY = "#FFFFFFB3";

// from parts.js, as they are
const FULL = { maxWidth: "infinity", maxHeight: "infinity" }, LEFT = { maxWidth: "infinity", frameAlign: "leading" };
const box = (x, y, w, h, ...kids) => ZStack({ align: "topLeading", width: w, height: h, frameAlign: "topLeading", offset: { x, y } }, kids);
const draw = (d, w, h, paint) => Path({ d, width: w, height: h, ...paint });
const system = ({ ground = { light: "#FFFFFF", dark: "#1F1F1F" }, ink = { light: "#1A1A1A", dark: "#EFEFEF" }, gray = { light: "#1A1A1AB3", dark: "#EFEFEFB3" }, accent = ink } = {}) => {
  const t = (s, font, weight, o = {}) => Text(String(s), { font, weight, color: ink, lineLimit: 1, ...o });
  return { t, second: (s, font = 15, o = {}) => t(s, font, "regular", { color: gray, ...o }),
    round: (icon, label, action, args, o) => Button({ action, args, hidden: o?.hidden }, Icon(icon, { label, font: 17, color: gray, width: 32, height: 32, ...o, hidden: undefined })),
    root: { containerBackground: { linear: [ground, ground] }, tint: accent, color: ink, lineGap: 3, padding: 4, ...FULL } }; };
const DAY = 86400000;
const dayAt = (year, month, day) => Date.UTC(year, month - 1, day) / DAY;
const FORMATS = new Map(), formatOf = (locale, options) => { const key = locale + JSON.stringify(options); if (!FORMATS.has(key)) FORMATS.set(key, new Intl.DateTimeFormat(locale, options)); return FORMATS.get(key); };
const dayOf = (when, zone) => {
  if (typeof when === "string" && /^\d{4}-\d{2}-\d{2}([T ][\d:.]+)?$/.test(when)) return dayAt(+when.slice(0, 4), +when.slice(5, 7), +when.slice(8, 10));
  if (typeof when === "number" && Math.abs(when) < 1e7) return when;
  const date = new Date(typeof when === "number" && when >= 1e9 && when < 4e9 ? when * 1000 : when ?? NaN), p = {};
  if (isNaN(date)) return NaN;
  for (const { type, value } of formatOf("en-US", { timeZone: zone, year: "numeric", month: "numeric", day: "numeric" }).formatToParts(date)) p[type] = +value;
  return dayAt(p.year, p.month, p.day);
};
const count = (n, one, many = one + "s") => n + " " + (+n === 1 ? one : many);
const midnights = (now, n = 3) => Array.from({ length: n }, (_, i) => { const d = new Date(now); return { at: new Date(d.getFullYear(), d.getMonth(), d.getDate() + i + 1).getTime() + 1000, state: {} }; });
// from kit.js, as they are
const SEG7 = { 0: "abcdef", 1: "bc", 2: "abged", 3: "abgcd", 4: "fgbc", 5: "afgcd", 6: "afgedc", 7: "abc", 8: "abcdefg", 9: "abcdfg", "-": "g" };
const seg7w = (h, text, lean = 0.08) => (String(text) || " ").split("").reduce((w, c) => w + (c === ":" ? 0.3 : 0.72) * h, (lean - 0.16) * h);
const seg7 = (x, y, h, text, lit, unlit, lean = 0.08) => { const s = String(text) || " ", w = seg7w(h, s, lean), k = h * 0.065, g = h * 0.018, on = [], off = []; let X = 0;
  const six = (to, pts) => pts.forEach((q, i) => to.push([i ? "L" : "M", Math.round((q[0] + (h - q[1]) * lean) / w * 1e4) / 1e4, Math.round(q[1] / h * 1e4) / 1e4]));
  const bar = (to, a, b, c, d) => six(to, a === c ? [[a, b + g], [a + k, b + g + k], [a + k, d - g - k], [a, d - g], [a - k, d - g - k], [a - k, b + g + k]] : [[a + g, b], [a + g + k, b - k], [c - g - k, b - k], [c - g, b], [c - g - k, b + k], [a + g + k, b + k]]);
  for (const c of s) { const L = X + k, R = X + 0.56 * h - k, T = k, M = h / 2, B = h - k, at = { a: [L, T, R, T], b: [R, T, R, M], c: [R, M, R, B], d: [L, B, R, B], e: [L, M, L, B], f: [L, T, L, M], g: [L, M, R, M] };
    for (const n in at) bar((SEG7[c] || "").includes(n) ? on : off, ...at[n]); X += 0.72 * h; }
  const paint = (d, fill, acc) => (fill ? Array.from({ length: Math.ceil(d.length / 198) }, (_, i) => draw(d.slice(i * 198, i * 198 + 198), w, h, { fill, accentable: acc })) : null);
  return box(x, y, w, h, paint(off, unlit, false), paint(on, lit, true)); };

const { t, second, round, root: base } = system({ ground: GROUND, ink: INK, gray: GRAY, accent: LIME });
const settingsOf = ctx => ctx.settings ?? Object.fromEntries(Object.entries(widget.settings).map(([key, s]) => [key, s.default]));
const FIRST = dayAt(2027, 1, 1), JUNE_ENDS = dayAt(2027, 6, 30), BIRTHDAY = dayAt(2027, 12, 17);

// where the race stands today, in numbers and in words
const raceOf = ctx => {
  const today = dayOf(ctx.now, ctx.timeZone), n = today - FIRST + 1, early = n < 1, over = n > YEAR, run = Math.max(0, Math.min(n, YEAR)), left = YEAR - run, shown = early ? 1 - n : run;
  return { today, early, run, shown, label: early ? "Starts in" : over ? "Finished" : "Day",
    line: early ? (shown === 1 ? "day" : "days") : over ? "All 365 days run" : today === BIRTHDAY ? "22 today" : left ? count(left, "day") + " to go" : "Last day" };
};
// Every tap is an entry in today's log: "key" adds a stamp, "-key" takes back an old one. So a second tap undoes the first, and rows keep their place until midnight.
const goalsOf = (ctx, today) => {
  const before = {}, now = {};
  for (const [day, entries] of Object.entries(ctx.state.log)) for (const e of entries) { const k = e.replace("-", ""), v = e[0] === "-" ? -1 : 1; if (+day === today) now[k] = v; else if (+day < today) before[k] = (before[k] ?? 0) + v; }
  const all = GOALS.map(([key, name, max, note]) => { const was = before[key] ?? 0, n = Math.max(0, was + (now[key] ?? 0)), full = max > 0 && n >= max;
    return { key, name, max, n, full, old: max > 0 && was >= max, lit: full || now[key] === 1,
      says: max > 1 ? n + " of " + max : max ? (full ? "Done" : "Not yet") : count(n, ...note), note: max === 1 && !full ? (key === "sub10" && today > JUNE_ENDS ? "June is over" : note) : null }; });
  const open = all.filter(g => !g.old), pinned = all.find(g => g.name === settingsOf(ctx).option), at = open.length ? ((today - FIRST) % open.length + open.length) % open.length : 0;
  return pinned ? [pinned, ...all.filter(g => g !== pinned && !g.old), ...all.filter(g => g !== pinned && g.old)] : [...open.slice(at), ...open.slice(0, at), ...all.filter(g => g.old)];
};

const clock = (race, h) => ZStack({ label: race.label + " " + race.shown }, seg7(0, 0, h, String(race.shown).padStart(3, "0"), LIME, { color: LIME, opacity: 0.1 }));
// A chequered flag, 12 columns wide. Its light squares fill from left to right as the days go by, and today's is lime.
const flag = (race, width, rows) => { const steps = 6 * rows, at = race.early ? -1 : Math.floor((race.run - 1) * steps / YEAR), done = race.run === YEAR;
  return Dots({ columns: 12, gap: 0, shape: "square", color: INK, empty: { color: INK, opacity: 0.2 }, width, height: width * rows / 12, label: Math.round(race.run / YEAR * 100) + "% of the year run",
    data: Array.from({ length: 12 * rows }, (_, i) => { const r = Math.floor(i / 12), c = i % 12, k = c * rows / 2 + Math.floor(r / 2); return (r + c) % 2 ? null : done || k < at ? 1 : k === at ? LIME : 0; }) }); };
const tick = (g, font, color) => Icon(g.lit ? "check-circle" : g.max === 1 ? "circle" : "plus-circle", { font, style: g.lit ? "fill" : "regular", color: color ?? (g.lit ? LIME : GRAY), label: g.lit ? "Stamped" : "Not stamped", effect: { value: g.n } });
const name = (g, font, o = {}) => t(g.name, font, "semibold", { privacy: PRIVATE.includes(g.key), color: g.old ? GRAY : INK, ...o });
const value = (g, font, o = {}) => second(g.note ?? g.says, font, { contentTransition: "numericText", ...o });
const goalList = (goals, height, title, row) => List({ id: "goals", spacing: 0 }, Header({ height: 32 }, title),
  goals.map(g => HStack({ height, ...LEFT }, Button({ action: "stamp", args: { key: g.key } }, HStack({ height: height - 6, ...LEFT }, row(g))))));
// every day of the year as a dot: bright with a stamp, dim without, faint when it is still to come
// byMonth: 1 line for each month, 1 column for each date. Else 1 column for each 7 days
const yearDots = (ctx, race, width, byMonth) => { const at = race.today - FIRST, stamped = Object.entries(ctx.state.log).filter(([, e]) => e.some(k => k[0] !== "-")).map(([d]) => +d - FIRST), has = new Set(stamped);
  const cells = byMonth ? Array.from({ length: 372 }, (_, i) => { const m = Math.floor(i / 31) + 1, day = dayAt(2027, m, i % 31 + 1); return day < dayAt(2027, m + 1, 1) ? day - FIRST : null; }) : Array.from({ length: YEAR }, (_, i) => i), today = cells.indexOf(at);
  return VStack({ align: "leading", spacing: 8 }, second(count(stamped.filter(d => d >= 0 && d < YEAR).length, "day") + " with a stamp"),
    Dots({ ...(byMonth ? { columns: 31 } : { rows: 7 }), gap: 0.25, shape: "circle", color: LIME, empty: { color: INK, opacity: 0.18 }, width, height: byMonth ? width / 31 * 12 : width / 53 * 7, today: today < 0 ? undefined : today, label: "The days of 2027",
      data: cells.map(i => (i === null ? null : has.has(i) ? 1 : i < at ? { color: INK, opacity: 0.5 } : 0)) })); };

widget = {
  layout: 2,
  settings: { option: { title: "Goal in front", type: "list", choices: [DAILY, ...GOALS.map(g => g[1])], default: DAILY } },
  initialState: { log: {}, skip: { day: 0, n: 0 } },
  refreshMinutes: 720,
  timeline(ctx) { return midnights(ctx.now); },
  leftOut: { medium: ["next"], large: ["next"], extraLarge: ["next"] },   // there the list turns its own pages
  actions: {
    stamp(ctx, { key }) {
      const today = dayOf(ctx.now, ctx.timeZone), had = ctx.state.log[today] ?? [], old = goalsOf(ctx, today).find(g => g.key === key)?.old;
      const next = had.some(e => e === key || e === "-" + key) ? had.filter(e => e !== key && e !== "-" + key) : [...had, old ? "-" + key : key];
      if (next.length) ctx.state.log[today] = next; else delete ctx.state.log[today];
    },
    next(ctx) { const today = dayOf(ctx.now, ctx.timeZone), s = ctx.state.skip; ctx.state.skip = { day: today, n: ((s.day === today ? s.n : 0) + 1) % GOALS.length }; },
  },
  lockScreen: {
    circular: ctx => { const r = raceOf(ctx); return Gauge({ value: r.run, max: YEAR, valueLabel: String(r.shown), label: "Day", style: "circularCapacity" }); },
    rectangular: ctx => { const r = raceOf(ctx), g = goalsOf(ctx, r.today)[0];
      return VStack({ align: "leading", spacing: 3, maxWidth: "infinity", frameAlign: "leading" }, Text(r.early ? "Starts in " + r.shown + " " + r.line : "Day " + r.run + " of 365", { font: 15, weight: "semibold", lineLimit: 1 }),
        Text(g.name, { font: 15, lineLimit: 1, minScale: 0.6, privacy: PRIVATE.includes(g.key) }), Progress({ value: r.run, total: YEAR })); },
    inline: ctx => { const r = raceOf(ctx); return Text(r.early ? "Race in " + r.shown + " " + r.line : "Day " + r.run + " of 365"); },
  },
  extraWide: ctx => widget.render(ctx),
  render(ctx) {
    const f = ctx.family, race = raceOf(ctx), goals = goalsOf(ctx, race.today), root = { ...base, align: "leading", spacing: 0 }, open = goals.filter(g => !g.full).length;
    if (f === "small") { const s = ctx.state.skip, g = goals[(s.day === race.today ? s.n : 0) % goals.length];
      return VStack(root,
        HStack({ align: "bottom", spacing: 8, ...LEFT }, clock(race, 34), second(race.early ? "to go" : "of 365", 13)),
        Spacer({ minLength: 4 }),
        HStack({ spacing: 0, height: 39, ...LEFT }, name(g, 15, { lineLimit: 2, minScale: 0.87, ...LEFT }), round("caret-right", "Next goal", "next", {}, { height: 39, frameAlign: "trailing" })),
        Spacer({ minLength: 8 }),
        Button({ action: "stamp", args: { key: g.key } }, HStack({ spacing: 6, height: 36, maxWidth: "infinity", clip: "capsule", background: g.lit ? WELL : INK, margin: { horizontal: -4, bottom: -4 } },
          tick(g, 17, g.lit ? LIME : GROUND), t(g.says, 15, "semibold", { color: g.lit ? INK : GROUND, contentTransition: "numericText", padding: { trailing: 4 } })))); }
    const side = h => VStack({ align: "leading", spacing: 4 }, second(race.label), clock(race, h));
    if (f === "medium") return HStack({ ...root, align: "top", spacing: 16, padding: { horizontal: 4, bottom: 4 } },
      VStack({ align: "leading", spacing: 0, width: 118, maxHeight: "infinity", padding: { top: 4 } }, side(48), Spacer({ minLength: 4 }), flag(race, 118, 2), Spacer({ minLength: 4 }), second(race.line, 13)),
      goalList(goals, (ctx.height - 68) / 2, t(count(open, "goal"), 13, "semibold", { minScale: 0.9, ...LEFT }), g => HStack({ spacing: 8, ...LEFT }, tick(g, 17),
        g.name.length > 22 ? name(g, 13, { lineLimit: 2, ...LEFT }) : VStack({ align: "leading", spacing: 4, ...LEFT }, name(g, 13), value(g, 13)))));
    const title = t(open ? count(open, "goal") + " to go" : "Every goal done", 17, "semibold", { minScale: 0.88, ...LEFT });
    const top = (h, w) => HStack({ align: "bottom", spacing: 16 }, side(h), VStack({ align: "leading", spacing: 4 }, t(race.line, 15, "semibold"), flag(race, w, 4)));
    const line = g => HStack({ spacing: 12, ...LEFT }, tick(g, 17), name(g, 15, LEFT), value(g, 15, { fixedSize: true }));
    if (f === "extraWide") { const w = (ctx.width - 72) / 2;
      return HStack({ ...root, align: "top", spacing: 32 },
        VStack({ align: "leading", spacing: 16, width: w, maxHeight: "infinity" }, HStack({ align: "bottom", spacing: 16 }, side(76), VStack({ align: "leading", spacing: 6 }, t(race.line, 17, "semibold"), second("Ends 31 December"))), flag(race, w, 4), yearDots(ctx, race, w)),
        goalList(goals, (ctx.height - 74) / 5, title, g => HStack({ spacing: 12, ...LEFT }, tick(g, 17), VStack({ align: "leading", spacing: 6, ...LEFT }, name(g, 15), value(g, 15))))); }
    const wide = ctx.width - 40, head = top(56, wide - seg7w(56, "000") - 16);
    if (f === "large") return VStack({ ...root, spacing: 8 }, head, goalList(goals, (ctx.height - 161) / 5, title, line));
    return VStack({ ...root, spacing: 10 }, VStack({ align: "leading", spacing: 16 }, head, yearDots(ctx, race, wide, true)), goalList(goals, (ctx.height - 321) / 6, title, line));
  },
};
