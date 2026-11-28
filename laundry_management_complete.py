
# DEBUG MODE:
# True  = show debugging messages while the program runs.
# False = hide debugging messages.
DEBUG_MODE = True

from pathlib import Path

# Save the data file in the same folder as this Python program.
DATA_FILE = Path(__file__).resolve().parent / "laundry_data.txt"

# --- FEATURE 2: LOGIN/PASSWORD SYSTEM (Admin, Staff & Student Roles) ---
USERS = {
    "admin": {"password": "admin123", "role": "admin", "name": "Admin"},
    "staff1": {"password": "password123", "role": "staff", "name": "Staff Member"},
    "student1": {"password": "stu123", "role": "student", "name": "Rahul"}
}


# DEBUG FUNCTION
def debug(message):
    """Print debugging information only when DEBUG_MODE is True."""
    if DEBUG_MODE:
        print("[DEBUG]", message)


# LOGIN FUNCTION
def login():
    print("\n===== SYSTEM LOGIN =====")
    print("(Accounts available: admin, staff1, student1)")

    try:
        username = input("Enter Username: ").strip()
        password = input("Enter Password: ")

        # DEBUG 1: Check whether the username exists (password is never displayed).
        debug(f"Checking username: {username}")

        if username in USERS and USERS[username]["password"] == password:
            debug("Login validation successful.")
            print(
                f"Login successful! Welcome, {USERS[username]['name']} "
                f"({USERS[username]['role'].upper()})"
            )
            return username, USERS[username]["role"], USERS[username]["name"]

        debug("Login failed: username or password did not match.")
        print("Invalid username or password!")
        return None, None, None

    except (EOFError, KeyboardInterrupt):
        print("\nLogin cancelled.")
        return None, None, None


# LOAD RECORDS FROM FILE
def load_data():
    records = []
    debug(f"Attempting to load records from {DATA_FILE}")

    try:
        # 'with' automatically closes the file, even if an error occurs.
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                line = line.strip()

                if not line:
                    continue

                parts = line.split(",")

                try:
                    if len(parts) >= 6:
                        receipt = {
                            "no": parts[0],
                            "name": parts[1],
                            "date": parts[2],
                            "items": parts[3],
                            "priority": parts[4],
                            "status": ",".join(parts[5:])
                        }
                    elif len(parts) == 4:
                        # Backward compatibility with older records.
                        receipt = {
                            "no": parts[0],
                            "name": parts[1],
                            "date": parts[2],
                            "items": parts[3],
                            "priority": "Low",
                            "status": "Pending"
                        }
                    else:
                        debug(f"Skipping invalid record at line {line_number}.")
                        continue

                    records.append(receipt)

                except (IndexError, ValueError) as error:
                    print(f"Warning: Could not read line {line_number}: {error}")

        debug(f"Successfully loaded {len(records)} record(s).")

    except FileNotFoundError:
        # This is normal the first time the program is run.
        debug(f"{DATA_FILE} does not exist yet. Starting with an empty record list.")
    except PermissionError:
        print(f"Error: Permission denied while reading {DATA_FILE}.")
    except OSError as error:
        print(f"File error while loading records: {error}")

    return records


# SAVE RECORDS TO FILE
def save_data(records):
    debug(f"Attempting to save {len(records)} record(s).")

    try:
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            for record in records:
                line = (
                    f"{record['no']},{record['name']},{record['date']},"
                    f"{record['items']},{record.get('priority', 'Low')},"
                    f"{record.get('status', 'Pending')}\n"
                )
                file.write(line)

        debug("File write completed successfully.")
        print("Data saved successfully.")
        return True

    except PermissionError:
        print(f"Error: Permission denied. Cannot write to {DATA_FILE}.")
    except OSError as error:
        print(f"Error while saving data: {error}")

    return False


# FEATURE 4: CONFLICT DETECTION
def check_schedule_conflict(records, date):
    """Maximum two non-cancelled orders are allowed per date."""
    count = 0

    for record in records:
        if record["date"] == date and record.get("status", "Pending") != "Cancelled":
            count += 1

    debug(f"Found {count} active order(s) for date {date}.")
    return count >= 2


# FEATURE 3: PRIORITY ALGORITHM
def rank_orders(records):
    """Sort orders: High priority, then Medium, then Low."""
    priority_order = {"High": 1, "Medium": 2, "Low": 3}
    return sorted(
        records,
        key=lambda record: priority_order.get(record.get("priority", "Low"), 3)
    )


