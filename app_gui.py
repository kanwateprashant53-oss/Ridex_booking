import tkinter as tk
from tkinter import ttk, messagebox
import db_config
import sqlite3

class RidexApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Ridex - Taxi Booking Management System")
        self.root.geometry("900x600")
        self.root.configure(bg="#f4f6f9")

        # Apply Modern Styling
        self.style = ttk.Style()
        self.style.theme_use("clam")
        
        # Colors
        self.primary_color = "#1e293b" # Dark slate
        self.accent_color = "#2563eb"  # Royal blue
        self.bg_color = "#f4f6f9"

        self.style.configure("TNotebook", background=self.bg_color, borderwidth=0)
        self.style.configure("TNotebook.Tab", font=("Helvetica", 11, "bold"), padding=[15, 8], background="#e2e8f0")
        self.style.map("TNotebook.Tab", background=[("selected", self.accent_color)], foreground=[("selected", "#ffffff")])
        self.style.configure("Treeview.Heading", font=("Helvetica", 10, "bold"), background="#cbd5e1", foreground="#0f172a")
        self.style.configure("Treeview", font=("Helvetica", 10), rowheight=25)

        # Header Title Banner
        header = tk.Frame(self.root, bg=self.primary_color, height=60)
        header.pack(fill="x")
        title_label = tk.Label(header, text="🚖 RIDEX BOOKING MANAGEMENT SYSTEM", font=("Helvetica", 16, "bold"), fg="white", bg=self.primary_color)
        title_label.pack(pady=15)

        # Tabs Container
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=15, pady=15)

        # Tabs Definition
        self.tab_bookings = ttk.Frame(self.notebook)
        self.tab_drivers = ttk.Frame(self.notebook)
        self.tab_users = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_bookings, text="  Bookings Management  ")
        self.notebook.add(self.tab_drivers, text="  Driver Directory  ")
        self.notebook.add(self.tab_users, text="  Customer Database  ")

        # Setup Pages
        self.setup_bookings_tab()
        self.setup_drivers_tab()
        self.setup_users_tab()

    # --- BOOKINGS TAB ---
    def setup_bookings_tab(self):
        # Form Container (Left Side)
        form_frame = tk.LabelFrame(self.tab_bookings, text=" New Booking ", font=("Helvetica", 11, "bold"), bg="white", padx=10, pady=10)
        form_frame.pack(side="left", fill="y", padx=10, pady=10)

        tk.Label(form_frame, text="Select Customer:", bg="white", font=("Helvetica", 9, "bold")).grid(row=0, column=0, sticky="w", pady=5)
        self.cb_user = ttk.Combobox(form_frame, width=25, state="readonly")
        self.cb_user.grid(row=1, column=0, pady=5)

        tk.Label(form_frame, text="Pickup Location:", bg="white", font=("Helvetica", 9, "bold")).grid(row=2, column=0, sticky="w", pady=5)
        self.ent_pickup = ttk.Entry(form_frame, width=28)
        self.ent_pickup.grid(row=3, column=0, pady=5)

        tk.Label(form_frame, text="Drop Location:", bg="white", font=("Helvetica", 9, "bold")).grid(row=4, column=0, sticky="w", pady=5)
        self.ent_drop = ttk.Entry(form_frame, width=28)
        self.ent_drop.grid(row=5, column=0, pady=5)

        tk.Label(form_frame, text="Select Driver:", bg="white", font=("Helvetica", 9, "bold")).grid(row=6, column=0, sticky="w", pady=5)
        self.cb_driver = ttk.Combobox(form_frame, width=25, state="readonly")
        self.cb_driver.grid(row=7, column=0, pady=5)

        tk.Label(form_frame, text="Estimated Fare (₹):", bg="white", font=("Helvetica", 9, "bold")).grid(row=8, column=0, sticky="w", pady=5)
        self.ent_fare = ttk.Entry(form_frame, width=28)
        self.ent_fare.grid(row=9, column=0, pady=5)

        btn_create = tk.Button(form_frame, text="Create Booking", bg="#16a34a", fg="white", font=("Helvetica", 10, "bold"), command=self.add_booking, relief="flat", cursor="hand2")
        btn_create.grid(row=10, column=0, pady=15, sticky="ew")

        # Treeview Container (Right Side)
        tree_frame = tk.Frame(self.tab_bookings)
        tree_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        cols = ("ID", "Customer", "Pickup", "Drop", "Driver", "Fare (₹)", "Status")
        self.tree_bookings = ttk.Treeview(tree_frame, columns=cols, show="headings")
        for col in cols:
            self.tree_bookings.heading(col, text=col)
            self.tree_bookings.column(col, width=90, anchor="center")
        self.tree_bookings.column("Pickup", width=120)
        self.tree_bookings.column("Drop", width=120)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree_bookings.yview)
        self.tree_bookings.configure(yscroll=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.tree_bookings.pack(fill="both", expand=True)

        self.load_booking_dropdowns()
        self.load_bookings_data()

    def load_booking_dropdowns(self):
        conn = db_config.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT id, name FROM users WHERE role='Customer'")
        users = cursor.fetchall()
        self.user_map = {f"{u['name']} (ID: {u['id']})": u['id'] for u in users}
        self.cb_user['values'] = list(self.user_map.keys())

        cursor.execute("SELECT id, name, vehicle_type FROM drivers WHERE status='Available'")
        drivers = cursor.fetchall()
        self.driver_map = {f"{d['name']} ({d['vehicle_type']})": d['id'] for d in drivers}
        self.cb_driver['values'] = list(self.driver_map.keys())

        conn.close()

    def load_bookings_data(self):
        for item in self.tree_bookings.get_children():
            self.tree_bookings.delete(item)
        
        conn = db_config.get_connection()
        cursor = conn.cursor()
        query = """
            SELECT b.id, u.name as user_name, b.pickup_location, b.drop_location, 
                   IFNULL(d.name, 'Unassigned') as driver_name, b.fare, b.status
            FROM bookings b
            JOIN users u ON b.user_id = u.id
            LEFT JOIN drivers d ON b.driver_id = d.id
            ORDER BY b.id DESC
        """
        cursor.execute(query)
        for row in cursor.fetchall():
            self.tree_bookings.insert("", "end", values=(row['id'], row['user_name'], row['pickup_location'], row['drop_location'], row['driver_name'], f"₹{row['fare']}", row['status']))
        conn.close()

    def add_booking(self):
        user_str = self.cb_user.get()
        pickup = self.ent_pickup.get().strip()
        drop = self.ent_drop.get().strip()
        driver_str = self.cb_driver.get()
        fare = self.ent_fare.get().strip()

        if not user_str or not pickup or not drop or not fare:
            messagebox.showwarning("Input Error", "Please fill in all required fields!")
            return

        user_id = self.user_map[user_str]
        driver_id = self.driver_map.get(driver_str) if driver_str else None

        try:
            fare_val = float(fare)
            conn = db_config.get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO bookings (user_id, driver_id, pickup_location, drop_location, fare, status)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (user_id, driver_id, pickup, drop, fare_val, "Confirmed" if driver_id else "Pending"))
            
            if driver_id:
                cursor.execute("UPDATE drivers SET status='On Trip' WHERE id=?", (driver_id,))
            
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", "Booking created successfully!")
            
            self.ent_pickup.delete(0, tk.END)
            self.ent_drop.delete(0, tk.END)
            self.ent_fare.delete(0, tk.END)
            self.load_booking_dropdowns()
            self.load_bookings_data()
            self.load_drivers_data()
        except ValueError:
            messagebox.showerror("Error", "Fare must be a valid number!")

    # --- DRIVERS TAB ---
    def setup_drivers_tab(self):
        form_frame = tk.LabelFrame(self.tab_drivers, text=" Add New Driver ", font=("Helvetica", 11, "bold"), bg="white", padx=10, pady=10)
        form_frame.pack(side="left", fill="y", padx=10, pady=10)

        tk.Label(form_frame, text="Driver Name:", bg="white", font=("Helvetica", 9, "bold")).grid(row=0, column=0, sticky="w", pady=5)
        self.ent_dname = ttk.Entry(form_frame, width=28)
        self.ent_dname.grid(row=1, column=0, pady=5)

        tk.Label(form_frame, text="Phone Number:", bg="white", font=("Helvetica", 9, "bold")).grid(row=2, column=0, sticky="w", pady=5)
        self.ent_dphone = ttk.Entry(form_frame, width=28)
        self.ent_dphone.grid(row=3, column=0, pady=5)

        tk.Label(form_frame, text="Vehicle Type:", bg="white", font=("Helvetica", 9, "bold")).grid(row=4, column=0, sticky="w", pady=5)
        self.ent_vtype = ttk.Entry(form_frame, width=28)
        self.ent_vtype.grid(row=5, column=0, pady=5)

        tk.Label(form_frame, text="Vehicle Number:", bg="white", font=("Helvetica", 9, "bold")).grid(row=6, column=0, sticky="w", pady=5)
        self.ent_vnum = ttk.Entry(form_frame, width=28)
        self.ent_vnum.grid(row=7, column=0, pady=5)

        btn_add = tk.Button(form_frame, text="Add Driver", bg="#2563eb", fg="white", font=("Helvetica", 10, "bold"), command=self.add_driver, relief="flat", cursor="hand2")
        btn_add.grid(row=8, column=0, pady=15, sticky="ew")

        # Treeview Right Side
        tree_frame = tk.Frame(self.tab_drivers)
        tree_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        cols = ("ID", "Name", "Phone", "Vehicle Type", "Vehicle Number", "Status")
        self.tree_drivers = ttk.Treeview(tree_frame, columns=cols, show="headings")
        for col in cols:
            self.tree_drivers.heading(col, text=col)
            self.tree_drivers.column(col, width=100, anchor="center")

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree_drivers.yview)
        self.tree_drivers.configure(yscroll=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.tree_drivers.pack(fill="both", expand=True)

        self.load_drivers_data()

    def load_drivers_data(self):
        for item in self.tree_drivers.get_children():
            self.tree_drivers.delete(item)
        
        conn = db_config.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM drivers")
        for row in cursor.fetchall():
            self.tree_drivers.insert("", "end", values=(row['id'], row['name'], row['phone'], row['vehicle_type'], row['vehicle_number'], row['status']))
        conn.close()

    def add_driver(self):
        name = self.ent_dname.get().strip()
        phone = self.ent_dphone.get().strip()
        vtype = self.ent_vtype.get().strip()
        vnum = self.ent_vnum.get().strip()

        if not name or not phone or not vtype or not vnum:
            messagebox.showwarning("Input Error", "All driver details are required!")
            return

        try:
            conn = db_config.get_connection()
            cursor = conn.cursor()
            cursor.execute("INSERT INTO drivers (name, phone, vehicle_type, vehicle_number) VALUES (?, ?, ?, ?)", (name, phone, vtype, vnum))
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", "Driver registered successfully!")
            
            self.ent_dname.delete(0, tk.END)
            self.ent_dphone.delete(0, tk.END)
            self.ent_vtype.delete(0, tk.END)
            self.ent_vnum.delete(0, tk.END)
            self.load_drivers_data()
            self.load_booking_dropdowns()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Driver phone or vehicle number already registered!")

    # --- USERS TAB ---
    def setup_users_tab(self):
        form_frame = tk.LabelFrame(self.tab_users, text=" Add New Customer ", font=("Helvetica", 11, "bold"), bg="white", padx=10, pady=10)
        form_frame.pack(side="left", fill="y", padx=10, pady=10)

        tk.Label(form_frame, text="Full Name:", bg="white", font=("Helvetica", 9, "bold")).grid(row=0, column=0, sticky="w", pady=5)
        self.ent_uname = ttk.Entry(form_frame, width=28)
        self.ent_uname.grid(row=1, column=0, pady=5)

        tk.Label(form_frame, text="Email Address:", bg="white", font=("Helvetica", 9, "bold")).grid(row=2, column=0, sticky="w", pady=5)
        self.ent_uemail = ttk.Entry(form_frame, width=28)
        self.ent_uemail.grid(row=3, column=0, pady=5)

        tk.Label(form_frame, text="Phone Number:", bg="white", font=("Helvetica", 9, "bold")).grid(row=4, column=0, sticky="w", pady=5)
        self.ent_uphone = ttk.Entry(form_frame, width=28)
        self.ent_uphone.grid(row=5, column=0, pady=5)

        btn_add = tk.Button(form_frame, text="Register Customer", bg="#0284c7", fg="white", font=("Helvetica", 10, "bold"), command=self.add_user, relief="flat", cursor="hand2")
        btn_add.grid(row=6, column=0, pady=15, sticky="ew")

        # Treeview Right Side
        tree_frame = tk.Frame(self.tab_users)
        tree_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        cols = ("ID", "Name", "Email", "Phone", "Role", "Joined Date")
        self.tree_users = ttk.Treeview(tree_frame, columns=cols, show="headings")
        for col in cols:
            self.tree_users.heading(col, text=col)
            self.tree_users.column(col, width=100, anchor="center")

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree_users.yview)
        self.tree_users.configure(yscroll=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.tree_users.pack(fill="both", expand=True)

        self.load_users_data()

    def load_users_data(self):
        for item in self.tree_users.get_children():
            self.tree_users.delete(item)
        
        conn = db_config.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users")
        for row in cursor.fetchall():
            self.tree_users.insert("", "end", values=(row['id'], row['name'], row['email'], row['phone'], row['role'], row['created_at']))
        conn.close()

    def add_user(self):
        name = self.ent_uname.get().strip()
        email = self.ent_uemail.get().strip()
        phone = self.ent_uphone.get().strip()

        if not name or not email or not phone:
            messagebox.showwarning("Input Error", "All fields are required!")
            return

        try:
            conn = db_config.get_connection()
            cursor = conn.cursor()
            cursor.execute("INSERT INTO users (name, email, phone) VALUES (?, ?, ?)", (name, email, phone))
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", "Customer registered successfully!")
            
            self.ent_uname.delete(0, tk.END)
            self.ent_uemail.delete(0, tk.END)
            self.ent_uphone.delete(0, tk.END)
            self.load_users_data()
            self.load_booking_dropdowns()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Email address already registered!")

if __name__ == "__main__":
    db_config.init_db()
    root = tk.Tk()
    app = RidexApp(root)
    root.mainloop()
