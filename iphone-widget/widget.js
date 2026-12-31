// The daily log of the 2027 board. Tap a tile, and the picked day lights up in the grid of that metric. Below the tiles: body fat and money.
const HABITS = [   // key, name, short name, icon
  ["train", "Train", "Train", "barbell"], ["eat", "Eat clean", "Eat", "fork-knife"], ["sit", "Meditate", "Zen", "flower-lotus"], ["build", "Build", "Build", "code"],
  ["post", "Post", "Post", "camera"], ["clip", "Clip", "Clip", "scissors"], ["study", "Study", "Study", "book-open"], ["music", "Music", "Music", "music-note"],
];
const COUNTS = [["trips", "Trips", 12], ["abroad", "Abroad", 2], ["tracks", "Tracks", 5], ["ink", "Tattoos", 3]];
const NAMES = { all: "All 8 habits", ...Object.fromEntries([...HABITS, ...COUNTS].map(([k, name]) => [k, name])), fat: "Body fat", money: "Money" }, VIEWS = Object.keys(NAMES);
const YEAR = 365, FAT = { from: 35, to: 10, day: 181 }, LAKH = 100000;   // 10% by June 30, the 181st day
const INK = "#FFFFFF", GROUND = "#0E0F12", LIME = "#DCFF2E", WELL = "#2A2D34", GRAY = "#FFFFFFB3", FAINT = { color: INK, opacity: 0.35 };

