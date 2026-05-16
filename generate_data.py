import sqlite3
import random   
from faker import Faker
from datetime import datetime, timedelta

fake = Faker()
conn = sqlite3.connect("sales.db")
cur = conn.cursor()

# Creating the tables
cur.executescript("""
CREATE TABLE IF NOT EXISTS customers (
    customer_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL,
    email         TEXT UNIQUE NOT NULL,
    city          TEXT,
    country       TEXT,
    joined_date   TEXT
);

CREATE TABLE IF NOT EXISTS products (
    product_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL,
    category      TEXT NOT NULL,
    price         REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS orders (
    order_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id   INTEGER NOT NULL,
    order_date    TEXT NOT NULL,
    status        TEXT DEFAULT 'completed',
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE IF NOT EXISTS order_items (
    item_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id      INTEGER NOT NULL,
    product_id    INTEGER NOT NULL,
    quantity      INTEGER NOT NULL,
    unit_price    REAL NOT NULL,
    FOREIGN KEY (order_id)   REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);
""")

# Seed products
categories = {
    "Electronics": ["Wireless Headphones", "Smart Watch", "Bluetooth Speaker", "USB-C Hub", "Webcam", "Mechanical Keyboard", "Mouse Pad XL", "LED Desk Lamp", "Power Bank", "Cable Organiser"],
    "Software":    ["Project Manager Pro", "Design Suite", "Antivirus Annual", "VPN Subscription", "Cloud Backup", "Password Manager", "Video Editor", "Code Assistant", "SEO Toolkit", "CRM Starter"],
    "Books":       ["Python for Analysts", "SQL Mastery", "Data Visualisation", "Business Intelligence", "Excel Advanced", "Statistics Basics", "Machine Learning 101", "Leadership Guide", "Finance Essentials", "Marketing Handbook"],
    "Accessories": ["Laptop Stand", "Screen Cleaner Kit", "Ergonomic Wrist Rest", "Cable Clips", "Monitor Light Bar", "Desk Mat", "Portable Fan", "Sticky Note Set", "Pen Holder", "Surge Protector"],
    "Training":    ["SQL Bootcamp", "Excel Masterclass", "Python Workshop", "Power BI Course", "Data Analytics Cert", "Leadership Program", "Agile Training", "UX Fundamentals", "Digital Marketing", "Finance for Non-Finance"],
}

products = []
for cat, items in categories.items():
    for item in items:
        price = round(random.uniform(9.99, 299.99), 2)
        cur.execute("INSERT INTO products (name, category, price) VALUES (?,?,?)", (item, cat, price))
        products.append({"id": cur.lastrowid, "price": price})

# Seed customers
customers = []
for _ in range(200):
    joined = fake.date_between(start_date="-2y", end_date="today")
    cur.execute("INSERT INTO customers (name, email, city, country, joined_date) VALUES (?,?,?,?,?)",
                (fake.name(), fake.unique.email(), fake.city(), fake.country(), str(joined)))
    customers.append(cur.lastrowid)

# Seed orders & items
for _ in range(1200):
    cust_id    = random.choice(customers)
    order_date = fake.date_between(start_date="-2y", end_date="today")
    cur.execute("INSERT INTO orders (customer_id, order_date) VALUES (?,?)", (cust_id, str(order_date)))
    order_id = cur.lastrowid
    
    # Each order has 1–5 line items
    for _ in range(random.randint(1, 5)):
        prod  = random.choice(products)
        qty   = random.randint(1, 3)
        price = prod["price"] * random.uniform(0.9, 1.1)  # slight price variation
        cur.execute("INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES (?,?,?,?)",
                    (order_id, prod["id"], qty, round(price, 2)))
        
conn.commit()
conn.close()
print("Database created")
print ("Tables created: customers, products, orders, order_items")