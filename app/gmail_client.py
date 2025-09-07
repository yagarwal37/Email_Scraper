# app/gmail_client.py
from __future__ import annotations
from typing import List, Dict
from datetime import datetime
import base64
import email

from googleapiclient.discovery import build

from .config import GOOGLE_CREDENTIALS_PATH
from .auth import get_user_credentials

# Gmail query tuned for job-related mail; tweak as you like
DEFAULT_QUERY = (
"(subject:(application OR interview OR offer OR decision OR assessment) "
"OR from:(jobs OR careers OR noreply OR no-reply)) -category:social -category:promotions"
)


def _extract_header(headers: List[Dict[str, str]], name: str) -> str | None:
    for h in headers:
        if h.get("name", "").lower() == name.lower():
            return h.get("value")
    return None


def list_job_messages(max_results: int = 5, query: str = DEFAULT_QUERY) -> List[Dict]:
    creds = get_user_credentials(GOOGLE_CREDENTIALS_PATH)
    service = build("gmail", "v1", credentials=creds)

    resp = service.users().messages().list(userId="me", q=query, maxResults=max_results).execute()
    ids = [m["id"] for m in resp.get("messages", [])]

    results: List[Dict] = []
    for mid in ids:
        msg = (
            service.users()
            .messages()
            .get(userId="me", id=mid, format="metadata", metadataHeaders=["From", "Subject", "Date"])\
            .execute()
        )
        payload_headers = msg.get("payload", {}).get("headers", [])
        frm = _extract_header(payload_headers, "From") or ""
        subject = _extract_header(payload_headers, "Subject") or ""
        date_str = _extract_header(payload_headers, "Date")
        internal_ts = int(msg.get("internalDate", "0")) // 1000
        dt = datetime.utcfromtimestamp(internal_ts)
        snippet = msg.get("snippet", "")

        results.append(
        {
            "id": mid,
            "from": frm,
            "subject": subject,
            "date": dt.isoformat(timespec="seconds") + "Z",
            "snippet": snippet,
        }
        )

    return results