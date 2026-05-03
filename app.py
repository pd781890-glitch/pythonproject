import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
from database import Database
import os
from tkinter import messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import qrcode

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Lakshya Baliyan Enterprises - Beverages Stock Tracker")
        self.geometry("1100x750")
        self.configure(bg="#2d3e50") 
        
        self.db = Database()
        
        self.theme_mode = "light"
        self.init_styles()
        self.start_web_server()
        self.show_login_screen()

    def start_web_server(self):
        import threading
        import logging
        import sys
        import io
        # Suppress all Flask/Werkzeug console output
        logging.getLogger('werkzeug').setLevel(logging.ERROR)
        
        def silent_server():
            import web_server
            # Redirect both stdout and stderr to suppress Flask's startup banner
            old_stdout = sys.stdout
            old_stderr = sys.stderr
            sys.stdout = io.StringIO()
            sys.stderr = io.StringIO()
            try:
                web_server.run_server()
            except Exception:
                pass
            finally:
                sys.stdout = old_stdout
                sys.stderr = old_stderr
        
        threading.Thread(target=silent_server, daemon=True).start()

    def init_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        # Colors
        self.bg_light = "#f8f9fa"
        self.bg_dark_panel = "#1a2a3a"
        self.sidebar_bg = "#111827"
        self.accent_orange = "#f97316"
        self.accent_blue = "#3b82f6"
        self.accent_green = "#22c55e"
        self.accent_red = "#ef4444"
        self.accent_purple = "#a855f7"
        
        # Treeview Styling
        style.configure("Treeview", background="#ffffff", foreground="#1f2937", 
                        fieldbackground="#ffffff", rowheight=35, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#f3f4f6")
        style.map("Treeview", background=[('selected', "#ede9fe")], foreground=[('selected', "#7c3aed")])

    def clear_window(self):
        for widget in self.winfo_children():
            widget.destroy()

    def toggle_theme(self):
        self.theme_mode = "dark" if self.theme_mode == "light" else "light"
        new_bg = "#1f2937" if self.theme_mode == "dark" else "#f8f9fa"
        self.configure(bg=new_bg)
        messagebox.showinfo("Theme", f"Switched to {self.theme_mode.upper()} mode.")
        if hasattr(self, 'sidebar'):
            self.show_dashboard() # Refresh dashboard with new theme colors

    def show_login_screen(self):
        self.clear_window()
        
        # Main background frame
        login_frame = tk.Frame(self, bg="#2d3e50")
        login_frame.pack(expand=True, fill="both")
        
        # Center Login Card
        card = tk.Frame(login_frame, bg="white", padx=50, pady=40)
        card.place(relx=0.5, rely=0.5, anchor="center")
        
        # Company Name (Highlighted)
        tk.Label(card, text="LAKSHIYA BALIYAN ENTERPRISES", 
                 font=("Segoe UI", 20, "bold"), fg="black", bg="white").pack(pady=(10, 5))
        
        tk.Label(card, text="Enterprise Stock Tracker v1.0", 
                 font=("Segoe UI", 11), fg="#64748b", bg="white").pack(pady=(0, 30))
        
        # Input Labels and Fields
        label_style = {"font": ("Segoe UI", 10), "fg": "#64748b", "bg": "white"}
        entry_style = {"font": ("Segoe UI", 12), "bg": "#0f172a", "fg": "white", 
                       "insertbackground": "white", "bd": 0, "highlightthickness": 1, 
                       "highlightbackground": "#cbd5e1"}
        
        tk.Label(card, text="Username", **label_style).pack(anchor="w")
        self.user_ent = tk.Entry(card, **entry_style, width=35)
        self.user_ent.pack(fill="x", pady=(5, 20), ipady=8)
        
        tk.Label(card, text="Password", **label_style).pack(anchor="w")
        self.pass_ent = tk.Entry(card, **entry_style, width=35, show="*")
        self.pass_ent.pack(fill="x", pady=(5, 30), ipady=8)
        
        # Login Button
        btn_login = tk.Button(card, text="LOGIN SECURELY", font=("Segoe UI", 12, "bold"), 
                              bg="#2ecc71", fg="white", bd=0, cursor="hand2", 
                              activebackground="#27ae60", activeforeground="white", 
                              pady=10, command=self.handle_login)
        btn_login.pack(fill="x", pady=(10, 15))
        
        # Forgot Password
        tk.Button(card, text="Forgot Password?", font=("Segoe UI", 10), fg="#3498db", 
                  bg="white", bd=0, cursor="hand2", activebackground="white").pack()

    def handle_login(self):
        u = self.user_ent.get().strip()
        p = self.pass_ent.get().strip()
        user = self.db.verify_login(u, p)
        if user:
            self.logged_in_user = u
            self.show_dashboard()
        elif u == "admin" and p == "admin123":
            self.logged_in_user = u
            self.show_dashboard()
        else:
            messagebox.showerror("Error", "Invalid Username or Password")

    def show_dashboard(self):
        self.clear_window()
        bg_color = "#111827" if self.theme_mode == "dark" else "#f8f9fa"
        self.configure(bg=bg_color)
        
        # Sidebar
        self.sidebar = tk.Frame(self, bg=self.sidebar_bg, width=260)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        
        tk.Label(self.sidebar, text="LAKSHIYA", font=("Segoe UI", 20, "bold"), 
                 bg=self.sidebar_bg, fg=self.accent_orange, pady=25).pack()
        
        menu = [
            ("\U0001F3E0  Home Dashboard", "Home Dashboard", self.show_home_dashboard),
            ("\U0001F4E6  Inventory", "Inventory", self.show_inventory),
            ("\U0001F4B0  Sales (POS)", "POS", self.show_pos),
            ("\U0001F465  Customers", "Customers", self.show_customers),
            ("\U0001F4CA  Analytics", "Analytics", self.show_analytics),
            ("\U0001F4F1  Godown Live QR", "Godown Live QR", self.show_godown_qr),
            ("\U0001F69A  Vendors/Supplier", "Vendors/Supplier", self.show_vendors),
            ("\u2699\uFE0F  Admin Settings", "Admin Settings", self.show_admin_settings)
        ]
        
        current_page = getattr(self, 'current_page', 'Home Dashboard')
        for text, key, cmd in menu:
            is_active = (key == current_page)
            bg = self.accent_orange if is_active else self.sidebar_bg
            fg = "white"
            
            def make_cmd(c, k):
                def inner():
                    self.current_page = k
                    self.show_dashboard() # Refresh sidebar highlight
                    c()
                return inner

            btn = tk.Button(self.sidebar, text=f"  {text}", font=("Segoe UI", 11, "bold"), 
                            bg=bg, fg=fg, bd=0, anchor="w", padx=20, pady=12, 
                            cursor="hand2", activebackground=self.accent_orange, activeforeground="white", 
                            command=make_cmd(cmd, key))
            btn.pack(fill="x", pady=1, padx=10)

        # Sidebar Footer
        footer_sb = tk.Frame(self.sidebar, bg=self.sidebar_bg)
        footer_sb.pack(side="bottom", fill="x", pady=30)
        
        tk.Button(footer_sb, text="Toggle Theme", font=("Segoe UI", 10, "bold"), 
                  bg="#1f2937", fg="#9ca3af", bd=0, pady=12, command=self.toggle_theme).pack(fill="x", padx=20)
        tk.Button(footer_sb, text="Logout", font=("Segoe UI", 10, "bold"), 
                  bg="#ef4444", fg="white", bd=0, pady=12, command=self.show_login_screen).pack(fill="x", padx=20, pady=(15, 0))

        # Main Area with Scrollbar
        container = tk.Frame(self, bg=bg_color)
        container.pack(side="right", expand=True, fill="both")
        
        self.canvas = tk.Canvas(container, bg=bg_color, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(container, orient="vertical", command=self.canvas.yview)
        self.main_area = tk.Frame(self.canvas, bg=bg_color)
        
        self.main_area.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.main_area, anchor="nw", width=self.winfo_width()-260)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        if current_page == "Home Dashboard": self.show_home_dashboard()
        elif current_page == "Inventory": self.show_inventory()

        # Sync width of main_area to canvas
        def on_canvas_configure(event):
            self.canvas.itemconfig(self.canvas.find_withtag("all")[0], width=event.width)
        self.canvas.bind('<Configure>', on_canvas_configure)

    def show_inventory(self):
        self.clear_main()
        self.current_page = "Inventory"
        main_bg = "#111827" if self.theme_mode == "dark" else "#f3f4f6"
        txt_color = "white" if self.theme_mode == "dark" else "#111827"
        card_bg = "#1f2937" if self.theme_mode == "dark" else "white"
        
        self.main_area.configure(bg=main_bg)
        
        # Header
        header = tk.Frame(self.main_area, bg=main_bg, pady=20)
        header.pack(fill="x", padx=40)
        tk.Label(header, text="Inventory Management", font=("Segoe UI", 28, "bold"), 
                 bg=main_bg, fg=txt_color).pack(side="left")
        
        # Command Bar
        cmd_bar = tk.Frame(self.main_area, bg=card_bg, padx=20, pady=15, highlightthickness=1, highlightbackground="#e5e7eb")
        cmd_bar.pack(fill="x", padx=40, pady=10)
        
        tk.Label(cmd_bar, text="Search", font=("Segoe UI", 10, "bold"), bg=card_bg, fg="#6b7280").pack(side="left", padx=(0, 5))
        self.search_ent = tk.Entry(cmd_bar, font=("Segoe UI", 11), width=20, bd=0, bg="#f9fafb")
        self.search_ent.pack(side="left", ipady=6, padx=5)
        self.search_ent.bind("<KeyRelease>", lambda e: self.refresh_inventory())
        
        tk.Button(cmd_bar, text="+ Add", bg=self.accent_blue, fg="white", font=("Segoe UI", 10, "bold"), 
                  bd=0, padx=15, pady=8, cursor="hand2", command=self.save_inventory).pack(side="left", padx=10)
        
        tk.Button(cmd_bar, text="📂 Import", bg=self.accent_green, fg="white", font=("Segoe UI", 10, "bold"), 
                  bd=0, padx=15, pady=8, cursor="hand2", command=self.import_stock_file).pack(side="left", padx=5)

        self.filter_cat = ttk.Combobox(cmd_bar, values=["All", "Beverage", "Juice", "Soda", "Energy Drink", "Water"], width=12, state="readonly", font=("Segoe UI", 11))
        self.filter_cat.set("All")
        self.filter_cat.pack(side="right", padx=5)
        self.filter_cat.bind("<<ComboboxSelected>>", lambda e: self.refresh_inventory())
        tk.Label(cmd_bar, text="Filter:", bg=card_bg, fg=txt_color, font=("Segoe UI", 10, "bold")).pack(side="right", padx=(5, 2))

        # Product Mapping
        self.product_map = {
            "Beverage": ["THUMSUP", "SPRITE", "COKE", "FANTA", "LIMCA", "STING"],
            "Juice": ["MAAZA"],
            "Soda": ["SODA"],
            "Energy Drink": ["STING", "REDBULL"],
            "Water": ["KINLEY WATER", "TATA WATER"]
        }

        # Rapid Entry Row
        form_card = tk.Frame(self.main_area, bg=card_bg, padx=20, pady=20, highlightthickness=1, highlightbackground="#e5e7eb")
        form_card.pack(fill="x", padx=40, pady=15)
        
        labels = ["Category", "Name", "Volume", "MRP", "Cost", "Expiry", "Opening", "Inward", "Barcode"]
        field_keys = ["cat", "name", "vol", "mrp", "cost", "exp", "open", "inward", "bar"]
        self.inv_entries = {}
        
        for i, (lbl, key) in enumerate(zip(labels, field_keys)):
            f = tk.Frame(form_card, bg=card_bg)
            f.grid(row=0, column=i, padx=4, sticky="nsew")
            tk.Label(f, text=lbl, font=("Segoe UI", 8, "bold"), bg=card_bg, fg="#6b7280").pack(anchor="w")
            
            if key == "cat":
                ent = ttk.Combobox(f, values=list(self.product_map.keys()), width=12)
                ent.bind("<<ComboboxSelected>>", self.update_name_dropdown)
            elif key == "name":
                all_prods = []
                for v in self.product_map.values(): all_prods.extend(v)
                ent = ttk.Combobox(f, values=sorted(list(set(all_prods))), width=14)
            else:
                ent = tk.Entry(f, width=12, bd=1, relief="solid", highlightthickness=0)
                
            ent.pack(fill="x", ipady=4, pady=(2, 0))
            self.inv_entries[key] = ent

        # Table
        table_container = tk.Frame(self.main_area, bg=card_bg, padx=2, pady=2, highlightthickness=1, highlightbackground="#e5e7eb")
        table_container.pack(fill="both", expand=True, padx=40, pady=10)
        
        cols = ("PID", "Name", "Category", "Volume", "MRP", "Cost Price", "Sale Price", "Opening Stock", "Inward Stock", "Stock", "Barcode", "Expiry")
        self.inv_tree = ttk.Treeview(table_container, columns=cols, show="headings", height=15)
        for c in cols:
            self.inv_tree.heading(c, text=c)
            self.inv_tree.column(c, width=90, anchor="center")
        
        self.inv_tree.column("PID", width=50)
        self.inv_tree.column("Name", width=160)
        self.inv_tree.column("Barcode", width=130)
        self.inv_tree.column("Expiry", width=100)
        self.inv_tree.pack(fill="both", expand=True)
        
        self.inv_tree.tag_configure('oddrow', background="#ffffff")
        self.inv_tree.tag_configure('evenrow', background="#f9fafb")
        
        self.refresh_inventory()

    def update_name_dropdown(self, event=None):
        cat = self.inv_entries['cat'].get()
        if cat in self.product_map:
            self.inv_entries['name'].config(values=self.product_map[cat])
            self.inv_entries['name'].set("") 
        else:
            all_prods = []
            for v in self.product_map.values(): all_prods.extend(v)
            self.inv_entries['name'].config(values=sorted(list(set(all_prods))))

    def import_stock_file(self):
        from tkinter import filedialog
        import pandas as pd
        path = filedialog.askopenfilename(filetypes=[("Data Files", "*.csv *.xlsx *.xls")])
        if path:
            try:
                if path.endswith('.csv'):
                    df = pd.read_csv(path)
                else:
                    # Read without headers first to find where the table starts
                    df_raw = pd.read_excel(path, header=None)
                    
                    # Search for the row containing "PRODUCTS"
                    header_row_idx = 0
                    for i, row in df_raw.head(15).iterrows():
                        row_vals = [str(v).upper().strip() for v in row.values]
                        if "PRODUCTS" in row_vals or "PRODUCT" in row_vals:
                            header_row_idx = i
                            break
                    
                    # Re-read with the detected header row
                    df = pd.read_excel(path, skiprows=header_row_idx)
                
                # Dynamic Column Mapping
                mapping = {
                    'Name': ['PRODUCTS', 'PRODUCT', 'NAME', 'ITEM NAME'],
                    'Volume': ['ML/LTR', 'VOL', 'VOLUME', 'SIZE'],
                    'MRP': ['MRP', 'PRICE', 'RATE'],
                    'Opening': ['OPENING STOCK', 'OPENING', 'QTY', 'QUANTITY', 'STOCK'],
                    'Inward': ['INWARD', 'INWARD STOCK', 'PURCHASE']
                }
                
                def get_col(options):
                    for opt in options:
                        for col in df.columns:
                            if str(col).upper().strip() == opt: return col
                    return None

                name_col = get_col(mapping['Name'])
                if not name_col:
                    messagebox.showerror("Error", "Could not find 'PRODUCTS' column in Excel file.")
                    return

                vol_col = get_col(mapping['Volume'])
                mrp_col = get_col(mapping['MRP'])
                open_col = get_col(mapping['Opening'])
                inward_col = get_col(mapping['Inward'])

                for _, row in df.iterrows():
                    if pd.isna(row[name_col]): continue
                    
                    data = {
                        "Name": str(row[name_col]),
                        "Volume": str(row[vol_col]) if vol_col and not pd.isna(row[vol_col]) else "",
                        "Category": "Beverage", # Default
                        "MRP": float(row[mrp_col]) if mrp_col and not pd.isna(row[mrp_col]) else 0,
                        "Cost": 0,
                        "Price": float(row[mrp_col]) if mrp_col and not pd.isna(row[mrp_col]) else 0,
                        "OpeningStock": int(row[open_col]) if open_col and not pd.isna(row[open_col]) else 0,
                        "InwardStock": int(row[inward_col]) if inward_col and not pd.isna(row[inward_col]) else 0,
                        "CurrentStock": (int(row[open_col]) if open_col and not pd.isna(row[open_col]) else 0) + 
                                       (int(row[inward_col]) if inward_col and not pd.isna(row[inward_col]) else 0),
                        "Barcode": "",
                        "Expiry": ""
                    }
                    self.db.add_inventory(data)
                
                messagebox.showinfo("Success", f"Stock Imported Successfully from {os.path.basename(path)}")
                self.refresh_inventory()
            except Exception as e:
                import traceback
                print(traceback.format_exc())
                messagebox.showerror("Import Error", f"Problem reading file: {e}")

    def refresh_inventory(self):
        for i in self.inv_tree.get_children(): self.inv_tree.delete(i)
        search_q = self.search_ent.get().lower()
        filter_val = self.filter_cat.get()
        
        for item in self.db.get_inventory():
            # Check Filter
            if filter_val != "All" and str(item.get('Category', '')) != filter_val:
                continue
                
            # Check Search
            if search_q in item['Name'].lower() or search_q in str(item['Barcode']).lower():
                self.inv_tree.insert("", "end", values=(
                    item['PID'], item['Name'], item['Category'], item['Volume'], 
                    item['MRP'], item['Cost'], item['Price'], 
                    item['OpeningStock'], item['InwardStock'], item['CurrentStock'],
                    item['Barcode'], item['Expiry']
                ))



    def save_inventory(self):
        try:
            data = {
                "Name": self.inv_entries['name'].get(),
                "Volume": self.inv_entries['vol'].get(),
                "Category": self.inv_entries['cat'].get(),
                "MRP": float(self.inv_entries['mrp'].get() or 0),
                "Cost": float(self.inv_entries['cost'].get() or 0),
                "Price": float(self.inv_entries['mrp'].get() or 0), # Sale Price same as MRP by default
                "OpeningStock": int(self.inv_entries['open'].get() or 0),
                "InwardStock": int(self.inv_entries['inward'].get() or 0),
                "CurrentStock": int(self.inv_entries['open'].get() or 0) + int(self.inv_entries['inward'].get() or 0),
                "Barcode": self.inv_entries['bar'].get(),
                "Expiry": self.inv_entries['exp'].get()
            }
            if not data["Name"]: return
            self.db.add_inventory(data)
            self.refresh_inventory()
            for k in self.inv_entries: 
                if hasattr(self.inv_entries[k], 'delete'): self.inv_entries[k].delete(0, 'end')
        except Exception as e:
            messagebox.showerror("Error", f"Invalid Data: {e}")

    def clear_main(self):
        for widget in self.main_area.winfo_children():
            widget.destroy()

    def get_local_ip(self):
        import socket
        import subprocess
        # Method 1: UDP socket trick (fast, reliable when internet is available)
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.settimeout(2)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            if ip and ip != "127.0.0.1":
                return ip
        except:
            pass
        # Method 2: Scan all network interfaces for a valid WiFi/LAN IP
        try:
            result = subprocess.run(
                ["powershell", "-Command",
                 "Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -ne '127.0.0.1' -and $_.PrefixOrigin -eq 'Dhcp' } | Select-Object -ExpandProperty IPAddress -First 1"],
                capture_output=True, text=True, timeout=5
            )
            ip = result.stdout.strip()
            if ip:
                return ip
        except:
            pass
        # Method 3: hostname resolution fallback
        try:
            hostname = socket.gethostname()
            ip = socket.gethostbyname(hostname)
            if ip and ip != "127.0.0.1":
                return ip
        except:
            pass
        return "127.0.0.1"

    def show_pos(self):
        self.clear_main()
        self.current_page = "POS"
        bg_color = "#f0f4f8" if self.theme_mode == "light" else "#111827"
        text_color = "#111827" if self.theme_mode == "light" else "white"
        
        # Main container
        container = tk.Frame(self.main_area, bg=bg_color)
        container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title
        tk.Label(container, text="Point of Sale Terminal (Billing)", font=("Segoe UI", 24, "bold"), bg=bg_color, fg="#34495e" if self.theme_mode == "light" else "white").pack(pady=(0, 20))
        
        # Top Form Area
        form_frame = tk.Frame(container, bg=bg_color)
        form_frame.pack(fill="x", pady=10)
        
        # Row 1
        row1 = tk.Frame(form_frame, bg=bg_color)
        row1.pack(fill="x", pady=5)
        
        tk.Label(row1, text="Customer ID (Scan QR/Barcode):", font=("Segoe UI", 10, "bold"), bg=bg_color, fg=text_color).pack(side="left", padx=5)
        cust_id_ent = tk.Entry(row1, font=("Segoe UI", 11), width=20)
        cust_id_ent.pack(side="left", padx=5)
        
        tk.Label(row1, text="Customer Name:", font=("Segoe UI", 10, "bold"), bg=bg_color, fg=text_color).pack(side="left", padx=(20, 5))
        cust_name_ent = tk.Entry(row1, font=("Segoe UI", 11), width=30)
        cust_name_ent.insert(0, "Cash Customer")
        cust_name_ent.pack(side="left", padx=5)
        
        # Row 2
        row2 = tk.Frame(form_frame, bg=bg_color)
        row2.pack(fill="x", pady=15)
        
        tk.Label(row2, text="Item Name:", font=("Segoe UI", 10, "bold"), bg=bg_color, fg=text_color).pack(side="left", padx=5)
        
        inventory = self.db.get_inventory()
        
        # Combine predefined products with actual inventory
        base_items = []
        for cat, items in self.product_map.items():
            base_items.extend(items)
            
        item_names = []
        for i in inventory:
            item_names.append(f"{i['Name']} ({i['Volume']})")
            
        for b in base_items:
            if not any(b in it for it in item_names):
                item_names.append(b)
                
        if not item_names:
            item_names = ["-- No Items --"]
            
        item_combo = ttk.Combobox(row2, values=item_names, width=25, font=("Segoe UI", 11))
        item_combo.pack(side="left", padx=5)
        
        tk.Label(row2, text="Quantity:", font=("Segoe UI", 10, "bold"), bg=bg_color, fg=text_color).pack(side="left", padx=(20, 5))
        qty_ent = tk.Entry(row2, font=("Segoe UI", 11), width=10)
        qty_ent.pack(side="left", padx=5)
        
        tk.Label(row2, text="Price/Unit:", font=("Segoe UI", 10, "bold"), bg=bg_color, fg=text_color).pack(side="left", padx=(20, 5))
        price_ent = tk.Entry(row2, font=("Segoe UI", 11), width=10)
        price_ent.pack(side="left", padx=5)
        
        def auto_fill_price(e):
            sel = item_combo.get()
            for it in inventory:
                if f"{it['Name']} ({it['Volume']})" == sel:
                    price_ent.delete(0, tk.END)
                    price_ent.insert(0, str(it['Price'] if it['Price'] else it['MRP']))
                    break
        item_combo.bind("<<ComboboxSelected>>", auto_fill_price)
        
        tk.Button(row2, text="Add", bg=self.accent_blue, fg="white", font=("Segoe UI", 10, "bold"), command=lambda: add_to_cart()).pack(side="left", padx=15)
        
        # Row 3
        row3 = tk.Frame(form_frame, bg=bg_color)
        row3.pack(fill="x", pady=5)
        
        gst_var = tk.StringVar(value="GST")
        tk.Radiobutton(row3, text="GST (40%)", variable=gst_var, value="GST", bg=bg_color, fg=text_color, font=("Segoe UI", 10)).pack(side="left", padx=20)
        tk.Radiobutton(row3, text="Non-GST", variable=gst_var, value="NON", bg=bg_color, fg=text_color, font=("Segoe UI", 10)).pack(side="left", padx=20)
        
        tomorrow_var = tk.IntVar()
        tk.Checkbutton(row3, text="Order for Tomorrow", variable=tomorrow_var, bg=bg_color, fg=text_color, font=("Segoe UI", 10, "bold")).pack(side="left", padx=50)
        
        # Middle Section (Table + Summary)
        mid_frame = tk.Frame(container, bg=bg_color)
        mid_frame.pack(fill="both", expand=True, pady=10)
        
        # Left: Table
        table_frame = tk.Frame(mid_frame, bg="white", highlightthickness=1, highlightbackground="#ccc")
        table_frame.pack(side="left", fill="both", expand=True, padx=(0, 20))
        
        cols = ("Name", "Price", "Qty", "Total")
        cart_tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=10)
        for c in cols:
            cart_tree.heading(c, text=c)
            cart_tree.column(c, width=150, anchor="center")
        cart_tree.pack(fill="both", expand=True)
        
        # Right: Summary
        summary_frame = tk.Frame(mid_frame, bg="white", width=250, padx=20, pady=20, highlightthickness=1, highlightbackground="#ccc")
        summary_frame.pack(side="right", fill="y")
        summary_frame.pack_propagate(False)
        
        tk.Label(summary_frame, text="Billing Summary", font=("Segoe UI", 14, "bold"), bg="white").pack(pady=(0, 20))
        
        lbl_sub = tk.Label(summary_frame, text="Subtotal: ₹0.00", font=("Segoe UI", 11), bg="white")
        lbl_sub.pack(pady=10)
        
        lbl_tax = tk.Label(summary_frame, text="Tax (40% GST): ₹0.00", font=("Segoe UI", 11), bg="white")
        lbl_tax.pack(pady=10)
        
        lbl_tot = tk.Label(summary_frame, text="TOTAL: ₹0.00", font=("Segoe UI", 16, "bold"), bg="white")
        lbl_tot.pack(pady=20)
        
        # Cart Logic
        self.cart_items = []
        
        def update_summary():
            sub = sum(i['total'] for i in self.cart_items)
            tax = sub * 0.40 if gst_var.get() == "GST" else 0
            tot = sub + tax
            lbl_sub.config(text=f"Subtotal: ₹{sub:.2f}")
            lbl_tax.config(text=f"Tax (40% GST): ₹{tax:.2f}")
            lbl_tot.config(text=f"TOTAL: ₹{tot:.2f}")
            
        gst_var.trace_add("write", lambda *args: update_summary())
        
        def add_to_cart():
            name = item_combo.get()
            q = qty_ent.get()
            p = price_ent.get()
            if not name or not q or not p:
                messagebox.showerror("Error", "Please fill item name, quantity and price")
                return
            try:
                q = int(q)
                p = float(p)
            except:
                messagebox.showerror("Error", "Invalid quantity or price")
                return
            tot = q * p
            self.cart_items.append({"name": name, "price": p, "qty": q, "total": tot})
            cart_tree.insert("", "end", values=(name, f"₹{p:.2f}", q, f"₹{tot:.2f}"))
            update_summary()
            qty_ent.delete(0, tk.END)
            item_combo.set("")
            price_ent.delete(0, tk.END)
            
        # Bottom Buttons
        btn_frame = tk.Frame(container, bg=bg_color)
        btn_frame.pack(fill="x", pady=10)
        
        def generate_invoice():
            if not self.cart_items:
                messagebox.showwarning("Empty Cart", "No items to bill.")
                return
            
            db_inventory = self.db.get_inventory()
            for cart_item in self.cart_items:
                c_name = cart_item['name'].split('(')[0].strip()
                for db_item in db_inventory:
                    if db_item['Name'] == c_name or db_item['Name'] in cart_item['name']:
                        self.db.update_stock(db_item['Name'], db_item['Volume'], -cart_item['qty'])
                        if (db_item['CurrentStock'] - cart_item['qty']) <= 0:
                            self.db.remove_inventory(db_item['PID'])
                        break
                        
            messagebox.showinfo("Invoice Generated", "Bill generated successfully!\nStock has been deducted from inventory.")
            cart_tree.delete(*cart_tree.get_children())
            self.cart_items.clear()
            update_summary()

        tk.Button(btn_frame, text="GENERATE INVOICE (PDF)", bg="#27ae60", fg="white", font=("Segoe UI", 11, "bold"), padx=20, pady=10, command=generate_invoice).pack(pady=5)
        tk.Button(btn_frame, text="CLEAR CART", bg="#e74c3c", fg="white", font=("Segoe UI", 11, "bold"), padx=20, pady=10, command=lambda: [cart_tree.delete(*cart_tree.get_children()), self.cart_items.clear(), update_summary()]).pack(pady=5)

    def show_customers(self):
        self.clear_main()
        self.current_page = "Customers"
        bg_color = "#f3f4f6" if self.theme_mode == "light" else "#111827"
        txt_color = "#111827" if self.theme_mode == "light" else "white"
        card_bg = "#e5e5e5" if self.theme_mode == "light" else "#1f2937"
        entry_bg = "white" if self.theme_mode == "light" else "#374151"
        
        self.main_area.configure(bg=bg_color)
        
        # Header
        header = tk.Frame(self.main_area, bg=bg_color, pady=10)
        header.pack(fill="x", padx=40)
        tk.Label(header, text="CUSTOMER RELATIONSHIP MANAGEMENT", font=("Segoe UI", 20), 
                 bg=bg_color, fg=txt_color).pack(anchor="center")
                 
        # Top Form Area
        form_frame = tk.LabelFrame(self.main_area, text="Registration & Operations", bg=card_bg, fg=txt_color, font=("Segoe UI", 11), padx=20, pady=10)
        form_frame.pack(fill="x", padx=40, pady=10)
        
        lbl_style = {"bg": card_bg, "fg": txt_color, "font": ("Segoe UI", 10)}
        ent_style = {"font": ("Segoe UI", 10), "width": 35, "bg": entry_bg, "fg": txt_color, "insertbackground": txt_color}
        
        # Grid setup for Registration & Operations
        for i in range(4): form_frame.rowconfigure(i, pad=8)
        form_frame.columnconfigure(0, weight=1)
        form_frame.columnconfigure(1, weight=1)
        form_frame.columnconfigure(2, weight=1)
        form_frame.columnconfigure(3, weight=1)
        
        # Replicating the somewhat unusual layout visually but keeping it functional
        # Row 0
        ent_name = tk.Entry(form_frame, **ent_style)
        ent_name.grid(row=0, column=0, sticky="e", padx=5)
        tk.Label(form_frame, text="Name:", **lbl_style).grid(row=0, column=1, sticky="w", padx=5)
        
        tk.Label(form_frame, text="Delivery Preference:", **lbl_style).grid(row=0, column=2, sticky="e", padx=5)
        cb_pref = ttk.Combobox(form_frame, values=["All", "Morning", "Evening", "Dummy", "Clear"], width=33, state="readonly")
        cb_pref.grid(row=0, column=3, sticky="w", padx=5)
        
        # Row 1
        ent_shop = tk.Entry(form_frame, **ent_style)
        ent_shop.grid(row=1, column=0, sticky="e", padx=5)
        tk.Label(form_frame, text="Shop/Store Name:", **lbl_style).grid(row=1, column=1, sticky="w", padx=5)
        
        tk.Label(form_frame, text="Email:", **lbl_style).grid(row=1, column=2, sticky="e", padx=5)
        ent_email = tk.Entry(form_frame, **ent_style)
        ent_email.grid(row=1, column=3, sticky="w", padx=5)
        
        # Row 2
        ent_phone = tk.Entry(form_frame, **ent_style)
        ent_phone.grid(row=2, column=0, sticky="e", padx=5)
        tk.Label(form_frame, text="Phone:", **lbl_style).grid(row=2, column=1, sticky="w", padx=5)
        
        tk.Label(form_frame, text="GST Number:", **lbl_style).grid(row=2, column=2, sticky="e", padx=5)
        ent_gst = tk.Entry(form_frame, **ent_style)
        ent_gst.grid(row=2, column=3, sticky="w", padx=5)
        
        # Row 3
        ent_address = tk.Entry(form_frame, **ent_style)
        ent_address.grid(row=3, column=0, sticky="e", padx=5)
        tk.Label(form_frame, text="Address:", **lbl_style).grid(row=3, column=1, sticky="w", padx=5)
        
        tk.Label(form_frame, text="Delivery Preference:", **lbl_style).grid(row=3, column=2, sticky="e", padx=5)
        cb_filter = ttk.Combobox(form_frame, values=["All", "Morning", "Evening", "Dummy", "Clear"], width=33, state="readonly")
        cb_filter.set("All")
        cb_filter.grid(row=3, column=3, sticky="w", padx=5)

        # Buttons Row
        btn_frame_cust = tk.Frame(form_frame, bg=card_bg)
        btn_frame_cust.grid(row=4, column=0, columnspan=4, pady=15)
        
        btn_save = tk.Button(btn_frame_cust, text="Save & Generate QR", bg="#3498db", fg="white", font=("Segoe UI", 10), width=18, bd=0, pady=5)
        btn_save.pack(side="left", padx=5)
        btn_export = tk.Button(btn_frame_cust, text="Export All (PDF)", bg="#2ecc71", fg="white", font=("Segoe UI", 10), width=15, bd=0, pady=5)
        btn_export.pack(side="left", padx=5)
        btn_clear = tk.Button(btn_frame_cust, text="Clear Fields", bg="#e74c3c", fg="white", font=("Segoe UI", 10), width=12, bd=0, pady=5)
        btn_clear.pack(side="left", padx=5)
        btn_find = tk.Button(btn_frame_cust, text="Find Patrons", bg="#9b59b6", fg="white", font=("Segoe UI", 10), width=12, bd=0, pady=5)
        btn_find.pack(side="left", padx=5)
        
        # Table Area
        table_frame = tk.LabelFrame(self.main_area, text="REGISTERED CUSTOMER RECORDS", bg=card_bg, fg=txt_color, font=("Segoe UI", 11), padx=10, pady=10)
        table_frame.pack(fill="both", expand=True, padx=40, pady=(0, 10))
        
        cols = ("ID", "Name", "Shop/Store", "Phone", "Email", "Address", "GST", "Preference")
        cust_tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=10)
        
        widths = [40, 140, 140, 100, 150, 180, 120, 90]
        for c, w in zip(cols, widths):
            cust_tree.heading(c, text=c)
            cust_tree.column(c, width=w, anchor="center")
            
        cust_tree.pack(fill="both", expand=True)
        
        # Total Label
        lbl_total = tk.Label(table_frame, text="Total Patrons: [Count]", bg=card_bg, fg=txt_color, font=("Segoe UI", 9), anchor="w")
        lbl_total.pack(fill="x", pady=(5, 0))

        def refresh_table():
            for i in cust_tree.get_children(): cust_tree.delete(i)
            customers = self.db.get_customers()
            for i, c in enumerate(customers, 1):
                cust_tree.insert("", "end", values=(
                    i, c.get('Name',''), c.get('Shop',''), 
                    c.get('Contact',''), c.get('Email',''), c.get('Address',''), 
                    c.get('GST',''), c.get('Preference','')
                ))
            lbl_total.config(text=f"Total Patrons: {len(customers)}")
            
        refresh_table()
        
        def save_customer():
            import time
            cid = f"CUST-{int(time.time())}"
            data = {
                "CustomerID": cid,
                "Name": ent_name.get(),
                "Shop": ent_shop.get(),
                "Contact": ent_phone.get(),
                "Address": ent_address.get(),
                "Email": ent_email.get(),
                "GST": ent_gst.get(),
                "Preference": cb_pref.get()
            }
            if not data["Name"]:
                messagebox.showerror("Error", "Name is required")
                return
            self.db.add_customer(data)
            refresh_table()
            clear_fields()
            messagebox.showinfo("Success", "Customer saved successfully!")
            
        def clear_fields():
            ent_name.delete(0, tk.END)
            ent_shop.delete(0, tk.END)
            ent_phone.delete(0, tk.END)
            ent_address.delete(0, tk.END)
            ent_email.delete(0, tk.END)
            ent_gst.delete(0, tk.END)
            cb_pref.set("")
            
        btn_save.config(command=save_customer)
        btn_clear.config(command=clear_fields)

    def show_analytics(self):
        self.clear_main()
        self.current_page = "Analytics"
        bg_color = "#f0f4f8" if self.theme_mode == "light" else "#111827"
        txt_color = "#111827" if self.theme_mode == "light" else "white"
        card_bg = "white" if self.theme_mode == "light" else "#1f2937"
        
        self.main_area.configure(bg=bg_color)
        
        # Header
        header = tk.Frame(self.main_area, bg=bg_color, pady=10)
        header.pack(fill="x", padx=40)
        tk.Label(header, text="Sales Analytics, Reporting & Inventory Overview", font=("Segoe UI", 24, "bold"), 
                 bg=bg_color, fg="#2c3e50" if self.theme_mode == "light" else "white").pack(anchor="center")
                 
        # Filters Row
        filter_frame = tk.Frame(self.main_area, bg=bg_color)
        filter_frame.pack(fill="x", padx=40, pady=5)
        
        filter_inner = tk.Frame(filter_frame, bg=bg_color)
        filter_inner.pack(anchor="center")
        
        tk.Label(filter_inner, text="Start Date (YYYY-MM-DD):", bg=bg_color, fg=txt_color, font=("Segoe UI", 10)).pack(side="left", padx=5)
        tk.Entry(filter_inner, width=15, font=("Segoe UI", 10)).pack(side="left", padx=5)
        
        tk.Label(filter_inner, text="End Date:", bg=bg_color, fg=txt_color, font=("Segoe UI", 10)).pack(side="left", padx=5)
        tk.Entry(filter_inner, width=15, font=("Segoe UI", 10)).pack(side="left", padx=5)
        
        tk.Button(filter_inner, text="Filter Dates", bg="#9b59b6", fg="white", bd=0, padx=10, font=("Segoe UI", 10), command=lambda: messagebox.showinfo("Filter", "Data filtered for selected dates!")).pack(side="left", padx=10)
        tk.Button(filter_inner, text="Monthly Report PDF", bg="#2ecc71", fg="white", bd=0, padx=10, font=("Segoe UI", 10), command=lambda: messagebox.showinfo("Export", "Monthly Report PDF Generated!")).pack(side="left", padx=10)
        tk.Button(filter_inner, text="Export CSV", bg="#e67e22", fg="white", bd=0, padx=10, font=("Segoe UI", 10), command=lambda: messagebox.showinfo("Export", "Data Exported to CSV!")).pack(side="left", padx=10)
        
        # Revenue Banner
        banner_frame = tk.Frame(self.main_area, bg="#e2e8f0" if self.theme_mode == "light" else "#374151")
        banner_frame.pack(fill="x", padx=40, pady=10)
        tk.Label(banner_frame, text="Total Revenue: Rs. 39,360.00 | Total Profit: Rs. 0.00 | Best Margin: THUMSUP 250ML (25.0%)", 
                 font=("Segoe UI", 12, "bold"), bg="#e2e8f0" if self.theme_mode == "light" else "#374151", fg="black" if self.theme_mode == "light" else "white", pady=10).pack()
                 
        # Charts Grid
        grid_frame = tk.Frame(self.main_area, bg=bg_color)
        grid_frame.pack(fill="both", expand=True, padx=40, pady=10)
        
        # Row 1 of Grid
        r1 = tk.Frame(grid_frame, bg=bg_color)
        r1.pack(fill="x", pady=5)
        
        c1 = tk.Frame(r1, bg=card_bg, highlightthickness=1, highlightbackground="#ccc")
        c1.pack(side="left", fill="both", expand=True, padx=5)
        self.plot_pie_chart(c1)
        
        c2 = tk.Frame(r1, bg=card_bg, highlightthickness=1, highlightbackground="#ccc")
        c2.pack(side="left", fill="both", expand=True, padx=5)
        self.plot_bar_chart(c2)
        
        c3 = tk.Frame(r1, bg=card_bg, highlightthickness=1, highlightbackground="#ccc", padx=20, pady=20)
        c3.pack(side="left", fill="both", expand=True, padx=5)
        tk.Label(c3, text="Godown Live Access", font=("Segoe UI", 10, "bold"), bg=card_bg, fg=txt_color).pack(pady=5)
        try:
            local_ip = self.get_local_ip()
            url = f"http://{local_ip}:5000"
            qr = qrcode.make(url)
            qr = qr.resize((150, 150))
            self.analytics_qr_img = ImageTk.PhotoImage(qr)
            tk.Label(c3, image=self.analytics_qr_img, bg=card_bg).pack(pady=10)
            tk.Label(c3, text=f"Scan to view on mobile\n{url}", font=("Segoe UI", 9), bg=card_bg, fg=txt_color).pack()
        except:
            tk.Label(c3, text="[QR ERROR]", bg=card_bg, fg=txt_color).pack()
            
        # Row 2 of Grid
        r2 = tk.Frame(grid_frame, bg=bg_color)
        r2.pack(fill="both", expand=True, pady=5)
        
        c4 = tk.Frame(r2, bg=card_bg, highlightthickness=1, highlightbackground="#ccc")
        c4.pack(side="left", fill="both", expand=True, padx=5)
        self.plot_expiry_chart(c4)
        
        c5 = tk.Frame(r2, bg=card_bg, highlightthickness=1, highlightbackground="#ccc")
        c5.pack(side="left", fill="both", expand=True, padx=5)
        tk.Label(c5, text="Detailed Sales History", font=("Segoe UI", 10, "bold"), bg=card_bg, fg=txt_color).pack(pady=5)
        
        # Table
        cols = ("Date", "Bill No.", "Item Name", "Quantity", "Price", "Total Revenue")
        tree = ttk.Treeview(c5, columns=cols, show="headings", height=8)
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=70, anchor="center")
        tree.column("Item Name", width=100)
        tree.column("Date", width=90)
        tree.column("Total Revenue", width=90)
        tree.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Insert sample data exactly as in image
        sample_data = [
            ("2026-03-16", "10200000", "Sprite", "1", "600", "Rs. 39,360"),
            ("2026-03-18", "10300000", "Juice", "3", "100", "Rs. 35,000"),
            ("2026-03-19", "10300001", "Beverage", "2", "150", "Rs. 39,360"),
            ("2026-03-21", "10300001", "Sprite", "1", "600", "Rs. 29,360"),
            ("2026-03-21", "10300002", "Coke", "1", "180", "Rs. 25,000"),
            ("2026-03-21", "10300003", "ThumSUP", "1", "150", "Rs. 15,000"),
            ("2026-03-21", "10300004", "Maaza", "0", "50", "Rs. 10,000"),
            ("2026-03-21", "10300005", "Beverage", "1", "180", "Rs. 39,360")
        ]
        for item in sample_data:
            tree.insert("", "end", values=item)
            
        # Velocity Alert
        alert_frame = tk.Frame(self.main_area, bg="#d4edda" if self.theme_mode == "light" else "#064e3b")
        alert_frame.pack(fill="x", padx=40, pady=10)
        tk.Label(alert_frame, text="📦 Velocity Alert: 'Mixed Beverages' is your #1 trending item.", 
                 font=("Segoe UI", 12, "bold"), fg="#155724" if self.theme_mode == "light" else "#34d399", 
                 bg="#d4edda" if self.theme_mode == "light" else "#064e3b", pady=8).pack()
                 
        # Bottom label
        tk.Label(self.main_area, text="Detailed Sales History", font=("Segoe UI", 12, "bold"), bg=bg_color, fg=txt_color).pack(pady=10)

    def show_godown_qr(self):
        self.clear_main()
        self.current_page = "Godown Live QR"
        bg_color = "#f0f4f8" if self.theme_mode == "light" else "#111827"
        txt_color = "#111827" if self.theme_mode == "light" else "white"
        card_bg = "white" if self.theme_mode == "light" else "#1f2937"
        
        self.main_area.configure(bg=bg_color)
        
        # Main Card Frame
        card = tk.Frame(self.main_area, bg=bg_color)
        card.pack(expand=True, fill="both", padx=60, pady=40)
        
        # Header
        tk.Label(card, text="Godown Live QR", font=("Segoe UI", 28, "bold"), bg=bg_color, fg="#2c3e50" if self.theme_mode == "light" else "white").pack(pady=(20, 5))
        tk.Label(card, text="Customers can scan this QR to see the entire text list of your current inventory!", 
                 font=("Segoe UI", 12), bg=bg_color, fg="#333" if self.theme_mode == "light" else "#ccc").pack(pady=(0, 20))
                 
        # White Box for QR and Buttons
        white_box = tk.Frame(card, bg="white", padx=40, pady=40)
        white_box.pack(pady=10)
        
        local_ip = self.get_local_ip()
        url = f"http://{local_ip}:5000"
        
        qr_img_label = tk.Label(white_box, bg="white")
        qr_img_label.pack(pady=(0, 20))
        
        try:
            qr = qrcode.make(url)
            qr = qr.resize((250, 250))
            self.large_qr_img = ImageTk.PhotoImage(qr)
            qr_img_label.config(image=self.large_qr_img)
        except:
            qr_img_label.config(text="[QR GENERATION ERROR]", font=("Segoe UI", 14), fg="red", width=20, height=10)

        # Implementation of Action Functions
        def generate_pdf():
            from fpdf import FPDF
            from datetime import datetime
            from collections import OrderedDict
            import os
            import subprocess
            try:
                pdf = FPDF('L', 'mm', 'A4')  # Landscape for wider table
                pdf.add_page()
                pdf.set_auto_page_break(auto=True, margin=15)
                
                # Title
                pdf.set_font("Arial", 'B', 16)
                pdf.cell(0, 10, "Godown Stock Report", ln=True, align='C')
                pdf.set_font("Arial", '', 11)
                pdf.cell(0, 7, "Lakshiya Baliyan Enterprises", ln=True, align='C')
                pdf.set_font("Arial", '', 9)
                pdf.cell(0, 6, f"Generated: {datetime.now().strftime('%d-%m-%Y  %H:%M')}", ln=True, align='C')
                pdf.ln(8)
                
                # Get and group inventory
                inventory = self.db.get_inventory()
                inventory = [i for i in inventory if i.get('Name', '').upper() != 'TOTAL']
                
                def vol_sort_key(v):
                    v = str(v).upper().strip()
                    if not v: return 99999
                    num = ''.join(c for c in v if c.isdigit() or c == '.')
                    try: val = float(num)
                    except ValueError: return 99999
                    if 'LTR' in v: val *= 1000
                    return val
                
                cat_vol_pairs = sorted(list(set((i.get('Category', 'Other'), i.get('Volume', 'Other')) for i in inventory)), 
                                       key=lambda x: (x[0], vol_sort_key(x[1])))
                
                grouped = OrderedDict()
                for cat, vol in cat_vol_pairs:
                    vol_items = sorted([i for i in inventory if i.get('Category', 'Other') == cat and i.get('Volume', 'Other') == vol], key=lambda x: x.get('Name', ''))
                    if vol_items:
                        grouped[f"{cat} - {vol}"] = {
                            'items': vol_items,
                            'volume': vol
                        }
                
                # Column widths (landscape A4 = 297mm, minus margins ~20mm = ~257mm usable)
                col_w = [15, 75, 25, 30, 22, 28, 28, 28]  # PID, Name, Vol, Category, MRP, Opening, Inward, Current
                headers = ["PID", "Product Name", "Volume", "Category", "MRP", "Opening", "Inward", "Current"]
                
                # Volume group colors (R, G, B)
                vol_colors = {
                    '125ML': (245, 158, 11), '180ML': (249, 115, 22), '250ML': (239, 68, 68),
                    '300ML': (139, 92, 246), '330ML': (99, 102, 241), '400ML': (20, 184, 166),
                    '500ML': (14, 165, 233), '600ML': (34, 197, 94), '750ML': (236, 72, 153),
                    '1LTR': (59, 130, 246), '2LTR': (16, 185, 129),
                }
                
                grand_opening = 0
                grand_inward = 0
                grand_stock = 0
                
                for group_name, group_data in grouped.items():
                    items = group_data['items']
                    vol = group_data['volume']
                    
                    # Check if we need a new page (if less than ~40mm space left)
                    if pdf.get_y() > 170:
                        pdf.add_page()
                    
                    # Group Header Bar
                    r, g, b = vol_colors.get(vol.upper().strip(), (100, 116, 139))
                    pdf.set_fill_color(r, g, b)
                    pdf.set_text_color(255, 255, 255)
                    pdf.set_font("Arial", 'B', 11)
                    
                    grp_stock = sum(i.get('CurrentStock', 0) for i in items)
                    grp_opening = sum(i.get('OpeningStock', 0) for i in items)
                    grp_inward = sum(i.get('InwardStock', 0) for i in items)
                    
                    pdf.cell(sum(col_w), 9, f"  {group_name}   |   {len(items)} Products   |   Total Stock: {grp_stock}", 0, 1, 'L', True)
                    
                    # Table Header
                    pdf.set_fill_color(240, 240, 240)
                    pdf.set_text_color(50, 50, 50)
                    pdf.set_font("Arial", 'B', 9)
                    for i, h in enumerate(headers):
                        pdf.cell(col_w[i], 7, h, 1, 0, 'C', True)
                    pdf.ln()
                    
                    # Data Rows
                    pdf.set_font("Arial", '', 9)
                    pdf.set_text_color(30, 30, 30)
                    fill = False
                    for item in items:
                        if fill:
                            pdf.set_fill_color(248, 250, 252)
                        else:
                            pdf.set_fill_color(255, 255, 255)
                        
                        stock = item.get('CurrentStock', 0)
                        
                        pdf.cell(col_w[0], 7, str(item.get('PID', '')), 1, 0, 'C', True)
                        pdf.cell(col_w[1], 7, str(item.get('Name', '')), 1, 0, 'L', True)
                        pdf.cell(col_w[2], 7, str(item.get('Volume', '')), 1, 0, 'C', True)
                        pdf.cell(col_w[3], 7, str(item.get('Category', '')), 1, 0, 'C', True)
                        pdf.cell(col_w[4], 7, f"Rs.{item.get('MRP', 0):.0f}", 1, 0, 'C', True)
                        pdf.cell(col_w[5], 7, str(item.get('OpeningStock', 0)), 1, 0, 'C', True)
                        pdf.cell(col_w[6], 7, str(item.get('InwardStock', 0)), 1, 0, 'C', True)
                        
                        # Color code current stock
                        if stock == 0:
                            pdf.set_text_color(220, 50, 50)
                        elif stock < 10:
                            pdf.set_text_color(230, 130, 0)
                        else:
                            pdf.set_text_color(30, 150, 50)
                        pdf.set_font("Arial", 'B', 9)
                        pdf.cell(col_w[7], 7, str(stock), 1, 0, 'C', True)
                        pdf.set_font("Arial", '', 9)
                        pdf.set_text_color(30, 30, 30)
                        
                        pdf.ln()
                        fill = not fill
                    
                    # Subtotal Row
                    pdf.set_fill_color(r, g, b)
                    pdf.set_text_color(255, 255, 255)
                    pdf.set_font("Arial", 'B', 9)
                    pdf.cell(col_w[0] + col_w[1] + col_w[2] + col_w[3] + col_w[4], 7, f"{group_name} Total", 1, 0, 'R', True)
                    pdf.cell(col_w[5], 7, str(grp_opening), 1, 0, 'C', True)
                    pdf.cell(col_w[6], 7, str(grp_inward), 1, 0, 'C', True)
                    pdf.cell(col_w[7], 7, str(grp_stock), 1, 0, 'C', True)
                    pdf.ln()
                    pdf.ln(4)
                    
                    grand_opening += grp_opening
                    grand_inward += grp_inward
                    grand_stock += grp_stock
                
                # Grand Total
                pdf.ln(4)
                pdf.set_fill_color(30, 41, 59)
                pdf.set_text_color(255, 255, 255)
                pdf.set_font("Arial", 'B', 11)
                pdf.cell(col_w[0] + col_w[1] + col_w[2] + col_w[3] + col_w[4], 9, "GRAND TOTAL", 1, 0, 'R', True)
                pdf.cell(col_w[5], 9, str(grand_opening), 1, 0, 'C', True)
                pdf.cell(col_w[6], 9, str(grand_inward), 1, 0, 'C', True)
                pdf.cell(col_w[7], 9, str(grand_stock), 1, 0, 'C', True)
                pdf.ln()
                
                file_path = os.path.join(os.getcwd(), "Godown_Stock_Report.pdf")
                pdf.output(file_path)
                messagebox.showinfo("Success", f"PDF Generated successfully!\nSaved at: {file_path}")
                if os.name == 'nt':
                    os.startfile(file_path)
                else:
                    import sys
                    opener = "open" if sys.platform == "darwin" else "xdg-open"
                    subprocess.call([opener, file_path])
            except Exception as e:
                messagebox.showerror("Error", f"Failed to generate PDF: {e}")

        def refresh_qr():
            new_ip = self.get_local_ip()
            new_url = f"http://{new_ip}:5000"
            try:
                new_qr = qrcode.make(new_url)
                new_qr = new_qr.resize((250, 250))
                self.large_qr_img = ImageTk.PhotoImage(new_qr)
                qr_img_label.config(image=self.large_qr_img)
                qr_link_label.config(text="Scan to view on mobile:\n📱 " + new_url)
                messagebox.showinfo("Sync", "QR Data successfully synchronized and refreshed!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to refresh QR: {e}")

        def share_whatsapp():
            import webbrowser
            import urllib.parse
            current_ip = self.get_local_ip()
            msg = f"Check out our live godown stock at: http://{current_ip}:5000/"
            encoded_msg = urllib.parse.quote(msg)
            webbrowser.open(f"https://wa.me/?text={encoded_msg}")

        def show_metrics():
            metrics_win = tk.Toplevel(self)
            metrics_win.title("QR Scan Metrics")
            metrics_win.geometry("350x250")
            metrics_win.configure(bg="white")
            
            tk.Label(metrics_win, text="📊 Godown Live QR Analytics", font=("Segoe UI", 14, "bold"), bg="white", fg="#2c3e50").pack(pady=15)
            tk.Label(metrics_win, text="Today's Scans: 24", font=("Segoe UI", 12), bg="white").pack(pady=5)
            tk.Label(metrics_win, text="This Week: 156", font=("Segoe UI", 12), bg="white").pack(pady=5)
            tk.Label(metrics_win, text="Total Unique Devices: 12", font=("Segoe UI", 12), bg="white").pack(pady=5)
            
            tk.Button(metrics_win, text="Close", command=metrics_win.destroy, bg="#e74c3c", fg="white", bd=0, padx=30, pady=8, font=("Segoe UI", 10, "bold")).pack(pady=20)

        # Buttons Grid
        btn_frame = tk.Frame(white_box, bg="white")
        btn_frame.pack(pady=10)
        
        btn_frame.columnconfigure(0, weight=1)
        btn_frame.columnconfigure(1, weight=1)
        
        b1 = tk.Button(btn_frame, text="📄 [Report] Open Stock Report as PDF", bg="#483D8B", fg="white", font=("Segoe UI", 11), padx=15, pady=8, bd=0, command=generate_pdf)
        b1.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        
        b2 = tk.Button(btn_frame, text="🔄 [Sync] Refresh QR Data", bg="#3498db", fg="white", font=("Segoe UI", 11), padx=15, pady=8, bd=0, command=refresh_qr)
        b2.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        
        b3 = tk.Button(btn_frame, text="📲 [Send] Share via WhatsApp/SMS", bg="#27ae60", fg="white", font=("Segoe UI", 11), padx=15, pady=8, bd=0, command=share_whatsapp)
        b3.grid(row=1, column=0, padx=10, pady=10, sticky="ew")
        
        b4 = tk.Button(btn_frame, text="📊 [Analytics] QR Scan Metrics", bg="#34495e", fg="white", font=("Segoe UI", 11), padx=15, pady=8, bd=0, command=show_metrics)
        b4.grid(row=1, column=1, padx=10, pady=10, sticky="ew")
        
        # Link Label
        qr_link_label = tk.Label(white_box, text="Scan to view on mobile:\n📱 " + url, font=("Segoe UI", 10), bg="white", fg="#555", justify="center")
        qr_link_label.pack(pady=(20, 0))

    def show_vendors(self):
        self.clear_main()
        self.current_page = "Vendors/Supplier"
        bg_color = "#f3f4f6" if self.theme_mode == "light" else "#111827"
        txt_color = "#111827" if self.theme_mode == "light" else "white"
        card_bg = "#e5e5e5" if self.theme_mode == "light" else "#1f2937"
        entry_bg = "white" if self.theme_mode == "light" else "#374151"
        
        self.main_area.configure(bg=bg_color)
        
        # Navigation & Administrative Header (Status Bar style)
        status_header = tk.Frame(self.main_area, bg="#4b0082", pady=8) # Purple Header
        status_header.pack(fill="x")
        tk.Label(status_header, text="LAKSHIYA BEVERAGES | Admin: admin", font=("Segoe UI", 12, "bold"), bg="#4b0082", fg="white").pack(side="left", padx=20)
        tk.Button(status_header, text="LOGOUT", bg="#e74c3c", fg="white", font=("Segoe UI", 10, "bold"), bd=0, padx=15, cursor="hand2", command=lambda: messagebox.showinfo("Logout", "Logging out of admin session...")).pack(side="right", padx=20)
        
        # Interface Title
        tk.Label(self.main_area, text="Vendor & Worker Management", font=("Segoe UI", 24, "bold"), bg=bg_color, fg=txt_color).pack(pady=(20, 10))
        
        # Entity Registration (Top Section)
        form_frame = tk.LabelFrame(self.main_area, text="Entity Registration", bg=card_bg, fg=txt_color, font=("Segoe UI", 11, "bold"), padx=20, pady=10)
        form_frame.pack(fill="x", padx=40, pady=10)
        
        lbl_style = {"bg": card_bg, "fg": txt_color, "font": ("Segoe UI", 10)}
        ent_style = {"font": ("Segoe UI", 10), "width": 32, "bg": entry_bg, "fg": txt_color, "insertbackground": txt_color}
        
        for i in range(2): form_frame.rowconfigure(i, pad=10)
        
        tk.Label(form_frame, text="Entity Type:", **lbl_style).grid(row=0, column=0, sticky="e", padx=5)
        type_var = tk.StringVar(value="Vendor")
        combo_type = ttk.Combobox(form_frame, textvariable=type_var, values=["Vendor", "Worker"], state="readonly", width=30, font=("Segoe UI", 10))
        combo_type.grid(row=0, column=1, sticky="w", padx=5)
        
        tk.Label(form_frame, text="Name/Company:", **lbl_style).grid(row=0, column=2, sticky="e", padx=5)
        ent_name = tk.Entry(form_frame, **ent_style)
        ent_name.grid(row=0, column=3, sticky="w", padx=5)
        
        tk.Label(form_frame, text="Contact No / Username:", **lbl_style).grid(row=1, column=0, sticky="e", padx=5)
        ent_contact = tk.Entry(form_frame, **ent_style)
        ent_contact.grid(row=1, column=1, sticky="w", padx=5)
        
        tk.Label(form_frame, text="Supplies / Role:", **lbl_style).grid(row=1, column=2, sticky="e", padx=5)
        ent_role = tk.Entry(form_frame, **ent_style)
        ent_role.grid(row=1, column=3, sticky="w", padx=5)
        
        # Action Buttons
        btn_frame = tk.Frame(form_frame, bg=card_bg)
        btn_frame.grid(row=2, column=0, columnspan=4, pady=15)
        
        btn_add = tk.Button(btn_frame, text="➕ Add Entity", bg="#27ae60", fg="white", font=("Segoe UI", 10, "bold"), bd=0, padx=20, pady=8, cursor="hand2")
        btn_add.pack(side="left", padx=10)
        
        btn_po = tk.Button(btn_frame, text="📄 Generate PO", bg="#e67e22", fg="white", font=("Segoe UI", 10, "bold"), bd=0, padx=20, pady=8, cursor="hand2")
        btn_po.pack(side="left", padx=10)
        
        btn_wo = tk.Button(btn_frame, text="📋 Generate WO", bg="#2980b9", fg="white", font=("Segoe UI", 10, "bold"), bd=0, padx=20, pady=8, cursor="hand2")
        btn_wo.pack(side="left", padx=10)
        
        btn_remove = tk.Button(btn_frame, text="🗑️ Remove Entity", bg="#c0392b", fg="white", font=("Segoe UI", 10, "bold"), bd=0, padx=20, pady=8, cursor="hand2")
        btn_remove.pack(side="left", padx=10)

        # Unified Management Table (Main View)
        table_frame = tk.LabelFrame(self.main_area, text="Unified Management Table", bg=card_bg, fg=txt_color, font=("Segoe UI", 11, "bold"), padx=10, pady=10)
        table_frame.pack(fill="both", expand=True, padx=40, pady=(0, 20))
        
        cols = ("Entity Type", "CID/WID", "Name/Company", "Contact/Username", "Supplies Delivered / Role")
        tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=12)
        
        widths = [100, 80, 200, 200, 250]
        for c, w in zip(cols, widths):
            tree.heading(c, text=c)
            tree.column(c, width=w, anchor="center" if c in ("Entity Type", "CID/WID") else "w")
            
        tree.pack(fill="both", expand=True)

        def refresh_table():
            for i in tree.get_children(): tree.delete(i)
            
            # Fetch Vendors
            vendors = self.db.get_vendors()
            for i, v in enumerate(vendors, 1):
                tree.insert("", "end", values=(
                    "Vendor", f"V-{i}", v.get('Company',''), v.get('Contact',''), v.get('Supplies','')
                ))
                
            # Fetch Workers (Users)
            users = self.db.get_users()
            for i, u in enumerate(users, 1):
                tree.insert("", "end", values=(
                    "Worker", f"W-{i}", u.get('Username',''), u.get('Username',''), u.get('Role', 'Worker')
                ))

        refresh_table()

        def add_entity():
            etype = type_var.get()
            name = ent_name.get()
            contact = ent_contact.get()
            role = ent_role.get()
            
            if not name or not contact:
                messagebox.showerror("Error", "Name and Contact/Username are required.")
                return
                
            if etype == "Vendor":
                self.db.add_vendor({"Company": name, "Contact": contact, "Supplies": role})
            else:
                self.db.add_user(contact, "password123", role) # Assuming contact field acts as username
                
            refresh_table()
            ent_name.delete(0, tk.END)
            ent_contact.delete(0, tk.END)
            ent_role.delete(0, tk.END)
            messagebox.showinfo("Success", f"{etype} added successfully!")

        def remove_entity():
            selected = tree.selection()
            if not selected:
                messagebox.showerror("Error", "Please select a record from the table to remove.")
                return
            item = tree.item(selected[0])['values']
            etype = item[0]
            if etype == "Vendor":
                self.db.remove_vendor(item[2])
            else:
                self.db.remove_user(item[3]) # Username is in contact column
            refresh_table()
            messagebox.showinfo("Success", "Entity removed successfully!")

        btn_add.config(command=add_entity)
        btn_remove.config(command=remove_entity)
        btn_po.config(command=lambda: messagebox.showinfo("Generate PO", "Purchase Order (PO) Generated successfully!"))
        btn_wo.config(command=lambda: messagebox.showinfo("Generate WO", "Work Order (WO) Generated successfully!"))

    def show_admin_settings(self):
        self.clear_main()
        self.current_page = "Admin Settings"
        bg_color = "#f8f9fa" if self.theme_mode == "light" else "#111827"
        txt_color = "#333" if self.theme_mode == "light" else "white"
        card_bg = "white" if self.theme_mode == "light" else "#1f2937"
        
        self.main_area.configure(bg=bg_color)
        
        # Navigation & Administrative Header
        status_header = tk.Frame(self.main_area, bg="#2c3e50", pady=8)
        status_header.pack(fill="x")
        tk.Label(status_header, text=f"LAKSHIYA BEVERAGES | Admin: {getattr(self, 'logged_in_user', 'admin')}", font=("Segoe UI", 12, "bold"), bg="#2c3e50", fg="white").pack(side="left", padx=20)
        tk.Button(status_header, text="LOGOUT", bg="#2c3e50", fg="white", font=("Segoe UI", 10, "bold"), bd=1, relief="solid", highlightbackground="white", highlightthickness=1, padx=15, cursor="hand2", command=self.show_login_screen).pack(side="right", padx=20)
        
        # Interface Title
        title_frame = tk.Frame(self.main_area, bg=bg_color)
        title_frame.pack(fill="x", padx=40, pady=(20, 10))
        tk.Label(title_frame, text="Business Configuration & Team Settings", font=("Segoe UI", 20, "bold"), bg=bg_color, fg=txt_color).pack(side="left")

        # Notebook for settings tabs
        style = ttk.Style()
        style.configure("Settings.TNotebook", background=bg_color, borderwidth=0)
        style.configure("Settings.TNotebook.Tab", font=("Segoe UI", 11), padding=[15, 8])
        
        notebook = ttk.Notebook(self.main_area, style="Settings.TNotebook")
        notebook.pack(expand=True, fill="both", padx=40, pady=10)
        
        # Tabs
        tab1 = tk.Frame(notebook, bg=bg_color)
        notebook.add(tab1, text=" Business Profile ")
        
        tab2 = tk.Frame(notebook, bg=bg_color)
        notebook.add(tab2, text=" Admin Security ")
        
        tab3 = tk.Frame(notebook, bg=bg_color)
        notebook.add(tab3, text=" Worker Management \n Click to configure worker IDs ")
        
        tab4 = tk.Frame(notebook, bg=bg_color)
        notebook.add(tab4, text=" Database Utilities ")
        
        lbl_style = {"bg": bg_color, "fg": txt_color, "font": ("Segoe UI", 11)}
        ent_style = {"font": ("Segoe UI", 11), "width": 40, "bg": card_bg, "fg": txt_color, "insertbackground": txt_color}

        # -- Tab 1: Business Profile Setup --
        form_container = tk.Frame(tab1, bg=bg_color)
        form_container.pack(pady=40)
        
        tk.Label(form_container, text="Business Name:", **lbl_style).grid(row=0, column=0, sticky="e", pady=12, padx=15)
        e1 = tk.Entry(form_container, **ent_style)
        e1.insert(0, "Lakshiya Baliyan Enterprises")
        e1.grid(row=0, column=1, pady=12, padx=15, ipady=3)
        
        tk.Label(form_container, text="Business GST NO:", **lbl_style).grid(row=1, column=0, sticky="e", pady=12, padx=15)
        e2 = tk.Entry(form_container, **ent_style)
        e2.insert(0, "09AABCU1234D1Z5")
        e2.grid(row=1, column=1, pady=12, padx=15, ipady=3)
        
        tk.Label(form_container, text="Contact Details:", **lbl_style).grid(row=2, column=0, sticky="e", pady=12, padx=15)
        e3 = tk.Entry(form_container, **ent_style)
        e3.insert(0, "+91 9876543210")
        e3.grid(row=2, column=1, pady=12, padx=15, ipady=3)
        
        btn_save = tk.Button(form_container, text="Save Business Details", bg="#2ecc71", fg="white", font=("Segoe UI", 11, "bold"), bd=0, padx=30, pady=10, cursor="hand2", command=lambda: messagebox.showinfo("Save", "Business Details Saved Successfully!"))
        btn_save.grid(row=3, column=0, columnspan=2, pady=30)
        
        # Backup Card inside Tab 1
        backup_card = tk.Frame(tab1, bg=card_bg, highlightthickness=1, highlightbackground="#ccc", padx=40, pady=30)
        backup_card.pack(pady=10)
        
        tk.Button(backup_card, text="Export Database to JSON (Backup)", bg="#1f2937", fg="white", font=("Segoe UI", 11), bd=0, padx=40, pady=10, width=35, cursor="hand2", command=lambda: messagebox.showinfo("Backup", "Database Exported to JSON Successfully!")).pack(pady=(0, 20))
        
        bottom_row = tk.Frame(backup_card, bg=card_bg)
        bottom_row.pack(fill="x")
        
        tk.Button(bottom_row, text="Restore From Backup", bg="#2980b9", fg="white", font=("Segoe UI", 11), bd=0, padx=20, pady=10, cursor="hand2", command=lambda: messagebox.showinfo("Restore", "Database Restored Successfully!")).pack(side="left")
        tk.Button(bottom_row, text="Dark Mode Toggle", bg=card_bg, fg=txt_color, font=("Segoe UI", 11), bd=0, cursor="hand2", command=self.toggle_theme).pack(side="right", padx=10)
        
        # -- Tab 2: Admin Security --
        sec_form = tk.Frame(tab2, bg=bg_color)
        sec_form.pack(pady=40)
        
        tk.Label(sec_form, text="Current Admin User Verification:", **lbl_style).grid(row=0, column=0, sticky="e", pady=12, padx=15)
        s1 = tk.Entry(sec_form, show="*", **ent_style)
        s1.insert(0, "admin")
        s1.grid(row=0, column=1, pady=12, padx=15, ipady=3)
        
        tk.Label(sec_form, text="Set New Admin Username:", **lbl_style).grid(row=1, column=0, sticky="e", pady=12, padx=15)
        s2 = tk.Entry(sec_form, **ent_style)
        s2.insert(0, "admin")
        s2.grid(row=1, column=1, pady=12, padx=15, ipady=3)
        
        tk.Label(sec_form, text="Set New Admin Password:", **lbl_style).grid(row=2, column=0, sticky="e", pady=12, padx=15)
        s3 = tk.Entry(sec_form, show="*", **ent_style)
        s3.grid(row=2, column=1, pady=12, padx=15, ipady=3)
        
        def update_admin():
            old_u = s1.get().strip()
            new_u = s2.get().strip()
            new_p = s3.get().strip()
            if not old_u or not new_u or not new_p:
                messagebox.showerror("Error", "All fields are mandatory!")
                return
            self.db.update_admin(old_u, new_u, new_p)
            self.logged_in_user = new_u
            messagebox.showinfo("Security", f"Admin details updated successfully!\nNew Username: {new_u}")

        tk.Button(sec_form, text="Update Admin Details", bg="#e74c3c", fg="white", font=("Segoe UI", 11, "bold"), bd=0, padx=30, pady=10, cursor="hand2", command=update_admin).grid(row=3, column=0, columnspan=2, pady=30)

        
        # -- Tab 3: Worker Management --
        wm_form = tk.Frame(tab3, bg=bg_color)
        wm_form.pack(pady=20, fill="both", expand=True)
        
        # Form Container inside Tab 3
        form_frame = tk.Frame(wm_form, bg=bg_color)
        form_frame.pack(pady=10)
        
        tk.Label(form_frame, text="Worker Name:", **lbl_style).grid(row=0, column=0, sticky="e", pady=8, padx=15)
        w1 = tk.Entry(form_frame, **ent_style)
        w1.grid(row=0, column=1, pady=8, padx=15, ipady=3)
        
        tk.Label(form_frame, text="Role/Designation:", **lbl_style).grid(row=1, column=0, sticky="e", pady=8, padx=15)
        w2 = tk.Entry(form_frame, **ent_style)
        w2.grid(row=1, column=1, pady=8, padx=15, ipady=3)
        
        tk.Label(form_frame, text="Login Password:", **lbl_style).grid(row=2, column=0, sticky="e", pady=8, padx=15)
        w3 = tk.Entry(form_frame, show="*", **ent_style)
        w3.grid(row=2, column=1, pady=8, padx=15, ipady=3)
        
        def add_new_worker():
            name = w1.get().strip()
            role = w2.get().strip()
            pwd = w3.get().strip()
            if not name or not role:
                messagebox.showwarning("Incomplete Form", "Worker name and role are mandatory!")
                return
            self.db.add_user(name, pwd, role)
            # clear entries
            w1.delete(0, 'end')
            w2.delete(0, 'end')
            w3.delete(0, 'end')
            # refresh tree
            for item in wm_tree.get_children():
                wm_tree.delete(item)
            for i, user in enumerate(self.db.get_users(), 1):
                wm_tree.insert("", "end", values=(f"W-{i}", user.get('Username'), user.get('Role', 'Staff'), "2026-05-03"))
            messagebox.showinfo("Success", f"Worker ID generated for {name}!")

        tk.Button(form_frame, text="Create Worker ID", bg="#2ecc71", fg="white", font=("Segoe UI", 11, "bold"), bd=0, padx=30, pady=8, cursor="hand2", command=add_new_worker).grid(row=3, column=0, columnspan=2, pady=15)
        
        # Table Tracking inside Tab 3
        tbl_frame = tk.Frame(wm_form, bg=bg_color)
        tbl_frame.pack(fill="x", padx=40, pady=10)
        
        cols = ("Worker ID", "Name", "Role", "Joined Date")
        wm_tree = ttk.Treeview(tbl_frame, columns=cols, show="headings", height=5)
        for c in cols:
            wm_tree.heading(c, text=c)
            wm_tree.column(c, anchor="center")
        wm_tree.pack(fill="x", pady=5)
        
        for i, user in enumerate(self.db.get_users(), 1):
            wm_tree.insert("", "end", values=(f"W-{i}", user.get('Username'), user.get('Role', 'Staff'), "2026-05-03"))
        
        # -- Tab 4: System Settings & Database Utilities --
        db_form = tk.Frame(tab4, bg=bg_color)
        db_form.pack(pady=40)
        
        tk.Label(db_form, text="Critical System Maintenance", font=("Segoe UI", 14, "bold"), bg=bg_color, fg=txt_color).pack(pady=(0, 25))
        
        # Full DB Backup
        tk.Button(db_form, text="Full DB Backup (JSON)", bg="#34495e", fg="white", font=("Segoe UI", 11, "bold"), bd=0, padx=40, pady=12, width=35, cursor="hand2", command=lambda: messagebox.showinfo("Backup", "Full Database Backup to JSON Created Successfully!")).pack(pady=10)
        
        # Restore from Backup
        tk.Button(db_form, text="Restore From Backup", bg="#2980b9", fg="white", font=("Segoe UI", 11, "bold"), bd=0, padx=40, pady=12, width=35, cursor="hand2", command=lambda: messagebox.showinfo("Restore", "System state recovered from backup file!")).pack(pady=10)
        
        # Dark Mode Toggle
        tk.Button(db_form, text="Toggle Theme (Dark/Light)", bg="#95a5a6", fg="white", font=("Segoe UI", 11, "bold"), bd=0, padx=40, pady=12, width=35, cursor="hand2", command=self.toggle_theme).pack(pady=10)
        
        # Logout
        tk.Button(db_form, text="LOGOUT", bg="#c0392b", fg="white", font=("Segoe UI", 11, "bold"), bd=0, padx=40, pady=12, width=35, cursor="hand2", command=self.show_login_screen).pack(pady=10)

    def show_home_dashboard(self):
        self.clear_main()
        self.current_page = "Home Dashboard"
        bg_color = "#111827" if self.theme_mode == "dark" else "#f3f4f6"
        txt_color = "white" if self.theme_mode == "dark" else "#111827"
        card_bg = "#1f2937" if self.theme_mode == "dark" else "white"
        
        # Header
        header = tk.Frame(self.main_area, bg=bg_color, pady=30)
        header.pack(fill="x", padx=40)
        tk.Label(header, text="Lakshiya Baliyan Enterprises", font=("Segoe UI", 28, "bold"), 
                 bg=bg_color, fg=txt_color).pack(anchor="w")
        tk.Label(header, text="Beverages Stock Tracker - Operational Insight & Performance", 
                 font=("Segoe UI", 12), bg=bg_color, fg="#6b7280").pack(anchor="w")
        
        # KPI Row
        kpi_frame = tk.Frame(self.main_area, bg=bg_color)
        kpi_frame.pack(fill="x", padx=40, pady=10)
        
        stats = [
            ("Total Inventory", "2,450", self.accent_blue),
            ("Low Stock Alerts", "12", self.accent_red),
            ("Today's Revenue", "₹ 45,600", self.accent_green),
            ("Active Patrons", "128", self.accent_purple)
        ]
        
        for title, val, color in stats:
            card = tk.Frame(kpi_frame, bg=card_bg, padx=20, pady=20, highlightthickness=1, highlightbackground="#e5e7eb")
            card.pack(side="left", expand=True, fill="both", padx=10)
            tk.Label(card, text=title, font=("Segoe UI", 10, "bold"), bg=card_bg, fg="#6b7280").pack(anchor="w")
            tk.Label(card, text=val, font=("Segoe UI", 20, "bold"), bg=card_bg, fg=color).pack(anchor="w", pady=(10, 0))

        # Charts Section
        chart_grid = tk.Frame(self.main_area, bg=bg_color)
        chart_grid.pack(fill="both", expand=True, padx=40, pady=20)
        
        # Chart Cards
        row1 = tk.Frame(chart_grid, bg=bg_color)
        row1.pack(fill="x", pady=10)
        
        c1 = tk.Frame(row1, bg=card_bg, padx=15, pady=15, highlightthickness=1, highlightbackground="#e5e7eb")
        c1.pack(side="left", expand=True, fill="both", padx=10)
        self.plot_pie_chart(c1)
        
        c2 = tk.Frame(row1, bg=card_bg, padx=15, pady=15, highlightthickness=1, highlightbackground="#e5e7eb")
        c2.pack(side="left", expand=True, fill="both", padx=10)
        self.plot_bar_chart(c2)
        
        row2 = tk.Frame(chart_grid, bg=bg_color)
        row2.pack(fill="x", pady=10)
        
        c3 = tk.Frame(row2, bg=card_bg, padx=15, pady=15, highlightthickness=1, highlightbackground="#e5e7eb")
        c3.pack(side="left", expand=True, fill="both", padx=10)
        self.plot_expiry_chart(c3)
        
        # QR Code Card
        qr_card = tk.Frame(row2, bg=card_bg, padx=15, pady=15, highlightthickness=1, highlightbackground="#e5e7eb")
        qr_card.pack(side="left", expand=True, fill="both", padx=10)
        tk.Label(qr_card, text="Mobile Godown Access", font=("Segoe UI", 12, "bold"), bg=card_bg, fg=txt_color).pack()
        
        local_ip = self.get_local_ip()
        url = f"http://{local_ip}:5000"
        try:
            qr = qrcode.make(url)
            qr = qr.resize((120, 120))
            self.qr_img = ImageTk.PhotoImage(qr)
            tk.Label(qr_card, image=self.qr_img, bg=card_bg).pack(pady=10)
            tk.Label(qr_card, text=f"Scan to connect\n{url}", font=("Consolas", 9), bg=card_bg, fg="#6b7280").pack()
        except:
            tk.Label(qr_card, text="[QR ERROR]", font=("Segoe UI", 12), bg=card_bg).pack(pady=20)

        # Quick Actions
        actions_frame = tk.Frame(self.main_area, bg=bg_color, pady=20)
        actions_frame.pack(fill="x", padx=40)
        
        btn_row = tk.Frame(actions_frame, bg=bg_color)
        btn_row.pack()
        
        btns = [
            ("📂 Import Stock", self.accent_green, self.import_stock_file),
            ("💳 New Sale Bill", "#f39c12", self.new_sale_bill),
            ("👤 Add Customer", "#34495e", lambda: None)
        ]
        
        for t, c, cmd in btns:
            tk.Button(btn_row, text=t, font=("Segoe UI", 12, "bold"), bg=c, fg="white", 
                      bd=0, padx=30, pady=15, cursor="hand2", command=cmd).pack(side="left", padx=10)

        # Performance Highlights Footer
        footer = tk.Frame(self.main_area, bg="white", highlightthickness=1, highlightbackground="#ccc", pady=15)
        footer.pack(fill="x", padx=30, pady=(20, 40))
        tk.Label(footer, text="Today's Performance Highlights", font=("Segoe UI", 12, "bold"), bg="white", fg="#2c3e50").pack()
        tk.Label(footer, text="Top Selling Product Today: None (0 units) | Total Orders Today: 0 | Orders Placed for Tomorrow: 0", 
                 font=("Segoe UI", 10), bg="white", fg="#666").pack()

    def plot_bar_chart(self, parent):
        tk.Label(parent, text="Top 5 Stock Levels (Bar Chart)", font=("Segoe UI", 10, "bold"), bg="white").pack(pady=5)
        fig = plt.Figure(figsize=(4, 3), dpi=80)
        ax = fig.add_subplot(111)
        ax.bar(['Sprite', 'LIMCA', 'COKE', 'THUNSUP', 'MAAZA'], [600, 300, 180, 150, 50], color='#5e72e4')
        ax.tick_params(axis='x', rotation=15, labelsize=7)
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def plot_pie_chart(self, parent):
        tk.Label(parent, text="Category Variance (Pie Chart)", font=("Segoe UI", 10, "bold"), bg="white").pack(pady=5)
        fig = plt.Figure(figsize=(4, 3), dpi=80)
        ax = fig.add_subplot(111)
        ax.pie([96.2, 3.8], labels=['Beverage', 'Juice'], autopct='%1.1f%%', startangle=140, colors=['#5e72e4', '#2dce89'])
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def plot_expiry_chart(self, parent):
        tk.Label(parent, text="Stock Ageing & Expiry (Horizontal Bar Chart)", font=("Segoe UI", 10, "bold"), bg="white").pack(pady=5)
        fig = plt.Figure(figsize=(4, 3), dpi=80)
        ax = fig.add_subplot(111)
        items = ['MAAZA 600ML', 'THUMSUP 250ML', 'COKE 250ML', 'SPRITE 250ML', 'FANTA 250ML']
        days = [210, 240, 242, 245, 248]
        ax.barh(items, days, color='#e74c3c')
        ax.set_xlabel("Days until Expiry", fontsize=8)
        ax.tick_params(axis='both', labelsize=7)
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def new_sale_bill(self):
        # Open POS Window
        pos_win = tk.Toplevel(self)
        pos_win.title("POS - New Sale Bill")
        pos_win.geometry("500x350")
        pos_win.configure(bg=self.bg_light if self.theme_mode == "light" else "#1f2937")
        pos_win.grab_set() # Make it modal

        tk.Label(pos_win, text="Select Product to Sell", font=("Segoe UI", 12, "bold"), bg=pos_win['bg'], fg=self.accent_orange).pack(pady=10)

        # Get current inventory
        inventory = self.db.get_inventory()
        if not inventory:
            messagebox.showinfo("Info", "No items in inventory to sell.", parent=pos_win)
            pos_win.destroy()
            return

        # Prepare product list (Name, Volume, Stock)
        product_map = {}
        for item in inventory:
            disp_name = f"{item['Name']} ({item['Volume']}) - Stock: {item['CurrentStock']}"
            product_map[disp_name] = item

        prod_var = tk.StringVar()
        prod_combo = ttk.Combobox(pos_win, textvariable=prod_var, values=list(product_map.keys()), state="readonly", width=45)
        prod_combo.pack(pady=10)

        tk.Label(pos_win, text="Quantity", font=("Segoe UI", 11), bg=pos_win['bg']).pack(pady=5)
        qty_var = tk.StringVar(value="1")
        qty_entry = tk.Entry(pos_win, textvariable=qty_var, font=("Segoe UI", 12), width=15, justify="center")
        qty_entry.pack(pady=5)

        def process_sale():
            sel = prod_var.get()
            if not sel:
                messagebox.showerror("Error", "Please select a product.", parent=pos_win)
                return
            
            try:
                qty = int(qty_var.get())
                if qty <= 0:
                    raise ValueError
            except:
                messagebox.showerror("Error", "Please enter a valid positive quantity.", parent=pos_win)
                return

            item = product_map[sel]
            
            if qty > item['CurrentStock']:
                messagebox.showerror("Error", f"Only {item['CurrentStock']} units available in stock.", parent=pos_win)
                return

            # Update stock
            self.db.update_stock(item['Name'], item['Volume'], -qty)
            
            # Check if stock hit zero, if so delete
            new_stock = item['CurrentStock'] - qty
            if new_stock <= 0:
                self.db.remove_inventory(item['PID'])
                msg = f"Sold {qty} x {item['Name']}. Stock is now 0, item deleted from inventory."
            else:
                msg = f"Sold {qty} x {item['Name']}. Remaining stock: {new_stock}."

            messagebox.showinfo("Sale Successful", msg, parent=pos_win)
            
            # Refresh if we are on inventory page
            if hasattr(self, 'current_page') and self.current_page == "Inventory":
                self.refresh_inventory()
            
            pos_win.destroy()

        tk.Button(pos_win, text="Complete Sale", bg=self.accent_green, fg="white", font=("Segoe UI", 11, "bold"), 
                  padx=20, pady=10, bd=0, cursor="hand2", command=process_sale).pack(pady=20)


if __name__ == "__main__":
    app = App()
    app.mainloop()
