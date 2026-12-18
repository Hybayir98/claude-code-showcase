import Foundation

/// One cell of the month grid. Blank padding cells have `day == nil`.
struct CalendarCell: Identifiable, Hashable {
    let id: Int
    let day: Int?
    let isToday: Bool
    let isWeekend: Bool
}

/// A column header (Mon, Tue, …) and whether that weekday is a weekend day.
struct WeekdayHeader: Identifiable, Hashable {
    let id: Int
    let symbol: String
    let isWeekend: Bool
}

/// Pure, Foundation-only model of the current month.
/// Weekends and the first day of the week come from the user's locale/region
/// (e.g. Sat–Sun in most regions, Fri–Sat in some), not a hard-coded rule.
struct MonthCalendar {
    let monthTitle: String      // "December 2026"
    let todayDay: Int           // 18
    let todayWeekdayName: String // "Friday"
    let todayIsWeekend: Bool
    let weekdays: [WeekdayHeader]
    let cells: [CalendarCell]   // count is a multiple of 7
    let weekdayCount: Int       // working days in the month
    let weekendCount: Int       // weekend days in the month

    var rowCount: Int { cells.count / 7 }

    init(today: Date = Date(), calendar: Calendar = .current) {
        var cal = calendar
        cal.locale = calendar.locale ?? .current

        let comps = cal.dateComponents([.year, .month, .day], from: today)
        let firstOfMonth = cal.date(from: DateComponents(year: comps.year, month: comps.month, day: 1))!
        let daysInMonth = cal.range(of: .day, in: .month, for: firstOfMonth)!.count

        let titleFormatter = DateFormatter()
        titleFormatter.calendar = cal
        titleFormatter.locale = cal.locale
        titleFormatter.setLocalizedDateFormatFromTemplate("MMMMyyyy")
        monthTitle = titleFormatter.string(from: firstOfMonth)

        let dayNameFormatter = DateFormatter()
        dayNameFormatter.calendar = cal
        dayNameFormatter.locale = cal.locale
        dayNameFormatter.setLocalizedDateFormatFromTemplate("EEEE")
        todayWeekdayName = dayNameFormatter.string(from: today)
        todayDay = comps.day ?? 1
        todayIsWeekend = cal.isDateInWeekend(today)

        // Column headers, rotated so the locale's first weekday comes first.
        let leading = (cal.component(.weekday, from: firstOfMonth) - cal.firstWeekday + 7) % 7
        let gridStart = cal.date(byAdding: .day, value: -leading, to: firstOfMonth)!
        let symbols = cal.shortStandaloneWeekdaySymbols // index 0 = Sunday
        weekdays = (0..<7).map { column in
            let date = cal.date(byAdding: .day, value: column, to: gridStart)!
            let weekday = cal.component(.weekday, from: date) // 1 = Sunday
            return WeekdayHeader(id: column,
                                 symbol: String(symbols[weekday - 1].prefix(2)),
                                 isWeekend: cal.isDateInWeekend(date))
        }

        // Grid cells: leading blanks, the month's days, trailing blanks.
        var result: [CalendarCell] = []
        var weekdayTotal = 0
        var weekendTotal = 0
        for i in 0..<leading {
            result.append(CalendarCell(id: -1 - i, day: nil, isToday: false, isWeekend: weekdays[i].isWeekend))
        }
        for day in 1...daysInMonth {
            let date = cal.date(byAdding: .day, value: day - 1, to: firstOfMonth)!
            let weekend = cal.isDateInWeekend(date)
            if weekend { weekendTotal += 1 } else { weekdayTotal += 1 }
            result.append(CalendarCell(id: day, day: day, isToday: day == todayDay, isWeekend: weekend))
        }
        var pad = 0
        while result.count % 7 != 0 {
            let column = result.count % 7
            result.append(CalendarCell(id: 1000 + pad, day: nil, isToday: false, isWeekend: weekdays[column].isWeekend))
            pad += 1
        }

        cells = result
        weekdayCount = weekdayTotal
        weekendCount = weekendTotal
    }
}
