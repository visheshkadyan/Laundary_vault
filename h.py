# ==========================================
# SIMPLE LAUNDRY MANAGEMENT SYSTEM
# ==========================================

# Function to load records from file
print("PROGRAM STARTED")
def load_data():
    records = []
    try:
        file = open("laundry_data.txt", "r")
        for line in file:
            line = line.strip()
            if line != "":
                parts = line.split(",")
                if len(parts) >= 4:
                    receipt = {
                        "no": parts[0],
                        "name": parts[1],
                        "date": parts[2],
                        "items": parts[3]
                    }
                    records.append(receipt)
        file.close()
    except FileNotFoundError:
        pass
    return records


# Function to save records to file
def save_data(records):
    file = open("laundry_data.txt", "w")
    for r in records:
        line = r["no"] + "," + r["name"] + "," + r["date"] + "," + r["items"] + "\n"
        file.write(line)
    file.close()


# Function to add a new receipt
def add_receipt(records):
    print("\n--- ADD NEW RECEIPT ---")
    receipt_no = input("Enter Receipt Number: ")
    customer_name = input("Enter Customer Name: ")
    date = input("Enter Date (DD/MM/YYYY): ")
    items = input("Enter Clothes/Items (e.g. Shirt, Pant): ")

    new_record = {
        "no": receipt_no,
        "name": customer_name,
        "date": date,
        "items": items
    }

    records.append(new_record)
    save_data(records)
    print("Receipt saved successfully!")


# Function to view all receipts
def view_receipts(records):
    print("\n--- ALL LAUNDRY RECEIPTS ---")
    if len(records) == 0:
        print("No records found.")
        return

    for r in records:
        print("Receipt No:", r["no"])
        print("Customer  :", r["name"])
        print("Date      :", r["date"])
        print("Items     :", r["items"])
        print("-" * 25)


# Function to search a receipt
def search_receipt(records):
    print("\n--- SEARCH RECEIPT ---")
    search_no = input("Enter Receipt Number to search: ")
    found = False

    for r in records:
        if r["no"] == search_no:
            print("\nReceipt Found!")
            print("Receipt No:", r["no"])
            print("Customer  :", r["name"])
            print("Date      :", r["date"])
            print("Items     :", r["items"])
            found = True
            break

    if not found:
        print("Receipt not found.")


# Main Menu Loop
def main():
    records = load_data()

    while True:
        print("\n===== LAUNDRY MANAGEMENT SYSTEM =====")
        print("1. Add New Receipt")
        print("2. View All Receipts")
        print("3. Search Receipt")
        print("4. Exit")

        choice = input("Enter your choice (1-4): ")

        if choice == "1":
            add_receipt(records)
        elif choice == "2":
            view_receipts(records)
        elif choice == "3":
            search_receipt(records)
        elif choice == "4":
            print("Exiting program. Thank you!")
            break
        else:
            print("Invalid choice! Please enter numbers from 1 to 4.")


main()