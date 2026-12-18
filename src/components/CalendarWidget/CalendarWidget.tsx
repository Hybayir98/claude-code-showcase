import { useEffect, useMemo, useState } from 'react';
import {
  buildMonthGrid,
  DEFAULT_WEEK_START,
  DEFAULT_WEEKEND,
  getWeekdayOrder,
  type Weekday,
} from '../../utils/calendar';
import './CalendarWidget.css';

export interface CalendarWidgetProps {
  /** Fixed "today". Omit to use the live clock (rolls over at midnight). */
  today?: Date;
  locale?: string;
  weekStartsOn?: Weekday;
  weekendDays?: readonly Weekday[];
}

const msUntilMidnight = (now: Date): number =>
  new Date(now.getFullYear(), now.getMonth(), now.getDate() + 1).getTime() - now.getTime();

/** Live date that updates itself at local midnight. */
const useToday = (fixed?: Date): Date => {
  const [now, setNow] = useState(() => fixed ?? new Date());

  useEffect(() => {
    if (fixed) return setNow(fixed);
    const id = setTimeout(() => setNow(new Date()), msUntilMidnight(now) + 1000);
    return () => clearTimeout(id);
  }, [fixed, now]);

  return fixed ?? now;
};

export const CalendarWidget = ({
  today: todayProp,
  locale,
  weekStartsOn = DEFAULT_WEEK_START,
  weekendDays = DEFAULT_WEEKEND,
}: CalendarWidgetProps) => {
  const today = useToday(todayProp);
  const weeks = useMemo(
    () => buildMonthGrid(today, { weekStartsOn, weekendDays }),
    [today, weekStartsOn, weekendDays],
  );

  const fmt = useMemo(
    () => ({
      title: new Intl.DateTimeFormat(locale, { month: 'long', year: 'numeric' }),
      weekdayShort: new Intl.DateTimeFormat(locale, { weekday: 'short' }),
      full: new Intl.DateTimeFormat(locale, { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric' }),
    }),
    [locale],
  );

  // 2023-01-01 was a Sunday, so day N of that month has weekday N-1.
  const weekdayLabel = (wd: Weekday) => fmt.weekdayShort.format(new Date(2023, 0, 1 + wd));

  const days = weeks.flat().filter((c) => c !== null);
  const weekendCount = days.filter((c) => c.isWeekend).length;
  const weekdayCount = days.length - weekendCount;
  const title = fmt.title.format(today);

  return (
    <section className="cal" aria-label="Calendar">
      <header className="cal__header">
        <h2 className="cal__title">{title}</h2>
        <p className="cal__today">
          Today is <strong>{fmt.full.format(today)}</strong>
        </p>
      </header>

      <table className="cal__grid" role="grid" aria-label={title}>
        <thead>
          <tr>
            {getWeekdayOrder(weekStartsOn).map((wd) => {
              const weekend = weekendDays.includes(wd);
              return (
                <th key={wd} scope="col" className="cal__weekday" data-weekend={weekend}>
                  {weekdayLabel(wd)}
                </th>
              );
            })}
          </tr>
        </thead>
        <tbody>
          {weeks.map((week, wi) => (
            <tr key={wi}>
              {week.map((cell, ci) => {
                if (!cell) return <td key={ci} className="cal__day cal__day--empty" aria-hidden="true" />;
                const kind = cell.isWeekend ? 'weekend' : 'weekday';
                const label = `${fmt.full.format(cell.date)}, ${kind}${cell.isToday ? ', today' : ''}`;
                return (
                  <td
                    key={ci}
                    role="gridcell"
                    className="cal__day"
                    data-weekend={cell.isWeekend}
                    data-today={cell.isToday}
                    aria-current={cell.isToday ? 'date' : undefined}
                    aria-label={label}
                  >
                    {cell.day}
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>

      <footer className="cal__legend">
        <span className="cal__chip cal__chip--weekday">Weekday</span>
        <span className="cal__chip cal__chip--weekend">Weekend</span>
        <span className="cal__chip cal__chip--today">Today</span>
        <span className="cal__count">
          {weekdayCount} weekdays · {weekendCount} weekend days
        </span>
      </footer>
    </section>
  );
};
