import SwiftUI

/// Colors used across the app and the widget.
enum CalendarPalette {
    static let today = Color.red
    static let weekend = Color.orange
    static let weekday = Color.primary
}

/// The month grid: weekday headers + day numbers.
/// Weekend columns are tinted, today is a filled red circle.
struct MonthGridView: View {
    let month: MonthCalendar
    var fontSize: CGFloat = 11
    var showsTitle: Bool = true

    var body: some View {
        VStack(spacing: fontSize * 0.35) {
            if showsTitle {
                Text(month.monthTitle)
                    .font(.system(size: fontSize * 1.15, weight: .semibold))
                    .foregroundStyle(CalendarPalette.today)
                    .frame(maxWidth: .infinity, alignment: .leading)
            }

            let columns = Array(repeating: GridItem(.flexible(), spacing: 0), count: 7)
            LazyVGrid(columns: columns, spacing: fontSize * 0.25) {
                ForEach(month.weekdays) { header in
                    Text(header.symbol)
                        .font(.system(size: fontSize * 0.85, weight: .bold))
                        .foregroundStyle(header.isWeekend ? CalendarPalette.weekend : .secondary)
                        .frame(maxWidth: .infinity)
                }
                ForEach(month.cells) { cell in
                    DayCell(cell: cell, fontSize: fontSize)
                }
            }
        }
    }
}

private struct DayCell: View {
    let cell: CalendarCell
    let fontSize: CGFloat

    var body: some View {
        ZStack {
            if cell.isWeekend {
                RoundedRectangle(cornerRadius: fontSize * 0.3)
                    .fill(CalendarPalette.weekend.opacity(0.12))
            }
            if cell.isToday {
                Circle().fill(CalendarPalette.today)
                    .padding(-fontSize * 0.1)
            }
            if let day = cell.day {
                Text("\(day)")
                    .font(.system(size: fontSize, weight: cell.isToday ? .bold : .regular).monospacedDigit())
                    .foregroundStyle(cell.isToday ? .white
                                     : cell.isWeekend ? CalendarPalette.weekend
                                     : CalendarPalette.weekday)
            }
        }
        .frame(maxWidth: .infinity)
        .frame(height: fontSize * 1.55)
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(accessibilityText)
    }

    private var accessibilityText: String {
        guard let day = cell.day else { return "" }
        var parts = ["\(day)", cell.isWeekend ? "weekend" : "weekday"]
        if cell.isToday { parts.insert("Today", at: 0) }
        return parts.joined(separator: ", ")
    }
}

/// "Today: Friday 18 · Weekday" plus month totals.
struct TodaySummaryView: View {
    let month: MonthCalendar
    var compact: Bool = false

    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(month.todayWeekdayName.uppercased())
                .font(.system(size: compact ? 10 : 12, weight: .semibold))
                .foregroundStyle(CalendarPalette.today)
            Text("\(month.todayDay)")
                .font(.system(size: compact ? 34 : 48, weight: .light).monospacedDigit())
            Label(month.todayIsWeekend ? "Weekend" : "Weekday",
                  systemImage: month.todayIsWeekend ? "sun.max.fill" : "briefcase.fill")
                .font(.system(size: 11, weight: .medium))
                .foregroundStyle(month.todayIsWeekend ? CalendarPalette.weekend : .secondary)
            if !compact {
                Spacer(minLength: 0)
                LegendView(month: month)
            }
        }
    }
}

/// Legend with counts of weekdays vs weekend days in this month.
struct LegendView: View {
    let month: MonthCalendar

    var body: some View {
        VStack(alignment: .leading, spacing: 2) {
            legendRow(color: CalendarPalette.weekday.opacity(0.7), text: "\(month.weekdayCount) weekdays")
            legendRow(color: CalendarPalette.weekend, text: "\(month.weekendCount) weekend days")
        }
        .font(.system(size: 10))
        .foregroundStyle(.secondary)
    }

    private func legendRow(color: Color, text: String) -> some View {
        HStack(spacing: 4) {
            Circle().fill(color).frame(width: 6, height: 6)
            Text(text)
        }
    }
}
