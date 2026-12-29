import os
import db_config

def show_menu():
    print("\n==========================================")
    print("   🚖 RIDEX BOOKING MANAGEMENT SYSTEM   ")
    print("==========================================")
    print("1. View All Bookings")
    print("2. Create New Booking")
    print("3. View Available Drivers")
    print("4. Register New Customer")
    print("5. Launch Full GUI Desktop Application")
    print("6. Exit")
    print("==========================================")

def view_bookings():
    conn = db_config.get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT b.id, u.name, b.pickup_location, b.drop_location, b.fare, b.status 
        FROM bookings b JOIN users u ON b.user_id = u.id
    """)
    rows = cursor.fetchall()
    print("\n--- ALL BOOKINGS ---")
    for r in rows:
        print(f"ID: {r['id']} | Customer: {r['name']} | Pickup: {r['pickup_location']} -> Drop: {r['drop_location']} | Fare: ₹{r['fare']} | Status: {r['status']}")
    conn.close()

def main():
    db_config.init_db()
    while True:
        show_menu()
        choice = input("Enter option (1-6): ").strip()
        if choice == '1':
            view_bookings()
        elif choice == '2':
            print("Please run option 5 (GUI) or use GUI application for complete form entries.")
        elif choice == '3':
            conn = db_config.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM drivers WHERE status='Available'")
            for d in cursor.fetchall():
                print(f"Driver ID: {d['id']} | Name: {d['name']} | Vehicle: {d['vehicle_type']} ({d['vehicle_number']})")
            conn.close()
        elif choice == '4':
            print("To register users, launch GUI (Option 5) or app_gui.py")
        elif choice == '5':
            print("Launching Graphical Desktop UI...")
            os.system("python app_gui.py")
        elif choice == '6':
            print("Thank you for using Ridex system!")
            break
        else:
            print("Invalid Choice!")

if __name__ == "__main__":
    main()
