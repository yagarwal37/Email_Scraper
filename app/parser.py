# app/parser.py
from __future__ import annotations
import re
from typing import Dict
from urllib.parse import urlparse

EMAIL_RE = re.compile(r'([^<"]+)?<([^>]+)>')


def guess_company(from_field: str, subject: str) -> str:
    """Very lightweight company guesser.
    Strategy: prefer display name in From; else use email domain; else look for Title Case token in subject.
    """
    display = None
    addr = None

    m = EMAIL_RE.search(from_field)
    if m:
        display = (m.group(1) or "").strip().strip('"')
        addr = m.group(2)
    else:
        # No angle brackets; try simple split
        parts = from_field.split()
        if parts:
            display = from_field

    if display:
        # Strip common suffixes
        display = re.sub(r"(?i)\b(inc\.|llc|careers|jobs|hiring)\b", "", display).strip(" -|·•")
        if 2 <= len(display) <= 40:
            return display

    if addr and "@" in addr:
        domain = addr.split("@", 1)[1]
        company = domain.split(".")[0]
        return company.capitalize()

    # Fallback: first Title Case word in subject
    m2 = re.search(r"\b([A-Z][a-zA-Z]+)\b", subject)
    return m2.group(1) if m2 else "Unknown"


def normalize_row(msg: Dict) -> Dict:
    return {
        "Company": guess_company(msg.get("from", ""), msg.get("subject", "")),
        "Subject": msg.get("subject", ""),
        "Email Date (UTC)": msg.get("date", ""),
        "Gmail ID": msg.get("id", ""),
        "Snippet": msg.get("snippet", ""),
    }