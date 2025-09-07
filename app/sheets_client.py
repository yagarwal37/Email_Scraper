# app/sheets_client.py
from __future__ import annotations
from typing import Iterable, Dict

import gspread

from .config import GOOGLE_SHEETS_ID, GOOGLE_CREDENTIALS_PATH
from .auth import get_user_credentials

SHEET_NAME = "Sheet1"

def _get_ws():
    creds = get_user_credentials(GOOGLE_CREDENTIALS_PATH)
    gc = gspread.authorize(creds)
    sh = gc.open_by_key(GOOGLE_SHEETS_ID)
    try:
        return sh.worksheet(SHEET_NAME)
    except gspread.WorksheetNotFound:
        ws = sh.add_worksheet(title=SHEET_NAME, rows=100, cols=10)
        ws.append_row(["Company", "Subject", "Email Date (UTC)", "Gmail ID", "Snippet"])  # header
        return ws

def append_rows(rows: Iterable[Dict]):
    ws = _get_ws()
    values = [[r.get("Company"), r.get("Subject"), r.get("Email Date (UTC)"), r.get("Gmail ID"), r.get("Snippet")] for r in rows]
    if values:
        ws.append_rows(values, value_input_option="RAW")
