import sqlite3
import os

DB_NAME = "ridex.db"

def get_connection():
    """Establishes and returns a database connection."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # Enables column access by name
    return conn

def init_db():
    """Initializes the database schema with required tables and sample data."""
    conn = get_connection()
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        phone TEXT NOT NULL,
        role TEXT DEFAULT 'Customer',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Drivers table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS drivers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT UNIQUE NOT NULL,
        vehicle_type TEXT NOT NULL,
        vehicle_number TEXT UNIQUE NOT NULL,
        status TEXT DEFAULT 'Available'
    )
    """)

    # Bookings table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS bookings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        driver_id INTEGER,
        pickup_location TEXT NOT NULL,
        drop_location TEXT NOT NULL,
        fare REAL NOT NULL,
        status TEXT DEFAULT 'Pending',
        booking_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id),
        FOREIGN KEY (driver_id) REFERENCES drivers(id)
    )
    """)

    # Insert sample data if tables are empty
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        cursor.executemany("""
            INSERT INTO users (name, email, phone, role) VALUES (?, ?, ?, ?)
        """, [
            ("Rahul Sharma", "rahul@example.com", "9876543210", "Customer"),
            ("Priya Patel", "priya@example.com", "9876543211", "Customer"),
            ("Amit Kumar", "amit@example.com", "9876543212", "Admin")
        ])

    cursor.execute("SELECT COUNT(*) FROM drivers")
    if cursor.fetchone()[0] == 0:
        cursor.executemany("""
            INSERT INTO drivers (name, phone, vehicle_type, vehicle_number, status) VALUES (?, ?, ?, ?, ?)
        """, [
            ("Vijay Verma", "9123456780", "Sedan (Dzire)", "MH-12-AB-1234", "Available"),
            ("Suresh Shinde", "9123456781", "SUV (Ertiga)", "MH-12-CD-5678", "Available"),
            ("Ramesh Pawar", "9123456782", "Hatchback (WagonR)", "MH-12-EF-9012", "On Trip")
        ])

    cursor.execute("SELECT COUNT(*) FROM bookings")
    if cursor.fetchone()[0] == 0:
        cursor.executemany("""
            INSERT INTO bookings (user_id, driver_id, pickup_location, drop_location, fare, status) VALUES (?, ?, ?, ?, ?, ?)
        """, [
            (1, 1, "Shivajinagar, Pune", "Koregaon Park, Pune", 250.00, "Completed"),
            (2, 2, "Kothrud, Pune", "Viman Nagar, Pune", 450.00, "Confirmed")
        ])

    conn.commit()
    conn.close()
    print("Database Initialized Successfully!")

if __name__ == "__main__":
    init_db()
