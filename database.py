import sqlite3
import json
from datetime import datetime, date, timedelta
import hashlib
import os
from tkinter import messagebox

def hash_pass(p):
    return hashlib.sha256(p.encode()).hexdigest()

class Database:
    def __init__(self, db_name="lakshiya_enterprices.db"):
        self.db_name = db_name
        self.connected = False
        try:
            self.conn = sqlite3.connect(self.db_name, check_same_thread=False, timeout=10)
            self.conn.row_factory = sqlite3.Row
            self.cursor = self.conn.cursor()
            self.connected = True
            # 1. Create table structures (no seed data yet)
            self.create_table_structures()
            # 2. Patch schema first — add any missing columns to existing tables
            self.patch_database()
            # 3. NOW seed data (all columns guaranteed to exist)
            self.seed_default_data()
        except Exception:
            pass

    def create_table_structures(self):
        """Create all tables if they don't exist (structure only, no data)."""
        # Users
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS Users (
                Username TEXT PRIMARY KEY,
                Password TEXT,
                Role TEXT
            )
        """)
        # Inventory
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS Inventory (
                PID INTEGER PRIMARY KEY AUTOINCREMENT,
                Name TEXT,
                Volume TEXT,
                Category TEXT,
                MRP REAL,
                Cost REAL,
                Price REAL,
                OpeningStock INTEGER DEFAULT 0,
                InwardStock INTEGER DEFAULT 0,
                CurrentStock INTEGER DEFAULT 0,
                Barcode TEXT,
                Expiry TEXT
            )
        """)
        # Transactions
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS Transactions (
                InvoiceID TEXT PRIMARY KEY,
                CustomerName TEXT,
                TotalAmount REAL,
                Type TEXT,
                Date TEXT,
                Items TEXT
            )
        """)
        # Customers
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS Customers (
                CustomerID TEXT PRIMARY KEY,
                Name TEXT,
                Shop TEXT,
                Contact TEXT,
                GST TEXT,
                Address TEXT
            )
        """)
        # Workers
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS Workers (
                WorkerID TEXT PRIMARY KEY,
                Name TEXT,
                Role TEXT,
                Joined TEXT
            )
        """)
        # Vendors
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS Vendors (
                Company TEXT PRIMARY KEY,
                Contact TEXT,
                Supplies TEXT
            )
        """)
        # Next Day Orders
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS NextDayOrders (
                InvoiceID TEXT PRIMARY KEY,
                CustomerName TEXT,
                TotalAmount REAL,
                Date TEXT,
                Items TEXT
            )
        """)
        self.conn.commit()

    def seed_default_data(self):
        """Insert default admin and seed products (only if they don't already exist)."""
        # Add default admin
        self.cursor.execute("INSERT OR IGNORE INTO Users VALUES (?, ?, ?)", ("admin", hash_pass("admin123"), "admin"))
        
        # Only seed if inventory is completely empty (first-time setup)
        self.cursor.execute("SELECT COUNT(*) FROM Inventory")
        if self.cursor.fetchone()[0] > 0:
            self.conn.commit()
            return
        
        # Seed Products (only runs on fresh database)
        products = [
            ("COKE 1LTR", "1LTR", "Beverage", 50, 40, 50, 100, 13, 8901764012215, "2026-12-31"),
            ("SPRITE 250ML", "250ML", "Beverage", 20, 15, 20, 47, 200, 8901764022216, "2026-12-31"),
            ("THUMSUP 1LTR", "1LTR", "Beverage", 50, 40, 50, 16, 100, 8901764032217, "2026-12-31"),
            ("MAAZA 600ML", "600ML", "Juice", 40, 30, 40, 5, 50, 8901764042218, "2026-11-30"),
            ("STING 250ML", "250ML", "Energy Drink", 20, 15, 20, 100, 50, 8901764052219, "2026-12-31"),
            ("KINLEY WATER 1LTR", "1LTR", "Water", 20, 12, 20, 500, 100, 8901764062220, "2027-01-01"),
            ("TATA WATER 500ML", "500ML", "Water", 10, 6, 10, 200, 50, 8901764072221, "2027-01-01")
        ]
        for p in products:
            self.cursor.execute("""INSERT INTO Inventory 
                (Name, Volume, Category, MRP, Cost, Price, OpeningStock, InwardStock, CurrentStock, Barcode, Expiry)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""", (p[0], p[1], p[2], p[3], p[4], p[5], p[6], p[7], p[6]+p[7], p[8], p[9]))
        
        self.conn.commit()
    def patch_database(self):
        # Check and add missing columns to Inventory
        self.cursor.execute("PRAGMA table_info(Inventory)")
        columns = [column[1] for column in self.cursor.fetchall()]
        
        required = [
            ("PID", "INTEGER PRIMARY KEY AUTOINCREMENT"),
            ("MRP", "REAL"),
            ("Cost", "REAL"),
            ("Price", "REAL"),
            ("OpeningStock", "INTEGER DEFAULT 0"),
            ("InwardStock", "INTEGER DEFAULT 0"),
            ("CurrentStock", "INTEGER DEFAULT 0"),
            ("Barcode", "TEXT"),
            ("Expiry", "TEXT")
        ]
        
        for col_name, col_type in required:
            if col_name not in columns:
                try:
                    self.cursor.execute(f"ALTER TABLE Inventory ADD COLUMN {col_name} {col_type}")
                except Exception:
                    # If ALTER fails, try reconstructing the table
                    self.reconstruct_inventory_table()
                    break
        
        # Check and add missing columns to Customers
        self.cursor.execute("PRAGMA table_info(Customers)")
        cust_columns = [column[1] for column in self.cursor.fetchall()]
        
        required_cust = [
            ("Email", "TEXT"),
            ("Preference", "TEXT")
        ]
        for col_name, col_type in required_cust:
            if col_name not in cust_columns:
                try:
                    self.cursor.execute(f"ALTER TABLE Customers ADD COLUMN {col_name} {col_type}")
                except Exception:
                    pass
        
        self.conn.commit()

    def reconstruct_inventory_table(self):
        try:
            self.cursor.execute("ALTER TABLE Inventory RENAME TO Inventory_old")
            self.create_table_structures() # Create new Inventory table with correct schema
            # Copy basic data from old to new if possible
            self.cursor.execute("PRAGMA table_info(Inventory_old)")
            old_cols = [c[1] for c in self.cursor.fetchall()]
            common = [c for c in ["PID", "Name", "Volume", "Category", "MRP", "Cost", "Price"] if c in old_cols]
            if common:
                cols_str = ", ".join(common)
                self.cursor.execute(f"INSERT INTO Inventory ({cols_str}) SELECT {cols_str} FROM Inventory_old")
            self.cursor.execute("DROP TABLE Inventory_old")
        except Exception as e:
            messagebox.showerror("Database Error", f"Fatal Database Error: {e}\n\nPlease try deleting 'lakshiya_enterprices.db' manually.")

    def verify_login(self, u, p):
        if not self.connected: return None
        self.cursor.execute("SELECT * FROM Users WHERE Username = ? AND Password = ?", (u, hash_pass(p)))
        return self.cursor.fetchone()

    # --- GETTERS ---
    def get_inventory(self):
        if not self.connected: return []
        self.cursor.execute("SELECT * FROM Inventory")
        return [dict(r) for r in self.cursor.fetchall()]

    def add_inventory(self, data):
        if not self.connected: return
        query = """INSERT OR REPLACE INTO Inventory 
                   (Name, Volume, Category, MRP, Cost, Price, OpeningStock, InwardStock, CurrentStock, Barcode, Expiry) 
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"""
        self.cursor.execute(query, (
            data.get('Name'), data.get('Volume'), data.get('Category'), 
            data.get('MRP'), data.get('Cost'), data.get('Price'), 
            data.get('OpeningStock', 0), data.get('InwardStock', 0),
            data.get('CurrentStock'), data.get('Barcode'), data.get('Expiry')
        ))
        self.conn.commit()

    def update_stock(self, name, vol, qty_change):
        if not self.connected: return
        self.cursor.execute("UPDATE Inventory SET CurrentStock = CurrentStock + ? WHERE Name = ? AND Volume = ?", 
                            (qty_change, name, vol))
        self.conn.commit()

    def remove_inventory(self, pid):
        if not self.connected: return
        self.cursor.execute("DELETE FROM Inventory WHERE PID = ?", (pid,))
        self.conn.commit()

    def get_transactions(self):
        self.cursor.execute("SELECT * FROM Transactions")
        return [dict(r) for r in self.cursor.fetchall()]

    def get_customers(self):
        self.cursor.execute("SELECT * FROM Customers")
        return [dict(r) for r in self.cursor.fetchall()]

    def add_customer(self, data):
        if not self.connected: return
        query = """INSERT OR REPLACE INTO Customers 
                   (CustomerID, Name, Shop, Contact, GST, Address, Email, Preference) 
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)"""
        self.cursor.execute(query, (
            data.get('CustomerID'), data.get('Name'), data.get('Shop'), 
            data.get('Contact'), data.get('GST'), data.get('Address'),
            data.get('Email'), data.get('Preference')
        ))
        self.conn.commit()

    def get_next_day_orders(self):
        self.cursor.execute("SELECT * FROM NextDayOrders")
        return [dict(r) for r in self.cursor.fetchall()]

    def get_vendors(self):
        self.cursor.execute("SELECT * FROM Vendors")
        return [dict(r) for r in self.cursor.fetchall()]

    def add_vendor(self, data):
        if not self.connected: return
        query = """INSERT OR REPLACE INTO Vendors 
                   (Company, Contact, Supplies) 
                   VALUES (?, ?, ?)"""
        self.cursor.execute(query, (
            data.get('Company'), data.get('Contact'), data.get('Supplies')
        ))
        self.conn.commit()

    def remove_vendor(self, company):
        if not self.connected: return
        self.cursor.execute("DELETE FROM Vendors WHERE Company = ?", (company,))
        self.conn.commit()

    def get_users(self):
        if not self.connected: return []
        self.cursor.execute("SELECT * FROM Users")
        return [dict(r) for r in self.cursor.fetchall()]

    def add_user(self, username, password, role):
        if not self.connected: return
        query = "INSERT OR REPLACE INTO Users (Username, Password, Role) VALUES (?, ?, ?)"
        self.cursor.execute(query, (username, hash_pass(password), role))
        self.conn.commit()

    def remove_user(self, username):
        if not self.connected: return
        self.cursor.execute("DELETE FROM Users WHERE Username = ?", (username,))
        self.conn.commit()

    def update_admin(self, old_u, new_u, new_p):
        if not self.connected: return
        self.cursor.execute("DELETE FROM Users WHERE Username = ?", (old_u,))
        self.cursor.execute("INSERT OR REPLACE INTO Users (Username, Password, Role) VALUES (?, ?, ?)", (new_u, hash_pass(new_p), "admin"))
        self.conn.commit()
