# Month Calendar — macOS desktop widget

A native WidgetKit widget (macOS 14 Sonoma or later) that shows:

- **Today** — red filled circle, plus weekday name and date
- **All days of the current month** in a grid
- **Weekdays vs weekends** — weekend columns/days tinted orange, today labelled *Weekday* or *Weekend*, and month totals (e.g. "23 weekdays · 8 weekend days")

Weekend days and the first day of the week follow your Mac's region settings
(`Calendar.isDateInWeekend`, `Calendar.firstWeekday`), so they are correct for Mon-first or Fri–Sat-weekend regions too.
The widget refreshes itself at midnight.

Sizes: small (grid), medium (today + grid), large (today, legend, big grid).

## Build & install

Requires Xcode 15+ and [XcodeGen](https://github.com/yonaskolb/XcodeGen).

```bash
brew install xcodegen
```

```bash
cd macos-calendar-widget && xcodegen generate && open MonthCalendar.xcodeproj
```

1. In Xcode, select each target (`MonthCalendar`, `MonthCalendarWidget`) → *Signing & Capabilities* → choose your Team (a free Apple ID works).
2. Run the `MonthCalendar` scheme once (⌘R). macOS only lists a widget after its app has launched.
3. Right-click the desktop → **Edit Widgets…** → search **Month Calendar** → drag it onto the desktop or into Notification Center.

To keep it after quitting Xcode, copy the built app from *Product → Show Build Folder* into `/Applications` and open it once.

## Files

| Path | Purpose |
| --- | --- |
| `Shared/MonthCalendar.swift` | Foundation-only month model (grid, today, weekend flags, counts) |
| `Shared/MonthGridView.swift` | SwiftUI grid, today summary and legend, shared by app and widget |
| `Widget/MonthCalendarWidget.swift` | WidgetKit widget + midnight timeline |
| `App/MonthCalendarApp.swift` | Host app (required by macOS to ship a widget) |
| `project.yml` | XcodeGen spec |
