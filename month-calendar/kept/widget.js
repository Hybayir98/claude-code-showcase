// Month calendar: today on a tear-off pad, all days of this month in a grid, weekend columns on a band.
const FULL = { maxWidth: "infinity", maxHeight: "infinity" };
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
const daysFrom = (first, n) => Array.from({ length: n }, (_, i) => first + i);
const midnights = (now, n = 3) => Array.from({ length: n }, (_, i) => { const d = new Date(now); return { at: new Date(d.getFullYear(), d.getMonth(), d.getDate() + i + 1).getTime() + 1000, state: {} }; });
const weekOf = (day, firstWeekday = 0) => daysFrom(day - (partsOf(day).weekday - firstWeekday + 7) % 7, 7);
const weekNumber = day => { const thursday = day - (partsOf(day).weekday + 6) % 7 + 3; return 1 + Math.floor((thursday - dayAt(partsOf(thursday).year, 1, 1)) / 7); };
const daysInMonth = (year, month) => partsOf(dayAt(year, month + 1, 0)).n;
const monthGrid = (year, month, firstWeekday = 0) => { const first = weekOf(dayAt(year, month, 1), firstWeekday)[0], weeks = Math.ceil((dayAt(year, month + 1, 1) - first) / 7); return Array.from({ length: weeks }, (_, w) => daysFrom(first + w * 7, 7).map(day => ({ day, n: partsOf(day).n, inMonth: partsOf(day).month === (month + 11) % 12 + 1 }))); };
const weekdayLabels = (locale, firstWeekday = 0, width = "narrow") => daysFrom(3 + firstWeekday, 7).map(day => sayDay(day, locale, { weekday: width }));
const system = ({ ground = { light: "#FFFFFF", dark: "#1F1F1F" }, well = { light: "#F4F4F4", dark: "#2C2C2C" }, ink = { light: "#1A1A1A", dark: "#EFEFEF" }, gray = { light: "#1A1A1AB3", dark: "#EFEFEFB3" }, accent = ink, muted = { light: "#1A1A1A9E", dark: "#EFEFEF8C" } } = {}) => {
  const t = (s, font, weight, o = {}) => Text(String(s), { font, weight, color: ink, lineLimit: 1, ...o });
  return { ground, well, ink, gray, accent, muted, t, second: (s, font = 15, o = {}) => t(s, font, "regular", { color: gray, ...o }),
    hero: (label, value, font = 34, o = {}) => VStack({ align: "leading", spacing: 2 }, t(label, 15, "regular", { color: gray }), t(value, font, "bold", { contentTransition: "numericText", accentable: true, ...o })),
    box: (o, ...kids) => VStack({ align: "leading", spacing: 6, padding: 12, background: well, cornerRadius: 16, ...o }, kids),
    root: { containerBackground: { linear: [ground, ground] }, tint: accent, color: ink, lineGap: 3, padding: 4, ...FULL } }; };

const FIRST = 1;   // weeks start on Monday
const weekend = day => { const w = partsOf(day).weekday; return w === 0 || w === 6; };
const { t, second, hero, box, ground, well, ink, gray, accent, root } = system({
  ground: { light: "#F3D350", dark: "#2F2601" }, well: { light: "#E6C103", dark: "#403400" }, ink: { light: "#261F01", dark: "#F7F2DF" },
  gray: { light: "#261F01BF", dark: "#F7F2DFB8" }, accent: { light: "#564700", dark: "#E2C65B" }, muted: { light: "#261F01B8", dark: "#F7F2DF9E" } });
const LEFT = { maxWidth: "infinity", frameAlign: "leading" };

