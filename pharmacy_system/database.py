import sqlite3
import os

DB_NAME = "inventory.db"

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def initialize_db():
    conn = get_connection()
    cursor = conn.cursor()

    # Users Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            full_name TEXT,
            role TEXT DEFAULT 'user'
        )
    ''')

    # Pharmacy Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pharmacies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            district TEXT,
            city TEXT,
            town TEXT
        )
    ''')

    # Products Catalog (For management screen)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            barcode TEXT UNIQUE NOT NULL,
            serial_no TEXT,
            expiration_date TEXT,
            batch_no TEXT
        )
    ''')

    # Inventory Sessions (Headers for counting sessions)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS inventory_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pharmacy_id INTEGER,
            user_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(pharmacy_id) REFERENCES pharmacies(id),
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')

    # Inventory Items (The actual counted items)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS inventory_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER,
            product_name TEXT,
            barcode TEXT,
            serial_no TEXT,
            batch_no TEXT,
            full_qr_text TEXT,
            quantity INTEGER DEFAULT 1,
            FOREIGN KEY(session_id) REFERENCES inventory_sessions(id)
        )
    ''')

    # Seed Admin User
    cursor.execute("SELECT * FROM users WHERE username = 'admin'")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO users (username, password, full_name, role) VALUES (?, ?, ?, ?)",
                       ('admin', '1234', 'System Administrator', 'admin'))
        print("Admin user created.")

    conn.commit()
    conn.close()
    print("Database initialized.")

if __name__ == "__main__":
    initialize_db()