# ADD NEW RECEIPT
def add_receipt(records):
    print("\n--- ADD NEW RECEIPT ---")

    try:
        receipt_no = input("Enter Receipt Number: ").strip()
        customer_name = input("Enter Customer Name: ").strip()
        date = input("Enter Date (DD/MM/YYYY): ").strip()

        if not receipt_no or not customer_name or not date:
            print("Error: Receipt number, customer name and date cannot be empty.")
            debug("Receipt creation stopped because a required field was empty.")
            return

        # Prevent duplicate receipt numbers.
        if any(record["no"] == receipt_no for record in records):
            print("Error: This receipt number already exists.")
            debug(f"Duplicate receipt number detected: {receipt_no}")
            return

        if check_schedule_conflict(records, date):
            print(f"Conflict Detected: {date} is fully booked. Order denied.")
            return

        items = input("Enter Clothes/Items (e.g. Shirt, Pant): ").strip()
        if not items:
            print("Error: Please enter at least one item.")
            return

        print("Select Priority - 1. High (Urgent), 2. Medium, 3. Low")
        p_choice = input("Enter priority choice (1-3): ").strip()

        if p_choice == "1":
            priority = "High"
        elif p_choice == "2":
            priority = "Medium"
        elif p_choice == "3":
            priority = "Low"
        else:
            print("Invalid priority choice. Defaulting to Low.")
            debug(f"Invalid priority input: {p_choice!r}")
            priority = "Low"

        new_record = {
            "no": receipt_no,
            "name": customer_name,
            "date": date,
            "items": items,
            "priority": priority,
            "status": "Pending"
        }

        debug(f"New receipt prepared: {new_record}")
        records.append(new_record)

        if save_data(records):
            print("Receipt saved successfully with Priority:", priority)
        else:
            # Roll back the in-memory addition if the file could not be saved.
            records.pop()
            print("Receipt was not added because saving failed.")

    except (EOFError, KeyboardInterrupt):
        print("\nReceipt creation cancelled.")
    except (ValueError, TypeError) as error:
        print(f"Input error while creating receipt: {error}")
        debug(f"add_receipt exception: {error}")


# VIEW ALL RECEIPTS
def view_receipts(records):
    print("\n--- ALL LAUNDRY RECEIPTS ---")

    if not records:
        print("No records found.")
        debug("view_receipts called with an empty record list.")
        return

    for record in records:
        print("Receipt No:", record["no"])
        print("Customer  :", record["name"])
        print("Date      :", record["date"])
        print("Items     :", record["items"])
        print("Priority  :", record.get("priority", "Low"))
        print("Status    :", record.get("status", "Pending"))
        print("-" * 25)


# SEARCH RECEIPT
def search_receipt(records):
    print("\n--- SEARCH RECEIPT ---")

    try:
        search_no = input("Enter Receipt Number to search: ").strip()

        for record in records:
            if record["no"] == search_no:
                print("\nReceipt Found!")
                print("Receipt No:", record["no"])
                print("Customer  :", record["name"])
                print("Date      :", record["date"])
                print("Items     :", record["items"])
                print("Priority  :", record.get("priority", "Low"))
                print("Status    :", record.get("status", "Pending"))
                return

        print("Receipt not found.")
        debug(f"No receipt matched number {search_no}.")

    except (EOFError, KeyboardInterrupt):
        print("\nSearch cancelled.")


# FEATURE 1: ORDER MANAGEMENT
def manage_orders(records):
    print("\n--- ORDER MANAGEMENT ---")
    print("1. View All Orders (Ranked by Priority)")
    print("2. Update Order Status")
    print("3. Delete Order")

    try:
        choice = input("Choose an option (1-3): ").strip()

        if choice == "1":
            ranked = rank_orders(records)
            print("\n--- RANKED LAUNDRY ORDERS ---")

            if not ranked:
                print("No records found.")
                return

            for record in ranked:
                print(
                    f"Receipt No: {record['no']} | Customer: {record['name']} | "
                    f"Date: {record['date']} | "
                    f"Priority: [{record.get('priority', 'Low')}] | "
                    f"Status: {record.get('status', 'Pending')}"
                )
                print(f"Items: {record['items']}")
                print("-" * 35)

        elif choice == "2":
            search_no = input("Enter Receipt Number to update status: ").strip()

            for record in records:
                if record["no"] == search_no:
                    print(f"Current Status: {record.get('status', 'Pending')}")
                    print("Allowed: Pending / In Progress / Completed / Cancelled")
                    new_status = input("Enter new status: ").strip().title()

                    allowed_statuses = {
                        "Pending", "In Progress", "Completed", "Cancelled"
                    }

                    if new_status not in allowed_statuses:
                        print("Invalid status. Status was not changed.")
                        debug(f"Invalid status input: {new_status!r}")
                        return

                    old_status = record.get("status", "Pending")
                    record["status"] = new_status

                    if save_data(records):
                        print("Order status updated successfully!")
                    else:
                        record["status"] = old_status
                        print("Could not save update. Old status restored.")
                    return

            print("Receipt not found.")

        elif choice == "3":
            search_no = input("Enter Receipt Number to delete: ").strip()
            original_records = records[:]
            records[:] = [record for record in records if record["no"] != search_no]

            if len(records) < len(original_records):
                if save_data(records):
                    print("Order deleted successfully!")
                else:
                    records[:] = original_records
                    print("Could not save deletion. Order restored.")
            else:
                print("Receipt not found.")

        else:
            print("Invalid option!")

    except (EOFError, KeyboardInterrupt):
        print("\nOrder management cancelled.")
    except (ValueError, TypeError) as error:
        print(f"Order management error: {error}")
        debug(f"manage_orders exception: {error}")


