import { buildMonthGrid, getWeekdayOrder, isWeekend } from '../src/utils/calendar';

describe('isWeekend', () => {
  it('treats Saturday and Sunday as weekend by default', () => {
    expect(isWeekend(new Date(2026, 11, 19))).toBe(true); // Sat
    expect(isWeekend(new Date(2026, 11, 20))).toBe(true); // Sun
    expect(isWeekend(new Date(2026, 11, 18))).toBe(false); // Fri
  });

  it('respects custom weekend days', () => {
    // Fri + Sat weekend
    expect(isWeekend(new Date(2026, 11, 18), [5, 6])).toBe(true);
    expect(isWeekend(new Date(2026, 11, 20), [5, 6])).toBe(false);
  });
});

describe('getWeekdayOrder', () => {
  it('starts on Monday by default', () => {
    expect(getWeekdayOrder()).toEqual([1, 2, 3, 4, 5, 6, 0]);
  });

  it('can start on Sunday', () => {
    expect(getWeekdayOrder(0)).toEqual([0, 1, 2, 3, 4, 5, 6]);
  });
});

describe('buildMonthGrid', () => {
  const today = new Date(2026, 11, 18, 15, 30); // Fri 18 Dec 2026

  it('contains every day of the month exactly once', () => {
    const days = buildMonthGrid(today).flat().filter((c) => c !== null);
    expect(days.map((d) => d.day)).toEqual(Array.from({ length: 31 }, (_, i) => i + 1));
  });

  it('pads the first week so day 1 lands on its weekday (Monday start)', () => {
    const [firstWeek] = buildMonthGrid(today);
    // 1 Dec 2026 is a Tuesday -> one blank (Mon) before it
    expect(firstWeek[0]).toBeNull();
    expect(firstWeek[1]?.day).toBe(1);
  });

  it('pads with Sunday start', () => {
    const [firstWeek] = buildMonthGrid(today, { weekStartsOn: 0 });
    expect(firstWeek.slice(0, 2)).toEqual([null, null]);
    expect(firstWeek[2]?.day).toBe(1);
  });

  it('produces full 7-day rows', () => {
    buildMonthGrid(today).forEach((week) => expect(week).toHaveLength(7));
  });

  it('marks only today as today', () => {
    const todays = buildMonthGrid(today).flat().filter((c) => c?.isToday);
    expect(todays).toHaveLength(1);
    expect(todays[0]?.day).toBe(18);
  });

  it('flags weekend days', () => {
    const cells = buildMonthGrid(today).flat();
    expect(cells.find((c) => c?.day === 19)?.isWeekend).toBe(true);
    expect(cells.find((c) => c?.day === 18)?.isWeekend).toBe(false);
    expect(cells.filter((c) => c?.isWeekend)).toHaveLength(8); // Dec 2026: 4 Sat + 4 Sun
  });

  it('handles leap-year February', () => {
    const days = buildMonthGrid(new Date(2028, 1, 10)).flat().filter((c) => c !== null);
    expect(days).toHaveLength(29);
  });
});
