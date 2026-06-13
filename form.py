"""
Vehicle Rental Management System
--------------------------------
A complete Tkinter desktop application for managing vehicle inventory,
rentals, returns, and transaction logs.

Requirements:
    - Python 3.x
    - Built-in libraries only: tkinter, json, os, uuid, datetime

Run:
    python vehicle_rental_management.py
"""

import json
import os
import uuid
from datetime import datetime
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk


APP_TITLE = "Vehicle Rental Management System"
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vehicle_rental_data")
VEHICLES_FILE = os.path.join(DATA_DIR, "vehicles.json")
RENTALS_FILE = os.path.join(DATA_DIR, "active_rentals.json")
LOGS_FILE = os.path.join(DATA_DIR, "transaction_logs.json")


class RentalDataStore:
    """Small JSON-backed persistence layer for vehicles, rentals, and logs."""

    def __init__(self):
        os.makedirs(DATA_DIR, exist_ok=True)
        self._ensure_file(VEHICLES_FILE, [])
        self._ensure_file(RENTALS_FILE, {})
        self._ensure_file(LOGS_FILE, [])

    @staticmethod
    def _ensure_file(path, default_value):
        if not os.path.exists(path):
            with open(path, "w", encoding="utf-8") as file:
                json.dump(default_value, file, indent=2)

    @staticmethod
    def _load(path, default_value):
        try:
            with open(path, "r", encoding="utf-8") as file:
                return json.load(file)
        except (json.JSONDecodeError, FileNotFoundError):
            return default_value

    @staticmethod
    def _save(path, value):
        with open(path, "w", encoding="utf-8") as file:
            json.dump(value, file, indent=2)

    def get_vehicles(self):
        return self._load(VEHICLES_FILE, [])

    def save_vehicles(self, vehicles):
        self._save(VEHICLES_FILE, vehicles)

    def get_rentals(self):
        return self._load(RENTALS_FILE, {})

    def save_rentals(self, rentals):
        self._save(RENTALS_FILE, rentals)

    def get_logs(self):
        return self._load(LOGS_FILE, [])

    def save_logs(self, logs):
        self._save(LOGS_FILE, logs)

    def add_log(self, action, vehicle, customer_name="", customer_phone="", duration="", amount=""):
        logs = self.get_logs()
        vehicles = self.get_vehicles()
        available = sum(1 for item in vehicles if item["status"] == "Available")
        rented = sum(1 for item in vehicles if item["status"] == "Rented")

        logs.append(
            {
                "log_id": str(uuid.uuid4())[:8].upper(),
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "action": action,
                "customer_name": customer_name,
                "customer_phone": customer_phone,
                "vehicle_id": vehicle.get("vehicle_id", ""),
                "vehicle_type": vehicle.get("vehicle_type", ""),
                "brand_model": vehicle.get("brand_model", ""),
                "license_plate": vehicle.get("license_plate", ""),
                "duration_days": duration,
                "amount": amount,
                "vehicle_status": vehicle.get("status", ""),
                "fleet_snapshot": f"Available: {available}, Rented: {rented}, Total: {len(vehicles)}",
            }
        )
        self.save_logs(logs)