# STUDENT FEATURE: TRACK OWN ORDERS
def track_student_orders(records, student_name):
    print(f"\n--- TRACK ORDERS FOR: {student_name} ---")
    found = False

    for record in records:
        if record["name"].strip().lower() == student_name.strip().lower():
            print(
                f"Receipt No: {record['no']} | Date: {record['date']} | "
                f"Status: {record.get('status', 'Pending')} | "
                f"Priority: {record.get('priority', 'Low')}"
            )
            print(f"Items: {record['items']}")
            print("-" * 30)
            found = True

    if not found:
        print("No laundry orders found under your name.")
        debug(f"No orders found for student {student_name}.")


# FEATURE 5: DATA ANALYSIS
def weekly_data_analysis(records):
    print("\n--- WEEKLY DATA ANALYSIS ---")

    if not records:
        print("No data available for analysis.")
        return

    total_orders = len(records)
    high_priority_count = sum(
        1 for record in records if record.get("priority") == "High"
    )
    completed_count = sum(
        1 for record in records if record.get("status") == "Completed"
    )
    pending_count = sum(
        1 for record in records if record.get("status") == "Pending"
    )

    print(f"Total Orders Recorded: {total_orders}")
    print(f"High Priority (Urgent) Orders: {high_priority_count}")
    print(f"Completed Orders: {completed_count}")
    print(f"Pending Orders: {pending_count}")
    print("Analysis complete.")


# MAIN MENU LOOP
def main():
    print("PROGRAM STARTED")
    debug("Application started.")

    records = load_data()
    current_user, role, name = None, None, None

    try:
        while not current_user:
            current_user, role, name = login()

        while True:
            print(
                f"\n===== LAUNDRY MANAGEMENT SYSTEM "
                f"(Logged in as: {current_user} [{role.upper()}]) ====="
            )

            if role == "student":
                print("1. Track My Orders")
                print("2. Search Receipt")
                print("3. Exit")
                choice = input("Enter your choice (1-3): ").strip()

                if choice == "1":
                    track_student_orders(records, name)
                elif choice == "2":
                    search_receipt(records)
                elif choice == "3":
                    print("Exiting program. Thank you!")
                    break
                else:
                    print("Invalid choice! Please enter a valid option.")
                    debug(f"Invalid student menu choice: {choice!r}")

            else:
                print("1. Add New Receipt")
                print("2. View All Receipts")
                print("3. Search Receipt")
                print("4. Order Management (Rank/Update/Delete)")

                if role == "admin":
                    print("5. Weekly Data Analysis [ADMIN ONLY]")
                    print("6. Exit")
                    choice = input("Enter your choice (1-6): ").strip()
                else:
                    print("5. Exit")
                    choice = input("Enter your choice (1-5): ").strip()

                if choice == "1":
                    add_receipt(records)
                elif choice == "2":
                    view_receipts(records)
                elif choice == "3":
                    search_receipt(records)
                elif choice == "4":
                    manage_orders(records)
                elif choice == "5" and role == "admin":
                    weekly_data_analysis(records)
                elif (choice == "5" and role != "admin") or (
                    choice == "6" and role == "admin"
                ):
                    print("Exiting program. Thank you!")
                    break
                else:
                    print("Invalid choice! Please enter a valid option.")
                    debug(f"Invalid staff/admin menu choice: {choice!r}")

    except (EOFError, KeyboardInterrupt):
        print("\nProgram interrupted by user.")
    except Exception as error:
        # Final safety net: unexpected errors are reported instead of crashing silently.
        print(f"Unexpected program error: {error}")
        debug(f"Unexpected exception type: {type(error).__name__}")
    finally:
        debug("Application closed.")


if __name__ == "__main__":
    main()
