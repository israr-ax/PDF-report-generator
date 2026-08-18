"""
All the SQL aggregation for the report lives here. getReportData() (Python:
get_report_data()) returns one dict with all four sections a report needs.
"""
import sqlite3
from datetime import datetime, timedelta

DB_FILE = "report.db"


def get_report_data() -> dict:
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    # total number of orders
    total_orders = cur.execute("SELECT COUNT(*) AS n FROM orders").fetchone()["n"]

    # total revenue
    total_revenue = cur.execute("SELECT SUM(amount) AS total FROM orders").fetchone()["total"]

    # top 5 products by revenue
    cur.execute("""
        SELECT product, SUM(amount) AS revenue, COUNT(*) AS order_count
        FROM orders
        GROUP BY product
        ORDER BY revenue DESC
        LIMIT 5
    """)
    top_products = [dict(row) for row in cur.fetchall()]

    # orders per day for the last 7 days
    seven_days_ago = (datetime.now() - timedelta(days=6)).strftime("%Y-%m-%d")
    cur.execute("""
        SELECT created_at AS day, COUNT(*) AS order_count, SUM(amount) AS revenue
        FROM orders
        WHERE created_at >= ?
        GROUP BY created_at
        ORDER BY created_at
    """, (seven_days_ago,))
    orders_last_7_days = [dict(row) for row in cur.fetchall()]

    # every order - long on purpose, this is what triggers the page-break trap
    cur.execute("SELECT id, customer, product, amount, created_at FROM orders ORDER BY id")
    all_orders = [dict(row) for row in cur.fetchall()]

    conn.close()

    return {
        "total_orders": total_orders,
        "total_revenue": round(total_revenue, 2) if total_revenue else 0,
        "top_products": top_products,
        "orders_last_7_days": orders_last_7_days,
        "all_orders": all_orders,
    }


if __name__ == "__main__":
    import json
    print(json.dumps(get_report_data(), indent=2))
