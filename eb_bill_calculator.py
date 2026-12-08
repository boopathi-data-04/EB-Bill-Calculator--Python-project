# ============================================================
# EB BILL CALCULATOR - PROJECT 09
# Python Basics | Energy Domain
# ============================================================

CONSUMERS_FILE = "consumers.txt"
BILLS_FILE = "bills.txt"


# ------------------------------------------------------------
# TARIFF DETAILS
# ------------------------------------------------------------

DOMESTIC = [
    (100, 0.00),
    (200, 2.50),
    (400, 4.50),
    (600, 6.00),
    (float("inf"), 8.00)
]

COMMERCIAL = [
    (100, 6.00),
    (float("inf"), 9.00)
]

FIXED_CHARGE = {
    "Domestic": 50.00,
    "Commercial": 200.00
}


# ------------------------------------------------------------
# FILE FUNCTIONS
# ------------------------------------------------------------

def load_consumers():
    """Read consumer details from consumers.txt."""
    consumers = {}

    try:
        with open(CONSUMERS_FILE, "r") as file:
            for line in file:
                line = line.strip()

                if not line:
                    continue

                parts = line.split("|")

                if len(parts) != 4:
                    continue

                cno, name, ctype, reading = parts

                consumers[cno] = {
                    "name": name,
                    "type": ctype,
                    "last_reading": int(reading)
                }

    except FileNotFoundError:
        print("Error: consumers.txt not found.")

    return consumers


def load_bills():
    """Read previous bill history from bills.txt."""
    bills = []

    try:
        with open(BILLS_FILE, "r") as file:
            for line in file:
                line = line.strip()

                if not line:
                    continue

                # Skip header
                if line.lower().startswith("consumer_no"):
                    continue

                parts = line.split(",")

                if len(parts) != 6:
                    continue

                cno, month, previous, current, units, amount = parts

                bills.append({
                    "consumer": cno,
                    "month": month,
                    "previous": int(previous),
                    "current": int(current),
                    "units": int(units),
                    "amount": float(amount)
                })

    except FileNotFoundError:
        # Create the file if it does not exist.
        with open(BILLS_FILE, "w") as file:
            file.write(
                "consumer_no,month,previous,current,units,amount\n"
            )

    return bills


def save_bill(cno, month, previous, current, units, amount):
    """Append one bill to bills.txt."""
    with open(BILLS_FILE, "a") as file:
        file.write(
            f"{cno},{month},{previous},{current},"
            f"{units},{amount:.2f}\n"
        )


def save_consumers(consumers):
    """Save updated meter readings to consumers.txt."""
    with open(CONSUMERS_FILE, "w") as file:
        for cno, data in consumers.items():
            file.write(
                f"{cno}|{data['name']}|{data['type']}|"
                f"{data['last_reading']}\n"
            )


# ------------------------------------------------------------
# VALIDATION FUNCTIONS
# ------------------------------------------------------------

def valid_month(month):
    """Check month format MM-YYYY."""
    parts = month.split("-")

    if len(parts) != 2:
        return False

    mm, yyyy = parts

    if not (mm.isdigit() and yyyy.isdigit()):
        return False

    month_number = int(mm)

    return 1 <= month_number <= 12 and len(yyyy) == 4


def month_already_billed(cno, month, bills):
    """Check whether consumer was already billed for the month."""
    for bill in bills:
        if bill["consumer"] == cno and bill["month"] == month:
            return True

    return False


def read_reading(last_reading):
    """
    Keep asking until the current meter reading is:
    - a whole number
    - not less than the last reading
    """
    while True:
        value = input("Current reading : ")

        try:
            reading = int(value)

            if reading < last_reading:
                print(
                    f"Current reading cannot be less than "
                    f"last reading ({last_reading})."
                )
                continue

            return reading

        except ValueError:
            print("Invalid reading. Enter a whole number.")


# ------------------------------------------------------------
# BILL CALCULATION
# ------------------------------------------------------------

def slab_breakdown(units, tariff):
    """
    Generator that yields:
    lower limit, upper limit, units in slab,
    rate and amount.
    """
    lower = 0

    for upper, rate in tariff:

        if units <= lower:
            break

        slab_units = min(units, upper) - lower

        if slab_units > 0:
            amount = slab_units * rate

            yield lower + 1, upper, slab_units, rate, amount

        lower = upper


def calculate_bill(units, ctype):
    """
    Calculate slab-wise energy charge,
    fixed charge and total bill.
    """

    # Special domestic rule:
    # 100 units or less = completely free,
    # including fixed charge.
    if ctype == "Domestic" and units <= 100:
        return [], 0.00, 0.00, 0.00

    if ctype == "Domestic":
        tariff = DOMESTIC
    else:
        tariff = COMMERCIAL

    breakdown = list(slab_breakdown(units, tariff))

    energy_charge = sum(row[4] for row in breakdown)

    fixed_charge = FIXED_CHARGE[ctype]

    total = round(energy_charge + fixed_charge, 2)

    return breakdown, energy_charge, fixed_charge, total


