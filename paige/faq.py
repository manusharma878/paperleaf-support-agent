"""Loads the PaperLeaf Books FAQ sheet (Google Sheets CSV) when the agent starts."""
import csv
import io
import urllib.request
from pathlib import Path

FAQ_CSV_URL = (
    "https://docs.google.com/spreadsheets/d/1sRaJ3wVQUy2omRVjrUhTTVzY9fK8ytCyRumZQZ9kb5Y/export?format=csv"
)
CACHE_FILE = Path(__file__).parent / "faq_cache.csv"


def _parse(text: str) -> list:
    rows = []
    for r in csv.DictReader(io.StringIO(text)):
        cat, q, a = (r.get("Category") or "").strip(), (r.get("Question") or "").strip(), (r.get("Answer") or "").strip()
        if q and a:
            rows.append({"category": cat or "General", "question": q, "answer": a})
    return rows


def load_faq() -> list:
    """Read the live sheet. If the internet or sheet is unavailable, use the saved copy."""
    try:
        with urllib.request.urlopen(FAQ_CSV_URL, timeout=10) as resp:
            text = resp.read().decode("utf-8-sig")
        rows = _parse(text)
        if rows:
            CACHE_FILE.write_text(text, encoding="utf-8")
            return rows
    except Exception:  # noqa: BLE001
        pass
    if CACHE_FILE.exists():
        return _parse(CACHE_FILE.read_text(encoding="utf-8"))
    return []


def faq_as_text(rows: list) -> str:
    # No curly braces: ADK would treat {name} inside instructions as a template variable.
    lines = [
        f"[Category: {r['category']}] Q: {r['question']} | A: {r['answer']}".replace("{", "(").replace("}", ")")
        for r in rows
    ]
    return "\n".join(lines)