widget = {
  layout: 2,
  initialState: {},
  refreshMinutes: 720,
  timeline(ctx) { return midnights(ctx.now); },
  extraWide: ctx => widget.render(ctx),
  render(ctx) {
    const f = ctx.family, W = ctx.width - 40, H = ctx.height - 40, loc = ctx.locale;
    const today = dayOf(ctx.now, ctx.timeZone), p = partsOf(today);
    const monthName = sayDay(today, loc, { month: "long" }), dayName = sayDay(today, loc, { weekday: "long" });
    const days = daysFrom(dayAt(p.year, p.month, 1), daysInMonth(p.year, p.month));
    const ends = days.filter(weekend).length, works = days.length - ends;
    const after = days.filter(d => d > today), worksLeft = after.filter(d => !weekend(d)).length, endsLeft = after.length - worksLeft;
    const weeks = monthGrid(p.year, p.month, FIRST);

    // One day of the grid. Today is a filled capsule in the ink.
    const cell = (c, w, h, font) => {
      if (!c.inMonth) return Rectangle({ fill: "clear", width: w, height: h });
      const on = c.day === today, wk = weekend(c.day);
      return ZStack({ width: w, height: h },
        on ? Capsule({ fill: ink, width: Math.min(w - 2, Math.max(h, font * 1.9)), height: Math.min(h, w - 2), label: "Today" }) : null,
        Text(String(c.n), { font, weight: on || wk ? "bold" : "regular", color: on ? ground : wk ? accent : ink, monospacedDigit: true }));
    };
    // The month: 7 columns, Saturday and Sunday on a band.
    const grid = (w, h, font, labelH) => {
      const cw = w / 7, rh = (h - labelH) / weeks.length, labels = weekdayLabels(loc, FIRST, font >= 17 ? "short" : "narrow");
      return HStack({ spacing: 0, width: w, height: h },
        labels.map((lab, i) => {
          const wk = weekend(weeks[0][i].day);
          return VStack({ spacing: 0, width: cw, height: h, ...(wk ? { background: well, cornerRadius: 10 } : {}) },
            t(lab, 13, wk ? "bold" : "regular", { color: wk ? accent : gray, height: labelH }),
            weeks.map(row => cell(row[i], cw, rh, font)));
        }));
    };
    // The tear-off pad: weekday on the band, the date on the page.
    const pad = (w, h, big, head, foot) => VStack({ spacing: 0, width: w, height: h, background: well, cornerRadius: "concentric" },
      t(head, 15, "bold", { color: ground, background: accent, height: 30, maxWidth: "infinity", minScale: 0.8, padding: { horizontal: 6 } }),
      VStack({ spacing: 0, ...FULL }, t(p.n, big, "bold", { accentable: true }), foot ? second(foot, 15, { minScale: 0.8 }) : null));
    const top = (h) => HStack({ spacing: 16, height: h, align: "top" }, pad(96, h, 34, dayName, monthName),
      VStack({ align: "leading", spacing: 6, ...LEFT }, hero(String(p.year), monthName, 28, { minScale: 0.8 }), second(works + " weekdays", 15), second(ends + " weekend days", 15)));
    const left = () => box({ maxWidth: "infinity", spacing: 8 }, second("Still to come in " + monthName, 15),
      HStack({ spacing: 16 }, hero("Weekdays", String(worksLeft), 28), hero("Weekend days", String(endsLeft), 28)));

    if (f === "small") {
      const data = weeks.flat().map(c => (c.inMonth ? (weekend(c.day) ? 1 : 0.35) : null));
      const at = weeks.flat().findIndex(c => c.day === today), dh = H - 18 - 34 - 10;
      return VStack({ ...root, align: "leading", spacing: 0 },
        second(monthName, 15, { height: 18 }),
        t(sayDay(today, loc, { weekday: "short" }) + " " + p.n, 28, "bold", { height: 34, accentable: true }),
        Spacer({ minLength: 0 }),
        Dots({ data, columns: 7, gap: 0.3, shape: "rounded", color: accent, today: at, width: dh * 7 / weeks.length, height: dh, frameAlign: "leading", label: monthName + ": weekends dark, today ringed" }));
    }
    if (f === "medium")
      return HStack({ ...root, spacing: 16, align: "top" }, pad(96, H, 48, monthName), grid(W - 112, H, 13, 18));
    if (f === "extraWide") {
      const cw = (W - 32) / 2;
      return HStack({ ...root, spacing: 32, align: "top" },
        VStack({ spacing: 16, width: cw, height: H }, top(110), Spacer({ minLength: 0 }), left()),
        grid(cw, H, 15, 24));
    }
    const xl = f === "extraLarge", bottom = xl ? 108 + 16 : 0;
    return VStack({ ...root, spacing: 16, align: "leading" }, top(110), grid(W, H - 110 - 16 - bottom, 15, 24), xl ? left() : null);
  },
};
