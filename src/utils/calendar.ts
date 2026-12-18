/** 0 = Sunday … 6 = Saturday (same as Date#getDay). */
export type Weekday = 0 | 1 | 2 | 3 | 4 | 5 | 6;

export interface DayCell {
  date: Date;
  day: number;
  weekday: Weekday;
  isToday: boolean;
  isWeekend: boolean;
}

export type Week = (DayCell | null)[];

export interface MonthGridOptions {
  weekStartsOn?: Weekday;
  weekendDays?: readonly Weekday[];
}

export const DEFAULT_WEEK_START: Weekday = 1;
export const DEFAULT_WEEKEND: readonly Weekday[] = [6, 0];

export const isWeekend = (date: Date, weekendDays: readonly Weekday[] = DEFAULT_WEEKEND): boolean =>
  weekendDays.includes(date.getDay() as Weekday);

export const getWeekdayOrder = (weekStartsOn: Weekday = DEFAULT_WEEK_START): Weekday[] =>
  Array.from({ length: 7 }, (_, i) => ((weekStartsOn + i) % 7) as Weekday);

const isSameDay = (a: Date, b: Date): boolean =>
  a.getFullYear() === b.getFullYear() && a.getMonth() === b.getMonth() && a.getDate() === b.getDate();

/** Month containing `today`, split into 7-day rows; blank slots are `null`. */
export const buildMonthGrid = (
  today: Date,
  { weekStartsOn = DEFAULT_WEEK_START, weekendDays = DEFAULT_WEEKEND }: MonthGridOptions = {},
): Week[] => {
  const year = today.getFullYear();
  const month = today.getMonth();
  const daysInMonth = new Date(year, month + 1, 0).getDate();
  const leading = (new Date(year, month, 1).getDay() - weekStartsOn + 7) % 7;

  const cells: (DayCell | null)[] = Array.from({ length: leading }, () => null);
  for (let day = 1; day <= daysInMonth; day++) {
    const date = new Date(year, month, day);
    cells.push({
      date,
      day,
      weekday: date.getDay() as Weekday,
      isToday: isSameDay(date, today),
      isWeekend: isWeekend(date, weekendDays),
    });
  }
  while (cells.length % 7 !== 0) cells.push(null);

  const weeks: Week[] = [];
  for (let i = 0; i < cells.length; i += 7) weeks.push(cells.slice(i, i + 7));
  return weeks;
};
