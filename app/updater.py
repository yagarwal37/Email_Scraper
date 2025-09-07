# app/updater.py
from __future__ import annotations
from typing import List, Dict

from .gmail_client import list_job_messages
from .parser import normalize_row
from .sheets_client import append_rows


def run_update(limit: int = 5):
    messages: List[Dict] = list_job_messages(max_results=limit)
    rows = [normalize_row(m) for m in messages]
    append_rows(rows)
    print(f"Appended {len(rows)} rows to Google Sheet.")