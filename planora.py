"""
PLANORA: Campus Event and Budget Manager
A console-based Python project using CSV files for persistent storage.

Run: python planora.py
The program creates events.csv and bookings.csv automatically.
"""

import csv
import math
import os
from datetime import datetime

EVENTS_FILE = "events.csv"
BOOKINGS_FILE = "bookings.csv"

EVENT_FIELDS = [
    "id", "name", "date", "venue", "capacity",
    "fixed_cost", "ticket_price", "tickets_sold"
]
BOOKING_FIELDS = ["booking_id", "event_id", "student_name", "quantity", "amount"]


def ensure_files():
    """Create CSV files with headers if they do not already exist."""
    if not os.path.exists(EVENTS_FILE):
        with open(EVENTS_FILE, "w", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=EVENT_FIELDS).writeheader()
    if not os.path.exists(BOOKINGS_FILE):
        with open(BOOKINGS_FILE, "w", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=BOOKING_FIELDS).writeheader()


def load_events():
    with open(EVENTS_FILE, "r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save_events(events):
    with open(EVENTS_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=EVENT_FIELDS)
        writer.writeheader()
        writer.writerows(events)


def append_booking(booking):
    with open(BOOKINGS_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=BOOKING_FIELDS)
        writer.writerow(booking)


def get_positive_int(prompt, allow_zero=False):
    while True:
        try:
            value = int(input(prompt))
            if value < 0 or (value == 0 and not allow_zero):
                print("Please enter a valid positive whole number.")
                continue
            return value
        except ValueError:
            print("Invalid input. Enter a whole number.")


def get_nonnegative_float(prompt, allow_zero=False):
    while True:
        try:
            value = float(input(prompt))
            if value < 0 or (value == 0 and not allow_zero):
                print("Please enter a valid non-negative amount.")
                continue
            return value
        except ValueError:
            print("Invalid input. Enter a number, for example 1250 or 1250.50.")


def get_valid_date(prompt="Event date (YYYY-MM-DD): "):
    while True:
        value = input(prompt).strip()
        try:
            datetime.strptime(value, "%Y-%m-%d")
            return value
        except ValueError:
            print("Invalid date. Use YYYY-MM-DD, for example 2026-12-10.")


def next_event_id(events):
    numbers = []
    for event in events:
        event_id = event.get("id", "")
        if event_id.startswith("EVT") and event_id[3:].isdigit():
            numbers.append(int(event_id[3:]))
    return f"EVT{(max(numbers, default=100) + 1):03d}"


def display_events(events=None):
    events = load_events() if events is None else events
    if not events:
        print("\nNo events have been registered yet.")
        return
    print("\n" + "-" * 92)
    print(f"{'ID':<9}{'EVENT':<24}{'DATE':<14}{'VENUE':<20}{'PRICE':>10}{'SEATS LEFT':>15}")
    print("-" * 92)
    for e in events:
        left = int(e["capacity"]) - int(e["tickets_sold"])
        print(f"{e['id']:<9}{e['name'][:22]:<24}{e['date']:<14}"
              f"{e['venue'][:18]:<20}{float(e['ticket_price']):>10.2f}{left:>15}")
    print("-" * 92)


def calculate_finances(fixed_cost, ticket_price, capacity, tickets_sold=0):
    """Return break-even seats, projected maximum revenue/profit, and current result."""
    break_even = math.ceil(fixed_cost / ticket_price)
    max_revenue = capacity * ticket_price
    max_profit = max_revenue - fixed_cost
    current_revenue = tickets_sold * ticket_price
    current_profit = current_revenue - fixed_cost

    if break_even > capacity:
        risk = "HIGH"
    elif break_even > capacity * 0.75:
        risk = "MEDIUM"
    else:
        risk = "LOW"

    return {
        "break_even": break_even,
        "max_revenue": max_revenue,
        "max_profit": max_profit,
        "current_revenue": current_revenue,
        "current_profit": current_profit,
        "risk": risk
    }


def add_event():
    events = load_events()
    print("\n--- CREATE A CAMPUS EVENT ---")
    name = input("Event name: ").strip()
    while not name:
        print("Event name cannot be blank.")
        name = input("Event name: ").strip()
    venue = input("Venue: ").strip()
    while not venue:
        print("Venue cannot be blank.")
        venue = input("Venue: ").strip()
    date = get_valid_date()
    for e in events:
        if e["venue"].strip().casefold() == venue.casefold() and e["date"] == date:
            print(f"CONFLICT: {venue} is already booked on {date} for {e['name']}.")
            return

    capacity = get_positive_int("Maximum capacity: ")
    fixed_cost = get_nonnegative_float("Total fixed cost (Rs.): ", allow_zero=True)
    ticket_price = get_nonnegative_float("Ticket price (Rs.): ")
    event_id = next_event_id(events)

    finance = calculate_finances(fixed_cost, ticket_price, capacity)
    event = {
        "id": event_id, "name": name, "date": date, "venue": venue,
        "capacity": str(capacity), "fixed_cost": f"{fixed_cost:.2f}",
        "ticket_price": f"{ticket_price:.2f}", "tickets_sold": "0"
    }
    events.append(event)
    save_events(events)

    print("\nEVENT REGISTERED SUCCESSFULLY")
    print(f"Event ID: {event_id}")
    print(f"Break-even attendance: {finance['break_even']} tickets")
    print(f"Maximum possible revenue: Rs. {finance['max_revenue']:.2f}")
    print(f"Maximum possible profit/loss: Rs. {finance['max_profit']:.2f}")
    print(f"Financial risk: {finance['risk']}")
    if finance["risk"] == "HIGH":
        print("Suggestion: Reduce fixed costs or increase ticket price.")
    elif finance["risk"] == "MEDIUM":
        print("Suggestion: Plan marketing carefully or reduce costs.")
    else:
        print("Suggestion: The budget is financially more feasible.")


def book_tickets():
    events = load_events()
    available = [e for e in events if int(e["tickets_sold"]) < int(e["capacity"])]
    if not available:
        print("\nThere are currently no events with available seats.")
        return
    display_events(available)
    event_id = input("Enter the event ID to book: ").strip().upper()
    event = next((e for e in available if e["id"].upper() == event_id), None)
    if event is None:
        print("Event ID not found or event is full.")
        return

    student = input("Student name: ").strip()
    while not student:
        print("Name cannot be blank.")
        student = input("Student name: ").strip()
    quantity = get_positive_int("Number of tickets: ")
    remaining = int(event["capacity"]) - int(event["tickets_sold"])
    if quantity > remaining:
        print(f"Only {remaining} seat(s) are available. Booking not completed.")
        return

    amount = quantity * float(event["ticket_price"])
    event["tickets_sold"] = str(int(event["tickets_sold"]) + quantity)
    save_events(events)

    existing = []
    with open(BOOKINGS_FILE, "r", newline="", encoding="utf-8") as f:
        existing = list(csv.DictReader(f))
    booking_id = f"BKG{len(existing) + 1:04d}"
    append_booking({
        "booking_id": booking_id, "event_id": event["id"],
        "student_name": student, "quantity": str(quantity),
        "amount": f"{amount:.2f}"
    })
    print("\nBOOKING CONFIRMED")
    print(f"Receipt: {booking_id}")
    print(f"Event: {event['name']} ({event['id']})")
    print(f"Tickets: {quantity}")
    print(f"Total paid: Rs. {amount:.2f}")


def event_financial_report():
    events = load_events()
    if not events:
        print("\nNo event data available.")
        return
    display_events(events)
    event_id = input("Enter event ID for financial report: ").strip().upper()
    event = next((e for e in events if e["id"].upper() == event_id), None)
    if not event:
        print("Event not found.")
        return
    result = calculate_finances(
        float(event["fixed_cost"]), float(event["ticket_price"]),
        int(event["capacity"]), int(event["tickets_sold"])
    )
    print("\n--- FINANCIAL REPORT ---")
    print(f"Event: {event['name']}")
    print(f"Fixed cost: Rs. {float(event['fixed_cost']):.2f}")
    print(f"Tickets sold: {event['tickets_sold']} / {event['capacity']}")
    print(f"Ticket revenue so far: Rs. {result['current_revenue']:.2f}")
    print(f"Current profit/loss: Rs. {result['current_profit']:.2f}")
    print(f"Break-even target: {result['break_even']} tickets")
    print(f"Maximum possible revenue: Rs. {result['max_revenue']:.2f}")
    print(f"Maximum possible profit/loss: Rs. {result['max_profit']:.2f}")
    print(f"Risk category: {result['risk']}")


def admin_analytics():
    events = load_events()
    if not events:
        print("\nNo event data available for analytics.")
        return
    total_cost = sum(float(e["fixed_cost"]) for e in events)
    total_capacity = sum(int(e["capacity"]) for e in events)
    total_sold = sum(int(e["tickets_sold"]) for e in events)
    total_revenue = sum(int(e["tickets_sold"]) * float(e["ticket_price"]) for e in events)
    highest = max(events, key=lambda e: float(e["fixed_cost"]))
    print("\n========== CAMPUS ADMIN ANALYTICS ==========")
    print(f"Events registered: {len(events)}")
    print(f"Total planned fixed-cost allocation: Rs. {total_cost:.2f}")
    print(f"Total ticket revenue recorded: Rs. {total_revenue:.2f}")
    print(f"Total seats available: {total_capacity}")
    print(f"Tickets booked: {total_sold}")
    attendance = (total_sold / total_capacity * 100) if total_capacity else 0
    print(f"Booked-capacity ratio: {attendance:.1f}%")
    print(f"Highest-budget event: {highest['name']} (Rs. {float(highest['fixed_cost']):.2f})")
    print("============================================")


def main():
    ensure_files()
    while True:
        print("\n" + "=" * 48)
        print("       PLANORA: CAMPUS EVENT MANAGER")
        print("=" * 48)
        print("1. View all events")
        print("2. Create and register an event")
        print("3. Book event tickets (student mode)")
        print("4. View event financial report")
        print("5. View campus admin analytics")
        print("6. Exit")
        choice = input("Choose an option (1-6): ").strip()

        if choice == "1":
            display_events()
        elif choice == "2":
            add_event()
        elif choice == "3":
            book_tickets()
        elif choice == "4":
            event_financial_report()
        elif choice == "5":
            admin_analytics()
        elif choice == "6":
            print("Thank you for using Planora!")
            break
        else:
            print("Invalid option. Please choose a number from 1 to 6.")


if __name__ == "__main__":
    main()
