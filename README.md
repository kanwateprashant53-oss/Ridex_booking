# 🚖 Ridex - Booking Management System (Python & SQLite)

A modern, complete Python-based Booking Management System designed with SQLite database connectivity and a Tkinter graphical user interface (GUI).

---

## 📁 Project Structure

```
ridex_booking_system/
│
├── db_config.py      # Database initialization, SQLite connection, and table schemas
├── app_gui.py        # Modern Graphical Desktop Dashboard (GUI using Tkinter)
├── main.py           # CLI / Terminal starter menu script
└── README.md         # Documentation & Setup instructions
```

---

## 🛠️ Requirements & Setup

- **Python Version:** 3.8 or higher installed on system.
- Standard Python libraries used (No external pip packages needed for basic functionality):
  - `sqlite3`
  - `tkinter`
  - `os`

---

## 💻 How to Run in VS Code

1. Extract the downloaded `ridex_booking_system.zip`.
2. Open **VS Code**.
3. Go to **File > Open Folder...** and select `ridex_booking_system`.
4. Open the terminal in VS Code (`Ctrl + ~` or `Cmd + ~`).
5. Run the database setup & GUI application:
   ```bash
   python app_gui.py
   ```
   *Alternatively, run `python main.py` for terminal navigation.*

---

## 🐍 How to Run in PyCharm

1. Open **PyCharm**.
2. Click **Open** and select the `ridex_booking_system` folder.
3. Configure your Python Interpreter if prompted (Standard Python 3.x).
4. Right-click on `app_gui.py` and click **Run 'app_gui'**.

---

## 🗄️ Database Tables Schema

1. **`users`**: ID, Name, Email, Phone, Role, Created Date.
2. **`drivers`**: ID, Name, Phone, Vehicle Type, Vehicle Number, Status.
3. **`bookings`**: ID, User ID (FK), Driver ID (FK), Pickup Location, Drop Location, Fare, Status.

---
