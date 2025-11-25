import sqlite3
from datetime import datetime, timedelta

conn = sqlite3.connect(':memory:')
cursor = conn.cursor()

cursor.execute('''CREATE TABLE vehicles (
                    vehicle_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    owner_name TEXT NOT NULL,
                    vehicle_number TEXT UNIQUE NOT NULL,
                    vehicle_model TEXT NOT NULL
                 )''')

cursor.execute('''CREATE TABLE service_records (
                    service_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    vehicle_number TEXT NOT NULL,
                    service_date TEXT NOT NULL,
                    service_type TEXT NOT NULL,
                    cost REAL NOT NULL,
                    next_service_date TEXT NOT NULL,
                    FOREIGN KEY(vehicle_number) REFERENCES vehicles(vehicle_number)
                 )''')
conn.commit()


def add_vehicle():
    owner = input("Enter owner name: ").strip()
    number = input("Enter vehicle number: ").strip().upper()
    model = input("Enter vehicle model: ").strip()
    try:
        cursor.execute(
            "INSERT INTO vehicles (owner_name, vehicle_number, vehicle_model) VALUES (?, ?, ?)",
            (owner, number, model)
        )
        conn.commit()
        print("✅ Vehicle added successfully!")
    except sqlite3.IntegrityError:
        print("⚠ Vehicle number already exists!")


def add_service_record():
    number = input("Enter vehicle number: ").strip().upper()
    cursor.execute("SELECT * FROM vehicles WHERE vehicle_number=?", (number,))
    if not cursor.fetchone():
        print("⚠ Vehicle not found! Please add vehicle first.")
        return

    service_date = input("Enter service date (YYYY-MM-DD): ").strip()
    service_type = input("Enter service type: ").strip()
    try:
        cost = float(input("Enter cost: ").strip())
    except ValueError:
        print("⚠ Invalid cost! Please enter a number.")
        return

    next_service = (datetime.strptime(service_date, "%Y-%m-%d") + timedelta(days=180)).strftime("%Y-%m-%d")

    cursor.execute('''INSERT INTO service_records 
                      (vehicle_number, service_date, service_type, cost, next_service_date) 
                      VALUES (?, ?, ?, ?, ?)''',
                   (number, service_date, service_type, cost, next_service))
    conn.commit()
    print("✅ Service record added successfully!")


def view_service_history():
    number = input("Enter vehicle number: ").strip().upper()
    cursor.execute("SELECT * FROM service_records WHERE vehicle_number=?", (number,))
    records = cursor.fetchall()
    if records:
        print(f"\n--- Service history for vehicle {number} ---")
        for r in records:
            print(f"Service Date: {r[2]}, Type: {r[3]}, Cost: {r[4]}, Next Service: {r[5]}")
    else:
        print("⚠ No records found.")


def upcoming_services():
    today = datetime.today().strftime("%Y-%m-%d")
    cursor.execute('''
        SELECT v.owner_name, s.vehicle_number, s.next_service_date 
        FROM service_records s 
        JOIN vehicles v ON v.vehicle_number = s.vehicle_number
        WHERE s.next_service_date >= ?
        ORDER BY s.next_service_date ASC
    ''', (today,))
    records = cursor.fetchall()
    if records:
        print("\n--- Vehicles with upcoming services ---")
        for r in records:
            print(f"Owner: {r[0]}, Vehicle: {r[1]}, Next Service: {r[2]}")
    else:
        print("No upcoming services.")


def main_menu():
    while True:
        print("\n--- Vehicle Service Record System ---")
        print("1. Add Vehicle")
        print("2. Add Service Record")
        print("3. View Service History")
        print("4. Upcoming Services")
        print("5. Exit")
        choice = input("Enter choice: ").strip()
        if choice == '1':
            add_vehicle()
        elif choice == '2':
            add_service_record()
        elif choice == '3':
            view_service_history()
        elif choice == '4':
            upcoming_services()
        elif choice == '5':
            print("Exiting system. Goodbye!")
            break
        else:
            print("⚠ Invalid choice! Try again.")


if __name__ == "__main__":
    main_menu()
    conn.close()
