"""
The `reports` table is bookkeeping for generated PDFs - separate from the
`orders` data table. One row per generated report: where its file lives,
and when it was made (used for the once-per-day idempotency check).
"""
import sqlite3
from datetime import datetime, date

DB_FILE = "report.db"


def _get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_reports_table():
    conn = _get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            path TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def find_todays_report() -> dict | None:
    """The idempotency check: has a report already been generated today?"""
    today = date.today().isoformat()
    conn = _get_db()
    row = conn.execute(
        "SELECT * FROM reports WHERE date(created_at) = ? ORDER BY id DESC LIMIT 1",
        (today,),
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def insert_report(path: str) -> dict:
    now = datetime.now().isoformat()
    conn = _get_db()
    cur = conn.execute(
        "INSERT INTO reports (path, created_at) VALUES (?, ?)", (path, now)
    )
    conn.commit()
    report_id = cur.lastrowid
    conn.close()
    return get_report(report_id)


def update_report_path(report_id: int, path: str):
    conn = _get_db()
    conn.execute("UPDATE reports SET path = ? WHERE id = ?", (path, report_id))
    conn.commit()
    conn.close()


def get_report(report_id: int) -> dict | None:
    conn = _get_db()
    row = conn.execute("SELECT * FROM reports WHERE id = ?", (report_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


init_reports_table()
