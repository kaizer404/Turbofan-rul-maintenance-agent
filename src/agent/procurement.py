import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[2] / "db" / "mock_inventory.sqlite"
MAX_QTY = 2

# part_id, name, failure_mode, stock, supplier, lead_time_days  (all fictional)
SEED_PARTS = [
    ("MOCK-HPC-BLD-01", "HPC blade set (mock part)", "hpc_degradation",
     2, "Mock Aero Supply", 21),
]


def _connect():
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("""CREATE TABLE IF NOT EXISTS parts (
        part_id TEXT PRIMARY KEY, name TEXT, failure_mode TEXT,
        stock INTEGER, supplier TEXT, lead_time_days INTEGER)""")
    conn.execute("""CREATE TABLE IF NOT EXISTS orders (
        order_id INTEGER PRIMARY KEY AUTOINCREMENT, engine_id INTEGER,
        part_id TEXT, qty INTEGER, urgency TEXT, source TEXT,
        reason TEXT, status TEXT, created_at TEXT)""")
    if conn.execute("SELECT COUNT(*) FROM parts").fetchone()[0] == 0:
        conn.executemany("INSERT INTO parts VALUES (?,?,?,?,?,?)", SEED_PARTS)
        conn.commit()
    return conn


def draft_order(mode, urgency, prediction, engine_id, qty=1):
    """Build an order draft. Does NOT write anything."""
    with closing(_connect()) as conn:
        part = conn.execute(
            "SELECT * FROM parts WHERE failure_mode = ? LIMIT 1", (mode,)
        ).fetchone()
    if part is None:
        return None

    in_stock = part["stock"] >= qty
    return {
        "engine_id": int(engine_id),
        "part_id": part["part_id"],
        "part_name": part["name"],
        "qty": qty,
        "urgency": urgency,
        "source": "stock" if in_stock else "supplier",
        "supplier": part["supplier"],
        "lead_time_days": None if in_stock else part["lead_time_days"],
        "reason": (f"Predicted RUL {prediction['rul']:.0f} cycles "
                   f"(range {prediction['ci_low']:.0f}-{prediction['ci_high']:.0f}); "
                   f"failure mode: {mode}"),
    }


def validate_draft(draft):
    """Simple checks before a human sees the draft. Returns a list of problems."""
    issues = []
    if not 1 <= draft["qty"] <= MAX_QTY:
        issues.append(f"quantity must be between 1 and {MAX_QTY}")
    if draft["urgency"] not in ("high", "critical"):
        issues.append("urgency is too low to justify an order")
    return issues


def confirm_order(draft):
    """The human-approval step: this is the only place anything is written."""
    with closing(_connect()) as conn:
        if draft["source"] == "stock":
            cur = conn.execute(
                "UPDATE parts SET stock = stock - ? WHERE part_id = ? AND stock >= ?",
                (draft["qty"], draft["part_id"], draft["qty"]),
            )
            if cur.rowcount == 0:
                raise ValueError("Part is no longer in stock; draft a new order.")
        cur = conn.execute(
            "INSERT INTO orders (engine_id, part_id, qty, urgency, source, "
            "reason, status, created_at) VALUES (?,?,?,?,?,?,?,?)",
            (draft["engine_id"], draft["part_id"], draft["qty"], draft["urgency"],
             draft["source"], draft["reason"], "placed",
             datetime.now(timezone.utc).isoformat()),
        )
        conn.commit()
        return cur.lastrowid


def list_orders():
    with closing(_connect()) as conn:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM orders ORDER BY order_id DESC")]