class VehicleRentalApp(tk.Tk):
    """Main Tkinter application."""

    def __init__(self):
        super().__init__()
        self.store = RentalDataStore()
        self.title(APP_TITLE)
        self.geometry("1180x720")
        self.minsize(1060, 660)
        self.configure(bg="#111827")

        self.colors = {
            "bg": "#111827",
            "panel": "#1f2937",
            "panel_alt": "#f8fafc",
            "text": "#111827",
            "muted": "#64748b",
            "accent": "#2563eb",
            "accent_dark": "#1d4ed8",
            "danger": "#dc2626",
            "success": "#16a34a",
            "border": "#cbd5e1",
            "white": "#ffffff",
        }

        self._configure_styles()
        self._build_layout()
        self.refresh_all()

    def _configure_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure(
            "TNotebook",
            background=self.colors["bg"],
            borderwidth=0,
        )
        style.configure(
            "TNotebook.Tab",
            padding=(18, 10),
            font=("Segoe UI", 10, "bold"),
            background="#334155",
            foreground="#e5e7eb",
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", self.colors["accent"])],
            foreground=[("selected", self.colors["white"])],
        )
        style.configure("TFrame", background=self.colors["panel_alt"])
        style.configure("Panel.TFrame", background=self.colors["panel_alt"], relief="flat")
        style.configure("Header.TLabel", font=("Segoe UI", 20, "bold"), background=self.colors["panel_alt"], foreground=self.colors["text"])
        style.configure("Subtle.TLabel", font=("Segoe UI", 10), background=self.colors["panel_alt"], foreground=self.colors["muted"])
        style.configure("Field.TLabel", font=("Segoe UI", 10, "bold"), background=self.colors["panel_alt"], foreground=self.colors["text"])
        style.configure("StatTitle.TLabel", font=("Segoe UI", 10, "bold"), background=self.colors["panel"], foreground="#cbd5e1")
        style.configure("StatValue.TLabel", font=("Segoe UI", 26, "bold"), background=self.colors["panel"], foreground=self.colors["white"])
        style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"), padding=(14, 8), background=self.colors["accent"], foreground=self.colors["white"])
        style.map("Primary.TButton", background=[("active", self.colors["accent_dark"])])
        style.configure("Danger.TButton", font=("Segoe UI", 10, "bold"), padding=(14, 8), background=self.colors["danger"], foreground=self.colors["white"])
        style.configure("Success.TButton", font=("Segoe UI", 10, "bold"), padding=(14, 8), background=self.colors["success"], foreground=self.colors["white"])
        style.configure("TEntry", padding=(8, 6), fieldbackground=self.colors["white"])
        style.configure("TCombobox", padding=(8, 6), fieldbackground=self.colors["white"])
        style.configure("Treeview", font=("Segoe UI", 9), rowheight=28, background=self.colors["white"], fieldbackground=self.colors["white"])
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"), background="#e2e8f0", foreground=self.colors["text"])

    def _build_layout(self):
        title_bar = tk.Frame(self, bg="#0f172a", height=70)
        title_bar.pack(fill="x")
        title_bar.pack_propagate(False)

        tk.Label(
            title_bar,
            text=APP_TITLE,
            bg="#0f172a",
            fg="#f8fafc",
            font=("Segoe UI", 22, "bold"),
        ).pack(side="left", padx=24)

        tk.Label(
            title_bar,
            text="JSON-backed fleet, rentals, and logs",
            bg="#0f172a",
            fg="#94a3b8",
            font=("Segoe UI", 10),
        ).pack(side="right", padx=24)

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=14, pady=14)

        self.dashboard_tab = ttk.Frame(self.notebook)
        self.rent_tab = ttk.Frame(self.notebook)
        self.return_tab = ttk.Frame(self.notebook)
        self.fleet_tab = ttk.Frame(self.notebook)
        self.logs_tab = ttk.Frame(self.notebook)

        self.notebook.add(self.dashboard_tab, text="Dashboard")
        self.notebook.add(self.rent_tab, text="Rent a Vehicle")
        self.notebook.add(self.return_tab, text="Return a Vehicle")
        self.notebook.add(self.fleet_tab, text="Fleet Management")
        self.notebook.add(self.logs_tab, text="View Logs")

        self._build_dashboard_tab()
        self._build_rent_tab()
        self._build_return_tab()
        self._build_fleet_tab()
        self._build_logs_tab()

    def _section_header(self, parent, title, subtitle):
        ttk.Label(parent, text=title, style="Header.TLabel").pack(anchor="w", padx=18, pady=(18, 2))
        ttk.Label(parent, text=subtitle, style="Subtle.TLabel").pack(anchor="w", padx=18, pady=(0, 14))

    def _make_tree(self, parent, columns, height=12):
        wrapper = ttk.Frame(parent)
        wrapper.pack(fill="both", expand=True, padx=18, pady=12)

        tree = ttk.Treeview(wrapper, columns=columns, show="headings", height=height)
        y_scroll = ttk.Scrollbar(wrapper, orient="vertical", command=tree.yview)
        x_scroll = ttk.Scrollbar(wrapper, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        for column in columns:
            tree.heading(column, text=column)
            tree.column(column, width=135, minwidth=90, anchor="center")

        tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")
        wrapper.rowconfigure(0, weight=1)
        wrapper.columnconfigure(0, weight=1)
        return tree

    def _build_dashboard_tab(self):
        self._section_header(
            self.dashboard_tab,
            "Dashboard",
            "Live summary of your vehicle inventory and rental activity.",
        )

        stats = ttk.Frame(self.dashboard_tab)
        stats.pack(fill="x", padx=18, pady=8)

        self.total_stat = self._stat_card(stats, "Total Vehicles", 0, 0)
        self.available_stat = self._stat_card(stats, "Available", 0, 1)
        self.rented_stat = self._stat_card(stats, "Rented", 0, 2)
        self.logs_stat = self._stat_card(stats, "Log Entries", 0, 3)

        columns = ("Vehicle ID", "Type", "Brand/Model", "License Plate", "Rate/Day", "Status")
        self.dashboard_tree = self._make_tree(self.dashboard_tab, columns, height=13)

    def _stat_card(self, parent, title, value, column):
        card = tk.Frame(parent, bg=self.colors["panel"], highlightthickness=1, highlightbackground="#334155")
        card.grid(row=0, column=column, sticky="ew", padx=6, ipady=16)
        parent.columnconfigure(column, weight=1)
        ttk.Label(card, text=title, style="StatTitle.TLabel").pack(anchor="w", padx=18, pady=(10, 0))
        value_label = ttk.Label(card, text=str(value), style="StatValue.TLabel")
        value_label.pack(anchor="w", padx=18, pady=(0, 10))
        return value_label

    def _build_rent_tab(self):
        self._section_header(
            self.rent_tab,
            "Rent a Vehicle",
            "Select an available vehicle and record the customer rental details.",
        )

        content = ttk.Frame(self.rent_tab)
        content.pack(fill="both", expand=True, padx=18)
        content.columnconfigure(0, weight=0)
        content.columnconfigure(1, weight=1)

        form = ttk.Frame(content)
        form.grid(row=0, column=0, sticky="nw", padx=(0, 18), pady=6)

        self.customer_name_var = tk.StringVar()
        self.customer_phone_var = tk.StringVar()
        self.rent_vehicle_id_var = tk.StringVar()
        self.duration_var = tk.StringVar()

        self._field(form, "Customer Name", self.customer_name_var, 0)
        self._field(form, "Customer Phone", self.customer_phone_var, 1)
        self._field(form, "Vehicle ID", self.rent_vehicle_id_var, 2)
        self._field(form, "Rental Duration (days)", self.duration_var, 3)

        ttk.Button(form, text="Rent Vehicle", style="Primary.TButton", command=self.rent_vehicle).grid(row=4, column=0, columnspan=2, sticky="ew", pady=(16, 6))
        ttk.Button(form, text="Clear Form", command=self.clear_rent_form).grid(row=5, column=0, columnspan=2, sticky="ew")

        list_area = ttk.Frame(content)
        list_area.grid(row=0, column=1, sticky="nsew")
        content.rowconfigure(0, weight=1)
        ttk.Label(list_area, text="Available Vehicles", style="Field.TLabel").pack(anchor="w")
        columns = ("Vehicle ID", "Type", "Brand/Model", "License Plate", "Rate/Day")
        self.available_tree = self._make_tree(list_area, columns, height=16)
        self.available_tree.bind("<<TreeviewSelect>>", self.select_available_vehicle)

    def _build_return_tab(self):
        self._section_header(
            self.return_tab,
            "Return a Vehicle",
            "Select a rented vehicle to calculate charges and close the rental.",
        )

        actions = ttk.Frame(self.return_tab)
        actions.pack(fill="x", padx=18, pady=4)
        ttk.Button(actions, text="Return Selected Vehicle", style="Success.TButton", command=self.return_vehicle).pack(side="left")
        self.return_total_label = ttk.Label(actions, text="Select a rented vehicle to preview total cost.", style="Subtle.TLabel")
        self.return_total_label.pack(side="left", padx=16)

        columns = ("Vehicle ID", "Type", "Brand/Model", "Customer", "Phone", "Days", "Rate/Day", "Estimated Total")
        self.rented_tree = self._make_tree(self.return_tab, columns, height=16)
        self.rented_tree.bind("<<TreeviewSelect>>", self.preview_return_total)

    def _build_fleet_tab(self):
        self._section_header(
            self.fleet_tab,
            "Fleet Management",
            "Add vehicles and monitor the full inventory.",
        )

        content = ttk.Frame(self.fleet_tab)
        content.pack(fill="both", expand=True, padx=18)
        content.columnconfigure(0, weight=0)
        content.columnconfigure(1, weight=1)

        form = ttk.Frame(content)
        form.grid(row=0, column=0, sticky="nw", padx=(0, 18), pady=6)

        self.vehicle_id_var = tk.StringVar()
        self.vehicle_type_var = tk.StringVar(value="Car")
        self.brand_model_var = tk.StringVar()
        self.license_plate_var = tk.StringVar()
        self.rate_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Available")

        self._field(form, "Vehicle ID", self.vehicle_id_var, 0)
        self._combo_field(form, "Type", self.vehicle_type_var, ["Car", "Bike"], 1)
        self._field(form, "Brand/Model", self.brand_model_var, 2)
        self._field(form, "License Plate", self.license_plate_var, 3)
        self._field(form, "Rental Rate per Day", self.rate_var, 4)
        self._combo_field(form, "Status", self.status_var, ["Available", "Rented"], 5)

        ttk.Button(form, text="Add Vehicle", style="Primary.TButton", command=self.add_vehicle).grid(row=6, column=0, columnspan=2, sticky="ew", pady=(16, 6))
        ttk.Button(form, text="Clear Form", command=self.clear_vehicle_form).grid(row=7, column=0, columnspan=2, sticky="ew")

        list_area = ttk.Frame(content)
        list_area.grid(row=0, column=1, sticky="nsew")
        content.rowconfigure(0, weight=1)
        ttk.Label(list_area, text="Complete Fleet", style="Field.TLabel").pack(anchor="w")
        columns = ("Vehicle ID", "Type", "Brand/Model", "License Plate", "Rate/Day", "Status")
        self.fleet_tree = self._make_tree(list_area, columns, height=16)

    def _build_logs_tab(self):
        self._section_header(
            self.logs_tab,
            "View Logs",
            "Filter and inspect every vehicle transaction recorded by the system.",
        )

        filters = ttk.Frame(self.logs_tab)
        filters.pack(fill="x", padx=18, pady=4)

        self.log_filter_var = tk.StringVar()
        ttk.Label(filters, text="Search", style="Field.TLabel").pack(side="left")
        ttk.Entry(filters, textvariable=self.log_filter_var, width=34).pack(side="left", padx=8)
        ttk.Button(filters, text="Apply Filter", style="Primary.TButton", command=self.refresh_logs).pack(side="left", padx=4)
        ttk.Button(filters, text="Show All", command=self.clear_log_filter).pack(side="left", padx=4)

        columns = (
            "Time",
            "Action",
            "Customer",
            "Phone",
            "Vehicle ID",
            "Type",
            "Brand/Model",
            "Days",
            "Amount",
            "Status",
            "Fleet Snapshot",
        )
        self.logs_tree = self._make_tree(self.logs_tab, columns, height=16)
        widths = {
            "Time": 150,
            "Action": 110,
            "Customer": 140,
            "Phone": 120,
            "Vehicle ID": 100,
            "Type": 80,
            "Brand/Model": 150,
            "Days": 70,
            "Amount": 90,
            "Status": 95,
            "Fleet Snapshot": 200,
        }
        for column, width in widths.items():
            self.logs_tree.column(column, width=width)

    def _field(self, parent, label, variable, row):
        ttk.Label(parent, text=label, style="Field.TLabel").grid(row=row, column=0, sticky="w", pady=(8, 3))
        entry = ttk.Entry(parent, textvariable=variable, width=30)
        entry.grid(row=row, column=1, sticky="ew", padx=(12, 0), pady=(8, 3))
        return entry

    def _combo_field(self, parent, label, variable, values, row):
        ttk.Label(parent, text=label, style="Field.TLabel").grid(row=row, column=0, sticky="w", pady=(8, 3))
        combo = ttk.Combobox(parent, textvariable=variable, values=values, state="readonly", width=28)
        combo.grid(row=row, column=1, sticky="ew", padx=(12, 0), pady=(8, 3))
        return combo

    def _money(self, value):
        return f"${value:,.2f}"

    def _selected_vehicle_id(self, tree):
        selected = tree.selection()
        if not selected:
            return ""
        values = tree.item(selected[0], "values")
        return values[0] if values else ""

    def get_vehicle(self, vehicle_id):
        vehicle_id = vehicle_id.strip()
        for vehicle in self.store.get_vehicles():
            if vehicle["vehicle_id"].lower() == vehicle_id.lower():
                return vehicle
        return None

    def add_vehicle(self):
        vehicle_id = self.vehicle_id_var.get().strip()
        vehicle_type = self.vehicle_type_var.get().strip()
        brand_model = self.brand_model_var.get().strip()
        license_plate = self.license_plate_var.get().strip()
        rate = self.rate_var.get().strip()
        status = self.status_var.get().strip()

        if not all([vehicle_id, vehicle_type, brand_model, license_plate, rate, status]):
            messagebox.showerror("Validation Error", "Please fill in every vehicle field.")
            return

        if self.get_vehicle(vehicle_id):
            messagebox.showerror("Duplicate Vehicle ID", "Vehicle ID must be unique.")
            return

        try:
            rate_value = float(rate)
            if rate_value <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Rate", "Rental rate must be a positive number.")
            return

        vehicles = self.store.get_vehicles()
        vehicle = {
            "vehicle_id": vehicle_id,
            "vehicle_type": vehicle_type,
            "brand_model": brand_model,
            "license_plate": license_plate.upper(),
            "rental_rate": rate_value,
            "status": status,
        }
        vehicles.append(vehicle)
        self.store.save_vehicles(vehicles)
        self.store.add_log("Vehicle Added", vehicle)

        self.clear_vehicle_form()
        self.refresh_all()
        messagebox.showinfo("Vehicle Added", f"{vehicle_type} {brand_model} has been added to the fleet.")

    def rent_vehicle(self):
        customer_name = self.customer_name_var.get().strip()
        customer_phone = self.customer_phone_var.get().strip()
        vehicle_id = self.rent_vehicle_id_var.get().strip()
        duration = self.duration_var.get().strip()

        if not all([customer_name, customer_phone, vehicle_id, duration]):
            messagebox.showerror("Validation Error", "Please complete all rental fields.")
            return

        try:
            duration_days = int(duration)
            if duration_days <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Duration", "Rental duration must be a positive whole number.")
            return

        vehicles = self.store.get_vehicles()
        vehicle = next((item for item in vehicles if item["vehicle_id"].lower() == vehicle_id.lower()), None)

        if not vehicle:
            messagebox.showerror("Vehicle Not Found", "No vehicle exists with that Vehicle ID.")
            return
        if vehicle["status"] != "Available":
            messagebox.showerror("Vehicle Unavailable", "This vehicle is already rented.")
            return

        vehicle["status"] = "Rented"
        rentals = self.store.get_rentals()
        rentals[vehicle["vehicle_id"]] = {
            "customer_name": customer_name,
            "customer_phone": customer_phone,
            "duration_days": duration_days,
            "rental_rate": vehicle["rental_rate"],
            "rented_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }

        self.store.save_vehicles(vehicles)
        self.store.save_rentals(rentals)
        self.store.add_log("Rented", vehicle, customer_name, customer_phone, duration_days)

        self.clear_rent_form()
        self.refresh_all()
        messagebox.showinfo("Rental Complete", f"Vehicle {vehicle['vehicle_id']} is now marked as rented.")

    def return_vehicle(self):
        vehicle_id = self._selected_vehicle_id(self.rented_tree)
        if not vehicle_id:
            messagebox.showerror("No Selection", "Please select a rented vehicle to return.")
            return

        vehicles = self.store.get_vehicles()
        rentals = self.store.get_rentals()
        vehicle = next((item for item in vehicles if item["vehicle_id"] == vehicle_id), None)
        rental = rentals.get(vehicle_id)

        if not vehicle or not rental:
            messagebox.showerror("Rental Not Found", "The selected rental could not be found.")
            self.refresh_all()
            return

        duration_days = int(rental["duration_days"])
        total_cost = float(rental["rental_rate"]) * duration_days
        customer_name = rental["customer_name"]
        customer_phone = rental["customer_phone"]

        vehicle["status"] = "Available"
        del rentals[vehicle_id]

        self.store.save_vehicles(vehicles)
        self.store.save_rentals(rentals)
        self.store.add_log("Returned", vehicle, customer_name, customer_phone, duration_days, self._money(total_cost))

        self.refresh_all()
        messagebox.showinfo("Vehicle Returned", f"Total cost for vehicle {vehicle_id}: {self._money(total_cost)}")

    def select_available_vehicle(self, _event=None):
        vehicle_id = self._selected_vehicle_id(self.available_tree)
        if vehicle_id:
            self.rent_vehicle_id_var.set(vehicle_id)

    def preview_return_total(self, _event=None):
        vehicle_id = self._selected_vehicle_id(self.rented_tree)
        rentals = self.store.get_rentals()
        rental = rentals.get(vehicle_id)
        if rental:
            total = float(rental["rental_rate"]) * int(rental["duration_days"])
            self.return_total_label.configure(text=f"Estimated total for {vehicle_id}: {self._money(total)}")
        else:
            self.return_total_label.configure(text="Select a rented vehicle to preview total cost.")

    def clear_vehicle_form(self):
        self.vehicle_id_var.set("")
        self.vehicle_type_var.set("Car")
        self.brand_model_var.set("")
        self.license_plate_var.set("")
        self.rate_var.set("")
        self.status_var.set("Available")

    def clear_rent_form(self):
        self.customer_name_var.set("")
        self.customer_phone_var.set("")
        self.rent_vehicle_id_var.set("")
        self.duration_var.set("")

    def clear_log_filter(self):
        self.log_filter_var.set("")
        self.refresh_logs()

    def _replace_rows(self, tree, rows):
        for item in tree.get_children():
            tree.delete(item)
        for row in rows:
            tree.insert("", "end", values=row)

    def refresh_all(self):
        self.refresh_dashboard()
        self.refresh_available()
        self.refresh_rented()
        self.refresh_fleet()
        self.refresh_logs()

    def refresh_dashboard(self):
        vehicles = self.store.get_vehicles()
        logs = self.store.get_logs()
        available = [item for item in vehicles if item["status"] == "Available"]
        rented = [item for item in vehicles if item["status"] == "Rented"]

        self.total_stat.configure(text=str(len(vehicles)))
        self.available_stat.configure(text=str(len(available)))
        self.rented_stat.configure(text=str(len(rented)))
        self.logs_stat.configure(text=str(len(logs)))

        rows = [
            (
                item["vehicle_id"],
                item["vehicle_type"],
                item["brand_model"],
                item["license_plate"],
                self._money(float(item["rental_rate"])),
                item["status"],
            )
            for item in vehicles
        ]
        self._replace_rows(self.dashboard_tree, rows)

    def refresh_available(self):
        rows = []
        for item in self.store.get_vehicles():
            if item["status"] == "Available":
                rows.append(
                    (
                        item["vehicle_id"],
                        item["vehicle_type"],
                        item["brand_model"],
                        item["license_plate"],
                        self._money(float(item["rental_rate"])),
                    )
                )
        self._replace_rows(self.available_tree, rows)

    def refresh_rented(self):
        rentals = self.store.get_rentals()
        rows = []
        for item in self.store.get_vehicles():
            if item["status"] == "Rented":
                rental = rentals.get(item["vehicle_id"], {})
                days = int(rental.get("duration_days", 0) or 0)
                rate = float(rental.get("rental_rate", item["rental_rate"]) or 0)
                rows.append(
                    (
                        item["vehicle_id"],
                        item["vehicle_type"],
                        item["brand_model"],
                        rental.get("customer_name", "Unknown"),
                        rental.get("customer_phone", ""),
                        days,
                        self._money(rate),
                        self._money(rate * days),
                    )
                )
        self._replace_rows(self.rented_tree, rows)
        self.return_total_label.configure(text="Select a rented vehicle to preview total cost.")

    def refresh_fleet(self):
        rows = [
            (
                item["vehicle_id"],
                item["vehicle_type"],
                item["brand_model"],
                item["license_plate"],
                self._money(float(item["rental_rate"])),
                item["status"],
            )
            for item in self.store.get_vehicles()
        ]
        self._replace_rows(self.fleet_tree, rows)

    def refresh_logs(self):
        search = self.log_filter_var.get().strip().lower()
        rows = []
        for log in reversed(self.store.get_logs()):
            searchable = " ".join(str(value) for value in log.values()).lower()
            if search and search not in searchable:
                continue
            rows.append(
                (
                    log.get("timestamp", ""),
                    log.get("action", ""),
                    log.get("customer_name", ""),
                    log.get("customer_phone", ""),
                    log.get("vehicle_id", ""),
                    log.get("vehicle_type", ""),
                    log.get("brand_model", ""),
                    log.get("duration_days", ""),
                    log.get("amount", ""),
                    log.get("vehicle_status", ""),
                    log.get("fleet_snapshot", ""),
                )
            )
        self._replace_rows(self.logs_tree, rows)


def main():
    app = VehicleRentalApp()
    app.mainloop()


if __name__ == "__main__":
    main()
