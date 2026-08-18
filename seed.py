"""
Seeds report.db with ~200 fake orders. Safe to run twice - it deletes all
rows first, so running it repeatedly leaves exactly one clean copy instead
of doubling the row count each time.

Usage:
    python seed.py
"""
import sqlite3
import random
from datetime import datetime, timedelta

DB_FILE = "report.db"

PRODUCTS = ["Widget", "Gadget", "Gizmo", "Doohickey", "Thingamajig", "Contraption"]
CUSTOMERS = [
    "Amina", "Bilal", "Chen", "Diego", "Emma", "Farhan", "Grace", "Hassan",
    "Ines", "Jamal", "Kira", "Liam", "Maya", "Noor", "Omar", "Priya",
]


def seed():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer TEXT NOT NULL,
            product TEXT NOT NULL,
            amount REAL NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    # delete-first: run this script twice, row count stays the same
    cur.execute("DELETE FROM orders")

    now = datetime.now()
    rows = []
    for _ in range(200):
        customer = random.choice(CUSTOMERS)
        product = random.choice(PRODUCTS)
        amount = round(random.uniform(5, 200), 2)
        days_ago = random.randint(0, 29)
        created_at = (now - timedelta(days=days_ago)).strftime("%Y-%m-%d")
        rows.append((customer, product, amount, created_at))

    cur.executemany(
        "INSERT INTO orders (customer, product, amount, created_at) VALUES (?, ?, ?, ?)",
        rows,
    )
    conn.commit()

    count = cur.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    conn.close()
    print(f"Seeded {count} orders into {DB_FILE}")


if __name__ == "__main__":
    seed()