# ------------------------------------------------------------
# PRINT BILL
# ------------------------------------------------------------

def print_bill(cno, consumer, month, previous,
               current, units, breakdown,
               energy_charge, fixed_charge, total):

    print()
    print("=" * 55)
    print("              ELECTRICITY BILL")
    print("=" * 55)

    print(
        f"Consumer : {consumer['name']} "
        f"({cno}) | {consumer['type']}"
    )

    print(f"Month    : {month}")
    print(f"Readings : {previous} -> {current} | Units: {units}")

    print("-" * 55)
    print(f"{'Slab':<15}{'Units':>8}{'Rate':>10}{'Amount':>12}")
    print("-" * 55)

    for lower, upper, slab_units, rate, amount in breakdown:

        if upper == float("inf"):
            slab_name = f"Above {lower}"
        else:
            slab_name = f"{lower}-{upper}"

        print(
            f"{slab_name:<15}"
            f"{slab_units:>8}"
            f"{rate:>10.2f}"
            f"{amount:>12.2f}"
        )

    print("-" * 55)
    print(f"{'Energy charge':<35}{energy_charge:>12.2f}")
    print(f"{'Fixed charge':<35}{fixed_charge:>12.2f}")
    print(f"{'TOTAL BILL':<35}Rs. {total:>8.2f}")
    print("=" * 55)


# ------------------------------------------------------------
# OPTION 1 - VIEW CONSUMERS
# ------------------------------------------------------------

def view_consumers(consumers):

    print()
    print("-" * 65)
    print(
        f"{'Consumer no.':<15}"
        f"{'Name':<22}"
        f"{'Type':<15}"
        f"{'Last reading':>13}"
    )
    print("-" * 65)

    for cno, data in consumers.items():
        print(
            f"{cno:<15}"
            f"{data['name']:<22}"
            f"{data['type']:<15}"
            f"{data['last_reading']:>13}"
        )

    print("-" * 65)


# ------------------------------------------------------------
# OPTION 2 - GENERATE BILL
# ------------------------------------------------------------

def generate_bill(consumers, bills):

    cno = input("Consumer number : ").strip()

    if cno not in consumers:
        print("Unknown consumer number.")
        return

    consumer = consumers[cno]

    while True:
        month = input("Month (mm-yyyy) : ").strip()

        if not valid_month(month):
            print("Invalid month. Use MM-YYYY.")
            continue

        if month_already_billed(cno, month, bills):
            print("This consumer is already billed for this month.")
            return

        break

    previous = consumer["last_reading"]

    print(f"Last reading : {previous}")

    current = read_reading(previous)

    units = current - previous

    breakdown, energy_charge, fixed_charge, total = calculate_bill(
        units,
        consumer["type"]
    )

    print_bill(
        cno,
        consumer,
        month,
        previous,
        current,
        units,
        breakdown,
        energy_charge,
        fixed_charge,
        total
    )

    save_bill(
        cno,
        month,
        previous,
        current,
        units,
        total
    )

    consumer["last_reading"] = current

    save_consumers(consumers)

    bills.append({
        "consumer": cno,
        "month": month,
        "previous": previous,
        "current": current,
        "units": units,
        "amount": total
    })

    print("\nBill saved successfully.")


# ------------------------------------------------------------
# OPTION 3 - QUICK CALCULATOR
# ------------------------------------------------------------

def quick_calculator():

    while True:
        try:
            units = int(input("Units : "))

            if units < 0:
                print("Units cannot be negative.")
                continue

            break

        except ValueError:
            print("Enter a valid whole number.")

    while True:
        ctype = input("Consumer type (Domestic/Commercial): ").strip()

        if ctype in ("Domestic", "Commercial"):
            break

        print("Invalid consumer type.")

    breakdown, energy_charge, fixed_charge, total = calculate_bill(
        units,
        ctype
    )

    print()
    print("QUICK BILL CALCULATION")
    print("-" * 55)

    print(f"{'Slab':<15}{'Units':>8}{'Rate':>10}{'Amount':>12}")
    print("-" * 55)

    for lower, upper, slab_units, rate, amount in breakdown:

        if upper == float("inf"):
            slab_name = f"Above {lower}"
        else:
            slab_name = f"{lower}-{upper}"

        print(
            f"{slab_name:<15}"
            f"{slab_units:>8}"
            f"{rate:>10.2f}"
            f"{amount:>12.2f}"
        )

    print("-" * 55)
    print(f"Energy charge : Rs. {energy_charge:.2f}")
    print(f"Fixed charge  : Rs. {fixed_charge:.2f}")
    print(f"Total bill    : Rs. {total:.2f}")