// from parts.js, as they are
const FULL = { maxWidth: "infinity", maxHeight: "infinity" }, LEFT = { maxWidth: "infinity", frameAlign: "leading" };
const box = (x, y, w, h, ...kids) => ZStack({ align: "topLeading", width: w, height: h, frameAlign: "topLeading", offset: { x, y } }, kids);
const draw = (d, w, h, paint) => Path({ d, width: w, height: h, ...paint });
const system = ({ ground = { light: "#FFFFFF", dark: "#1F1F1F" }, ink = { light: "#1A1A1A", dark: "#EFEFEF" }, gray = { light: "#1A1A1AB3", dark: "#EFEFEFB3" }, accent = ink } = {}) => {
  const t = (s, font, weight, o = {}) => Text(String(s), { font, weight, color: ink, lineLimit: 1, ...o }), pill = (label, color, { icon, font = 15, ...o }) => HStack({ spacing: 6, clip: "capsule", ...o }, icon ? Icon(icon, { font: 17, weight: "semibold", color }) : null, t(label, font, "semibold", { color, padding: { trailing: icon ? 4 : 0 } }));
  return { t, second: (s, font = 15, o = {}) => t(s, font, "regular", { color: gray, ...o }),
    quiet: (label, action, args, o) => Button({ action, args, hidden: o?.hidden }, pill(label, ink, { height: 32, padding: { horizontal: 12 }, border: { color: { color: ink, opacity: 0.2 }, width: 1 }, ...o, hidden: undefined })),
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
const partsOf = day => { const d = new Date(day * DAY); return { year: d.getUTCFullYear(), month: d.getUTCMonth() + 1, n: d.getUTCDate(), weekday: d.getUTCDay() }; };
const sayDay = (day, locale, options = { weekday: "short", month: "short", day: "numeric" }) => formatOf(locale, { ...options, timeZone: "UTC" }).format(new Date(day * DAY));
const count = (n, one, many = one + "s") => n + " " + (+n === 1 ? one : many);
const midnights = (now, n = 3) => Array.from({ length: n }, (_, i) => { const d = new Date(now); return { at: new Date(d.getFullYear(), d.getMonth(), d.getDate() + i + 1).getTime() + 1000, state: {} }; });
const streak = (markOf, today) => { if (markOf(today) === false) return 0; let n = 0; for (let day = markOf(today) ? today : today - 1; markOf(day) && n < 3660; day--) n++; return n; };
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

const { t, second, quiet, round, root: base } = system({ ground: GROUND, ink: INK, gray: GRAY, accent: LIME });
const settingsOf = ctx => ctx.settings ?? Object.fromEntries(Object.entries(widget.settings).map(([key, s]) => [key, s.default]));
const FIRST = dayAt(2027, 1, 1), BIRTHDAY = dayAt(2027, 12, 17), LARGER = ["large", "extraLarge", "extraWide"];   // these can go back to a day that was missed
const within = (low, n, high) => Math.max(low, Math.min(n, high)), rupees = n => "₹" + n.toLocaleString("en-IN");

// ctx.state.days: {day: {train: 1, trips: 1, fat: 34.5, money: 5000}}. The first version kept stamps in `log`: those that still mean something count on.
const daysOf = s => s.days ?? Object.fromEntries(Object.entries(s.log).map(([d, list]) => [d, Object.fromEntries(["trips", "abroad", "tracks", "ink", "sit"].filter(k => list.includes(k)).map(k => [k, 1]))]).filter(([, e]) => Object.keys(e).length));
// where the race stands on the picked day, and what is logged on it
const read = ctx => {
  const today = dayOf(ctx.now, ctx.timeZone), b = ctx.state.back, back = LARGER.includes(ctx.family) && b.on === today ? b.n : 0, day = Math.max(today, FIRST) - back, days = daysOf(ctx.state), entry = days[day] ?? {};   // before the race, a tap is a plan for day 1
  const n = Math.min(today, day) - FIRST + 1, early = n < 1, over = n > YEAR, run = within(0, n, YEAR), left = YEAR - run, shown = early ? 1 - n : run, done = HABITS.filter(h => entry[h[0]]).length;
  return { today, back, day, days, entry, early, run, shown, done, label: early ? "Starts in" : over ? "Finished" : "Day", says: done + " of 8 " + (early ? "on day 1" : back ? "done" : "today"),
    line: early ? (shown === 1 ? "day" : "days") : over ? "" : day === BIRTHDAY ? "22 today" : left ? left + " to go" : "Last day",
    name: early ? "Plan day 1" : back === 0 ? "Today" : back === 1 ? "Yesterday" : sayDay(day, ctx.locale) };
};
const total = (r, k) => Object.values(r.days).reduce((sum, e) => sum + (e[k] ?? 0), 0);
const fats = r => Object.entries(r.days).filter(([d, e]) => e.fat && +d <= r.today).map(([d, e]) => [+d, e.fat]).sort((a, b) => a[0] - b[0]);
const fatOf = r => fats(r).filter(([d]) => d <= r.day).at(-1)?.[1] ?? FAT.from;
const moneyIn = (r, year, month) => Object.entries(r.days).reduce((sum, [d, e]) => { const p = partsOf(+d); return p.year === year && p.month === month ? sum + (e.money ?? 0) : sum; }, 0);
const moneyOf = r => { const { year, month } = partsOf(r.day); return moneyIn(r, year, month); };
const viewOf = (ctx, r) => (ctx.state.view.on === r.today && NAMES[ctx.state.view.key] ? ctx.state.view.key : VIEWS.find(k => NAMES[k] === settingsOf(ctx).option) ?? "all");
const about = (ctx, r, k) => { const goal = COUNTS.find(c => c[0] === k), logged = Object.values(r.days).filter(e => (k === "all" ? HABITS.some(h => e[h[0]]) : e[k])).length;
  if (k === "fat") return fatOf(r) + "% now, goal 10%"; if (k === "money") return rupees(moneyOf(r)) + " in " + sayDay(r.day, ctx.locale, { month: "long" });
  if (goal) return total(r, k) + " of " + goal[2]; const row = k === "all" ? 0 : streak(d => (r.days[d]?.[k] ? true : undefined), r.today);
  return count(logged, "day") + (k === "all" ? " logged" : row > 1 ? ", " + row + " in a row" : ""); };

const clock = (r, h) => ZStack({ label: r.label + " " + r.shown }, seg7(0, 0, h, String(r.shown).padStart(3, "0"), LIME, { color: LIME, opacity: 0.1 }));
// A chequered flag, 12 columns wide. Its light squares fill from left to right as the days go by, and that of the picked day is lime.
const flag = (r, width, rows) => { const height = width * rows / 12, light = Array.from({ length: 12 * rows }, (_, i) => [Math.floor(i / rows), i % rows]).filter(([c, y]) => (c + y) % 2 === 0), at = r.early ? -1 : r.run === YEAR ? light.length : Math.floor((r.run - 1) * light.length / YEAR);
  const part = (fill, wanted) => { const d = light.filter((_, i) => wanted(i)).flatMap(([c, y]) => [["M", c / 12, y / rows], ["L", (c + 1) / 12, y / rows], ["L", (c + 1) / 12, (y + 1) / rows], ["L", c / 12, (y + 1) / rows], ["Z"]]); return d.length ? draw(d, width, height, { fill }) : null; };
  return ZStack({ width, height, label: Math.round(r.run / YEAR * 100) + "% of the year run" }, part(INK, i => i < at), part(LIME, i => i === at), part({ color: INK, opacity: 0.2 }, i => i > at)); };
// The year as dots, for 1 metric or for all habits (the more of the 8, the brighter). byMonth: 1 line a month. The ring is the picked day.
const yearMap = (r, k, width, byMonth) => {
  const cells = byMonth ? Array.from({ length: 372 }, (_, i) => { const m = Math.floor(i / 31) + 1, day = dayAt(2027, m, i % 31 + 1); return day < dayAt(2027, m + 1, 1) ? day : null; }) : Array.from({ length: YEAR }, (_, i) => FIRST + i), at = cells.indexOf(r.day);
  const shade = day => { const e = r.days[day] ?? {}, v = k === "all" ? HABITS.filter(h => e[h[0]]).length / HABITS.length : e[k] ? 1 : 0; return v ? 0.3 + 0.7 * v : day < r.today ? FAINT : 0; };
  return Dots({ ...(byMonth ? { columns: 31 } : { rows: 7 }), gap: 0.25, shape: "circle", color: LIME, empty: { color: INK, opacity: 0.16 }, width, height: byMonth ? width / 31 * 12 : width / 53 * 7, today: at < 0 ? undefined : at, label: NAMES[k] + ", the days of 2027", data: cells.map(day => (day === null ? null : shade(day))) }); };
const months = (r, w) => HStack({ spacing: 0, width: w }, "JFMAMJJASOND".split("").map((m, i) => t(m, 13, "regular", { color: partsOf(r.day).month === i + 1 ? INK : GRAY, maxWidth: "infinity" })));
// the body fat against the straight way from 35% on day 1 to 10% on June 30
const fatMap = (r, w, h) => { const x = d => 0.02 + 0.96 * within(0, d - FIRST, YEAR - 1) / (YEAR - 1), y = v => 1 - v / 40, all = fats(r), thin = Math.ceil(all.length / 180), pts = all.filter((_, i) => i % thin === 0 || i === all.length - 1), end = all.at(-1) ?? [r.today, FAT.from];
  return ZStack({ align: "topLeading", width: w, height: h, privacy: true, label: "Body fat " + end[1] + "%, plan 10% by June 30" },
    Path({ d: [["M", x(FIRST), y(FAT.from)], ["L", x(FIRST + FAT.day - 1), y(FAT.to)], ["L", 0.98, y(FAT.to)]], stroke: FAINT, lineWidth: 2, dash: [4, 5], width: w, height: h }),
    pts.length > 1 ? Path({ d: pts.map(([d, v], i) => [i ? "L" : "M", x(d), y(v)]), stroke: LIME, lineWidth: 3, lineCap: "round", width: w, height: h }) : null,
    Circle({ fill: LIME, width: 10, height: 10, offset: { x: x(end[0]) * w - 5, y: y(end[1]) * h - 5 } })); };
// 12 months: a bar grows out of its dot, and reaches the dashed line at 1 lakh
const moneyMap = (r, w, h) => ZStack({ align: "topLeading", width: w, height: h, privacy: true, label: "Money by month, goal " + rupees(LAKH) },
  Path({ d: [["M", 0, 0.01], ["L", 1, 0.01]], stroke: FAINT, lineWidth: 2, dash: [4, 5], width: w, height: h }),
  HStack({ align: "bottom", spacing: 0, width: w, height: h }, Array.from({ length: 12 }, (_, i) => { const v = moneyIn(r, 2027, i + 1); return ZStack({ align: "bottom", height: h, maxWidth: "infinity", frameAlign: "bottom" }, Capsule({ fill: v > 0 ? LIME : FAINT, width: 12, height: Math.max(12, within(0, v / LAKH, 1) * h) })); })));

const tile = (r, k, w, h, face, words, o) => { const on = !!r.entry[k], color = on ? GROUND : INK;
  return Button({ action: "rec", args: { k } }, VStack({ spacing: 4, width: w, height: h, cornerRadius: 12, background: on ? LIME : WELL, ...(on ? {} : o) }, face(on, color), words ? t(words, 13, "semibold", { color }) : null)); };
const habit = (r, [k, name, , icon], w, h, words) => tile(r, k, w, h, (on, color) => Icon(icon, { font: 17, style: on ? "fill" : "regular", color, label: (words ? "" : name + ", ") + (on ? "done" : "not done"), effect: { value: on ? 1 : 0 } }), words);
const row = kids => HStack({ spacing: 8 }, kids);
const habits = (r, w, h, short) => [0, 4].map(i => row(HABITS.slice(i, i + 4).map(x => habit(r, x, w, h, x[short ? 2 : 1]))));
const counts = (r, w, h) => row(COUNTS.map(([k, name, max]) => tile(r, k, w, h, (on, color) => t(total(r, k) + " of " + max, 15, "semibold", { color, contentTransition: "numericText" }), name, { background: GROUND, border: { color: { color: INK, opacity: 0.25 }, width: 2 } })));   // an open one is a line, one with an entry on the picked day is filled
const number = (title, value, ...keys) => HStack({ spacing: 8, height: 38, margin: { trailing: -4 } }, VStack({ align: "leading", spacing: 4, ...LEFT }, second(title, 13), t(value, 15, "semibold", { privacy: true, contentTransition: "numericText" })), keys);
const add = (label, k, by, hidden) => quiet(label, "add", { k, by }, { font: 13, hidden });
const numbers = (ctx, r) => [number("Body fat, goal 10%", fatOf(r) + "%", add("−0.5", "fat", -0.5), add("+0.5", "fat", 0.5)),
  number("Money in " + sayDay(r.day, ctx.locale, { month: "long" }), rupees(moneyOf(r)), add("−1K", "money", -1000, moneyOf(r) <= 0), add("+1K", "money", 1000), add("+10K", "money", 10000))];
// the clock and the flag, with the picked day over the flag. From day 2 on, the arrows go back to a day that was missed
const top = (r, h, width) => { const w = seg7w(h, "000"), arrow = (icon, label, by, hidden, o) => round(icon, label, "step", { by }, { hidden, ...o });
  return HStack({ align: "bottom", spacing: 16 }, VStack({ align: "leading", spacing: 4 }, HStack({ spacing: 0, width: w }, second(r.label, 13), Spacer({ minLength: 4 }), second(r.line, 13)), clock(r, h)),
    VStack({ align: "leading", spacing: 2 }, HStack({ spacing: 8, height: 32 }, t(r.name, 15, "semibold", { minScale: 0.87, ...LEFT }), r.today > FIRST ? [arrow("caret-left", "Day before", 1, r.back >= Math.min(60, r.today - FIRST)), arrow("caret-right", "Day after", -1, r.back === 0, { frameAlign: "trailing" })] : null), flag(r, width - w - 16, 3))); };
const grid = (ctx, r, w) => { const k = viewOf(ctx, r), h = w / 31 * 12;
  return VStack({ align: "leading", spacing: 0 }, HStack({ spacing: 8, height: 32, width: w }, t(NAMES[k], 15, "semibold", { fixedSize: true }), second(about(ctx, r, k), 15, { minScale: 0.87, privacy: k === "fat" || k === "money", contentTransition: "numericText", ...LEFT }),
    round("caret-left", "Metric before", "turn", { by: -1 }), round("caret-right", "Next metric", "turn", { by: 1 }, { frameAlign: "trailing" })),
    k === "fat" || k === "money" ? VStack({ spacing: 4, height: h }, (k === "fat" ? fatMap : moneyMap)(r, w, h - 20), months(r, w)) : yearMap(r, k, w, true)); };
const save = (ctx, r, entry, k) => { const days = { ...r.days }; if (Object.keys(entry).length) days[r.day] = entry; else delete days[r.day]; ctx.state.days = days; if (LARGER.includes(ctx.family)) ctx.state.view = { on: r.today, key: k }; };

widget = {
  layout: 2,
  settings: { option: { title: "Grid starts on", type: "list", choices: Object.values(NAMES), default: NAMES.all } },
  initialState: { log: {}, days: null, back: { on: 0, n: 0 }, view: { on: 0, key: "all" } },
  refreshMinutes: 720,
  timeline(ctx) { return midnights(ctx.now); },
  leftOut: { small: ["add", "turn", "step"], medium: ["add", "turn", "step"], large: ["add", "turn"] },
  actions: {
    rec(ctx, { k }) { const r = read(ctx), e = { ...r.entry }; if (e[k]) delete e[k]; else e[k] = 1; save(ctx, r, e, k); },
    add(ctx, { k, by }) { const r = read(ctx), e = { ...r.entry }, had = e.money ?? 0;
      if (k === "fat") e.fat = within(3, fatOf(r) + by, 60); else { const v = Math.max(had - moneyOf(r), had + by); if (v) e.money = v; else delete e.money; } save(ctx, r, e, k); },
    turn(ctx, { by }) { const r = read(ctx); ctx.state.view = { on: r.today, key: VIEWS[(VIEWS.indexOf(viewOf(ctx, r)) + by + VIEWS.length) % VIEWS.length] }; },
    step(ctx, { by }) { const r = read(ctx); ctx.state.back = { on: r.today, n: within(0, r.back + by, Math.max(0, Math.min(60, r.today - FIRST))) }; },
  },
  lockScreen: {
    circular: ctx => { const r = read(ctx); return Gauge({ value: r.done, max: 8, valueLabel: r.done + "/8", label: "Today", style: "circularCapacity" }); },
    rectangular: ctx => { const r = read(ctx), next = HABITS.find(h => !r.entry[h[0]]);
      return VStack({ align: "leading", spacing: 3, maxWidth: "infinity", frameAlign: "leading" }, Text(r.early ? "Starts in " + r.shown + " " + r.line : "Day " + r.run + ", " + r.done + " of 8", { font: 15, weight: "semibold", lineLimit: 1 }),
        Text(next ? "Next: " + next[1] : "All 8 done", { font: 15, lineLimit: 1, minScale: 0.6 }), Progress({ value: r.done, total: 8 })); },
    inline: ctx => { const r = read(ctx); return Text(r.early ? "Race in " + r.shown + " " + r.line : "Day " + r.run + ", " + r.done + " of 8 done"); },
  },
  extraWide: ctx => widget.render(ctx),
  render(ctx) {
    const f = ctx.family, r = read(ctx), gap = (min, max) => Spacer({ minLength: min, maxHeight: max });
    if (f === "small") { const s = (ctx.width - 48) / 3, pad = HABITS.map(x => habit(r, x, s, s));   // 9 keys: the day, and the 8 habits
      return VStack({ ...base, padding: 0, spacing: 8 }, row([VStack({ spacing: 4, width: s, height: s }, clock(r, 15), second(r.done + "/8", 13)), ...pad.slice(0, 2)]), row(pad.slice(2, 5)), row(pad.slice(5))); }
    if (f === "medium") { const w = seg7w(40, "000"), tw = (ctx.width - 32 - 4 - w - 16 - 24) / 4;
      return HStack({ ...base, padding: 0, spacing: 16 }, VStack({ align: "leading", spacing: 0, width: w, maxHeight: "infinity", padding: { vertical: 4 }, margin: { leading: 4 } }, second(r.label, 13), gap(4, 4), clock(r, 40), gap(6), flag(r, w, 2), gap(6), second(r.done + " of 8 done", 13)),
        VStack({ spacing: 8 }, habits(r, tw, (ctx.height - 40) / 2, true))); }
    const wide = ctx.width - 40, tw = (ctx.width - 32 - 24) / 4, reach = { margin: { horizontal: -4 } };
    if (f === "large") return VStack({ ...base, align: "leading", spacing: 0 }, top(r, 56, wide), gap(8), HStack({ spacing: 8 }, t(r.says, 15, "semibold", LEFT), second(about(ctx, r, "all"))), gap(6, 6), yearMap(r, "all", wide), gap(10),
      VStack({ spacing: 8, ...reach, margin: { horizontal: -4, bottom: -4 } }, habits(r, tw, 47), counts(r, tw, 47)));
    if (f === "extraWide") { const w = (ctx.width - 72) / 2, s = (w + 4 - 24) / 4;
      return HStack({ ...base, align: "top", spacing: 32 }, VStack({ align: "leading", spacing: 0, width: w, maxHeight: "infinity" }, top(r, 72, w), gap(12), grid(ctx, r, w)),
        VStack({ align: "leading", spacing: 0, width: w, maxHeight: "infinity" }, VStack({ spacing: 8, margin: { top: -4, trailing: -4 } }, habits(r, s, 66), counts(r, s, 66)), gap(12), VStack({ spacing: 8 }, numbers(ctx, r)))); }
    return VStack({ ...base, align: "leading", spacing: 0 }, top(r, 56, wide), gap(8), grid(ctx, r, wide), gap(10), VStack({ spacing: 8, ...reach }, habits(r, tw, 50), counts(r, tw, 50)), gap(10), VStack({ spacing: 8 }, numbers(ctx, r)));
  },
};
