import { render, screen, within } from '@testing-library/react';
import { CalendarWidget, type CalendarWidgetProps } from '../src/components/CalendarWidget/CalendarWidget';

const getMockProps = (overrides: Partial<CalendarWidgetProps> = {}): CalendarWidgetProps => ({
  today: new Date(2026, 11, 18),
  locale: 'en-US',
  ...overrides,
});

describe('CalendarWidget', () => {
  it('shows the current month and year', () => {
    render(<CalendarWidget {...getMockProps()} />);
    expect(screen.getByRole('heading', { name: 'December 2026' })).toBeInTheDocument();
  });

  it('renders all days of the month', () => {
    render(<CalendarWidget {...getMockProps()} />);
    const grid = screen.getByRole('grid');
    expect(within(grid).getAllByRole('gridcell', { name: /December/ })).toHaveLength(31);
  });

  it('highlights today', () => {
    render(<CalendarWidget {...getMockProps()} />);
    const todayCell = screen.getByRole('gridcell', { current: 'date' });
    expect(todayCell).toHaveTextContent('18');
    expect(todayCell).toHaveAccessibleName(/today/i);
  });

  it('labels weekday headers and marks weekend columns', () => {
    render(<CalendarWidget {...getMockProps()} />);
    const headers = screen.getAllByRole('columnheader');
    expect(headers.map((h) => h.textContent)).toEqual(['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']);
    expect(headers.filter((h) => h.dataset.weekend === 'true').map((h) => h.textContent)).toEqual(['Sat', 'Sun']);
  });

  it('marks weekend days and weekdays', () => {
    render(<CalendarWidget {...getMockProps()} />);
    expect(screen.getByRole('gridcell', { name: /December 19.*weekend/ })).toHaveAttribute('data-weekend', 'true');
    expect(screen.getByRole('gridcell', { name: /December 17.*weekday/ })).toHaveAttribute('data-weekend', 'false');
  });

  it('shows a weekday/weekend summary for the month', () => {
    render(<CalendarWidget {...getMockProps()} />);
    expect(screen.getByText('23 weekdays · 8 weekend days')).toBeInTheDocument();
  });
});
