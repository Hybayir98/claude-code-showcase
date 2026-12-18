import SwiftUI

/// Host app. macOS only offers a widget whose containing app has been launched once.
@main
struct MonthCalendarApp: App {
    var body: some Scene {
        WindowGroup("Month Calendar") {
            ContentView()
        }
        .windowResizability(.contentSize)
    }
}

struct ContentView: View {
    @State private var month = MonthCalendar()

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            HStack(alignment: .bottom) {
                TodaySummaryView(month: month, compact: true)
                Spacer()
                LegendView(month: month)
            }
            MonthGridView(month: month, fontSize: 16)
            Divider()
            Text("To add the widget: right-click the desktop → Edit Widgets… → search “Month Calendar”.")
                .font(.callout)
                .foregroundStyle(.secondary)
        }
        .padding(20)
        .frame(width: 380)
        .onReceive(NotificationCenter.default.publisher(for: .NSCalendarDayChanged)) { _ in
            month = MonthCalendar()
        }
    }
}
