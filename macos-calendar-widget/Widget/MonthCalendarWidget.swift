import SwiftUI
import WidgetKit

struct DayEntry: TimelineEntry {
    let date: Date
}

/// One entry for now and one at next midnight, so "today" moves on its own.
struct DayProvider: TimelineProvider {
    func placeholder(in context: Context) -> DayEntry { DayEntry(date: Date()) }

    func getSnapshot(in context: Context, completion: @escaping (DayEntry) -> Void) {
        completion(DayEntry(date: Date()))
    }

    func getTimeline(in context: Context, completion: @escaping (Timeline<DayEntry>) -> Void) {
        let now = Date()
        let calendar = Calendar.current
        let tomorrow = calendar.date(byAdding: .day, value: 1, to: calendar.startOfDay(for: now))!
        completion(Timeline(entries: [DayEntry(date: now), DayEntry(date: tomorrow)], policy: .atEnd))
    }
}

struct MonthCalendarWidgetView: View {
    @Environment(\.widgetFamily) private var family
    let entry: DayEntry

    var body: some View {
        let month = MonthCalendar(today: entry.date)
        Group {
            switch family {
            case .systemSmall:
                MonthGridView(month: month, fontSize: 9)
            case .systemMedium:
                HStack(alignment: .top, spacing: 14) {
                    TodaySummaryView(month: month)
                        .frame(width: 96, alignment: .leading)
                    MonthGridView(month: month, fontSize: 9.5)
                }
            default: // .systemLarge, .systemExtraLarge
                VStack(alignment: .leading, spacing: 10) {
                    HStack(alignment: .bottom) {
                        TodaySummaryView(month: month, compact: true)
                        Spacer()
                        LegendView(month: month)
                    }
                    MonthGridView(month: month, fontSize: 15)
                    Spacer(minLength: 0)
                }
            }
        }
        .containerBackground(.background, for: .widget)
    }
}

@main
struct MonthCalendarWidget: Widget {
    var body: some WidgetConfiguration {
        StaticConfiguration(kind: "MonthCalendarWidget", provider: DayProvider()) { entry in
            MonthCalendarWidgetView(entry: entry)
        }
        .configurationDisplayName("Month Calendar")
        .description("Today, all days of this month, weekdays and weekends.")
        .supportedFamilies([.systemSmall, .systemMedium, .systemLarge])
    }
}

#Preview(as: .systemMedium) {
    MonthCalendarWidget()
} timeline: {
    DayEntry(date: Date())
}
