"""Support tickets saved in tickets.csv (project folder)."""
import csv
import threading
from datetime import datetime
from pathlib import Path

TICKET_FILE = Path(__file__).resolve().parent.parent / "tickets.csv"
FIELDS = ["ticket_id", "time", "customer_message", "reason", "priority", "status", "session_id"]
_lock = threading.Lock()


def _read_all() -> list:
    if not TICKET_FILE.exists():
        return []
    with TICKET_FILE.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save_ticket(customer_message: str, reason: str, priority: str, session_id: str = "") -> str:
    """Make the next ticket ID (TKT-1001, TKT-1002, ...). The code makes it, never the AI."""
    with _lock:
        rows = _read_all()
        numbers = [int(r["ticket_id"].split("-")[1]) for r in rows
                   if r.get("ticket_id", "").startswith("TKT-") and r["ticket_id"].split("-")[1].isdigit()]
        ticket_id = f"TKT-{(max(numbers) + 1) if numbers else 1001}"
        is_new = not TICKET_FILE.exists()
        with TICKET_FILE.open("a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            if is_new:
                w.writeheader()
            w.writerow({
                "ticket_id": ticket_id,
                "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "customer_message": customer_message,
                "reason": reason,
                "priority": priority,
                "status": "open",
                "session_id": session_id,
            })
    return ticket_id


def open_tickets(session_id: str | None = None) -> list:
    """Open tickets, newest first. With a session_id, only that chat's tickets."""
    with _lock:
        rows = _read_all()
    rows = [r for r in rows if r.get("status") == "open"]
    if session_id is not None:
        rows = [r for r in rows if r.get("session_id") == session_id]
    return list(reversed(rows))