# ------------------------------------------------------------
# OPTION 4 - BILL HISTORY
# ------------------------------------------------------------

def bill_history(consumers, bills):

    cno = input("Consumer number : ").strip()

    if cno not in consumers:
        print("Unknown consumer number.")
        return

    history = [
        bill for bill in bills
        if bill["consumer"] == cno
    ]

    if not history:
        print("No bill history found.")
        return

    print()
    print(f"Bill History - {consumers[cno]['name']}")
    print("-" * 55)

    print(
        f"{'Month':<12}"
        f"{'Units':>10}"
        f"{'Amount':>15}"
    )

    print("-" * 55)

    for bill in history:
        print(
            f"{bill['month']:<12}"
            f"{bill['units']:>10}"
            f"Rs. {bill['amount']:>10.2f}"
        )

    print("-" * 55)


# ------------------------------------------------------------
# OPTION 5 - USAGE ANALYSIS
# ------------------------------------------------------------

def usage_analysis(consumers, bills):

    cno = input("Consumer number : ").strip()

    if cno not in consumers:
        print("Unknown consumer number.")
        return

    history = [
        bill for bill in bills
        if bill["consumer"] == cno
    ]

    if not history:
        print("No bill history found.")
        return

    print()
    print("Usage analysis")
    print("-" * 50)

    print(
        f"{'Month':<12}"
        f"{'Units':>10}"
        f"{'Amount':>15}"
    )

    for bill in history:
        print(
            f"{bill['month']:<12}"
            f"{bill['units']:>10}"
            f"Rs. {bill['amount']:>10.2f}"
        )

    units_list = [bill["units"] for bill in history]

    average_usage = sum(units_list) / len(units_list)

    highest = max(history, key=lambda b: b["units"])
    lowest = min(history, key=lambda b: b["units"])

    print()
    print(f"Average usage : {average_usage:.2f} units")
    print(
        f"Highest month : {highest['month']} "
        f"({highest['units']} units)"
    )
    print(
        f"Lowest month  : {lowest['month']} "
        f"({lowest['units']} units)"
    )

    if len(history) >= 2:
        previous = history[-2]["units"]
        current = history[-1]["units"]

        if previous == 0:
            print("Change vs last : Cannot calculate")
        else:
            change = ((current - previous) / previous) * 100

            print(
                f"Change vs last : {change:.1f}%"
            )

    if units_list[-1] > 400:
        print("Saving tip: Try to reduce usage below 400 units.")


# ------------------------------------------------------------
# OPTION 6 - MONTHLY REPORT
# ------------------------------------------------------------

def monthly_report(consumers, bills):

    month = input("Month (mm-yyyy) : ").strip()

    if not valid_month(month):
        print("Invalid month. Use MM-YYYY.")
        return

    monthly_bills = [
        bill for bill in bills
        if bill["month"] == month
    ]

    if not monthly_bills:
        print("No bills found for this month.")
        return

    total_units = sum(
        bill["units"] for bill in monthly_bills
    )

    total_amount = sum(
        bill["amount"] for bill in monthly_bills
    )

    top_bill = max(
        monthly_bills,
        key=lambda b: b["amount"]
    )

    top_consumer = consumers.get(
        top_bill["consumer"],
        {"name": top_bill["consumer"]}
    )

    print()
    print("=" * 55)
    print(f"MONTHLY REPORT - {month}")
    print("=" * 55)

    print(f"Number of bills : {len(monthly_bills)}")
    print(f"Total units     : {total_units}")
    print(f"Total amount    : Rs. {total_amount:.2f}")

    print(
        f"Top consumer    : {top_consumer['name']} "
        f"({top_bill['units']} units)"
    )

    print("=" * 55)


# ------------------------------------------------------------
# MAIN MENU
# ------------------------------------------------------------

def main():

    consumers = load_consumers()
    bills = load_bills()

    while True:

        print()
        print("=" * 55)
        print("              EB BILL CALCULATOR")
        print("=" * 55)

        print("1. View consumers")
        print("2. Generate bill")
        print("3. Quick calculator")
        print("4. Bill history")
        print("5. Usage analysis")
        print("6. Monthly report")
        print("7. Exit")

        print("=" * 55)

        choice = input("Enter your choice : ").strip()

        if choice == "1":
            view_consumers(consumers)

        elif choice == "2":
            generate_bill(consumers, bills)

        elif choice == "3":
            quick_calculator()

        elif choice == "4":
            bill_history(consumers, bills)

        elif choice == "5":
            usage_analysis(consumers, bills)

        elif choice == "6":
            monthly_report(consumers, bills)

        elif choice == "7":
            save_consumers(consumers)
            print("Data saved. Thank you for using EB Bill Calculator!")
            break

        else:
            print("Invalid choice. Please select a number from 1 to 7.")


# ------------------------------------------------------------
# PROGRAM START
# ------------------------------------------------------------

if __name__ == "__main__":
    main()