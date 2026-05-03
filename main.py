import requests
import sqlite3
import os

from config import BASE_ID, API_KEY

HEADERS = {
    "Authorization": f"Bearer {API_KEY}"
}

def fetch_table(table_name):
    url = f"https://api.airtable.com/v0/{BASE_ID}/{table_name}"
    response = requests.get(url, headers=HEADERS)
    data = response.json()
    print(data)
    if "records" not in data:
        print("API Error:", data)
        exit()
    return response.json()["records"]

# Connect DB
conn = sqlite3.connect("sales.db")
cursor = conn.cursor()

# Create tables
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id TEXT PRIMARY KEY,
    name TEXT,
    email TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS orders_u (
    order_id TEXT PRIMARY KEY,
    user_id TEXT,
    amount REAL,
    status TEXT
)
""")

# ---- USERS ----
users = fetch_table("Users")
print("Users fetched:", len(users))

for record in users:
    fields = record["fields"]
    if not fields.get("Name"):
        continue

    cursor.execute("""
    INSERT OR REPLACE INTO users (id, name, email)
    VALUES (?, ?, ?)
    """, (
        fields.get("Id"),
        fields.get("Name"),
        fields.get("Email")
    ))

# ---- ORDERS ----
orders = fetch_table("Orders_u")
print(f"Orders inserted: {len(orders)}")

for record in orders:
    fields = record["fields"]
    if not fields.get("amount"):
        continue

    print("Inserting Order:", fields.get("order_id"))

    order_id = fields.get("order_id")
    user_id = fields.get("User_Id_Lookup", [None])[0]

    print(order_id, user_id)

    cursor.execute("""
    INSERT OR REPLACE INTO orders_u (order_id, user_id, amount, status)
    VALUES (?, ?, ?, ?)
    """, (
        fields.get("order_id"),
        user_id,
        float(fields.get("amount", 0)), 
        fields.get("Status")
    ))


print("DB PATH:", os.path.abspath("sales.db"))

conn.commit()
conn.close()

print("Migration completed successfully!")
