# Planora: Campus Event and Budget Manager

Planora is a console-based Python application that helps student clubs and campus administrators register events, check venue/date clashes, forecast event finances, book tickets, and view summary analytics.

## Features
- Create and list campus events
- Validate dates, numeric inputs, and required text fields
- Detect a venue being booked twice on the same date
- Calculate break-even ticket sales using `ceil(fixed_cost / ticket_price)`
- Estimate maximum revenue, profit/loss, and financial risk
- Book tickets while preventing bookings above capacity
- Generate a booking receipt
- Save event and booking data in CSV files
- Display campus-level analytics

## Requirements
- Python 3.8 or later
- No third-party packages required

## Run
1. Download `planora.py`.
2. Open a terminal in the same folder.
3. Run: `python planora.py`
4. The program creates `events.csv` and `bookings.csv` automatically.

## Menu
1. View events
2. Create event
3. Book tickets
4. Event financial report
5. Campus admin analytics
6. Exit

## CSV data
`events.csv` stores event ID, name, date, venue, capacity, fixed cost, ticket price, and tickets sold.
`bookings.csv` stores booking ID, event ID, student name, ticket quantity, and amount.

## Core formulas
- Break-even tickets = ceiling(Fixed cost / Ticket price)
- Revenue = Tickets sold × Ticket price
- Maximum revenue = Capacity × Ticket price
- Profit/Loss = Revenue − Fixed cost

Risk classification used in this prototype:
- HIGH: break-even tickets exceed capacity
- MEDIUM: break-even tickets exceed 75% of capacity
- LOW: otherwise

## Important scope note
The originally submitted prototype used an in-memory sample list and showed event creation, conflict checking, and break-even calculations. This expanded demonstration version adds CSV persistence, ticket booking, receipts, financial reports, and analytics. The risk bands are simple rule-based estimates, not a guarantee of actual event profitability.

## Team
- Prisha Sahni — CSV/file management and data persistence
- Aditya Singh — break-even, profit projection, and conflict detection logic
- Manan Dhek — prompts and input validation
- Rishu Jaiswal — analytics, test cases, documentation, and flowcharts
