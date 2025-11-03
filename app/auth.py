# app/auth.py
"""Unified OAuth credential helper for Gmail + Sheets.
Stores refreshable user creds at data/token.json and returns a Credentials object.
"""
from __future__ import annotations
import os
from pathlib import Path
from typing import Sequence

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

# Minimal scopes needed 
DEFAULT_SCOPES = [
"https://www.googleapis.com/auth/gmail.readonly",
"https://www.googleapis.com/auth/spreadsheets",
]


def get_user_credentials(credentials_path: str, token_path: str = "data/token.json", 
                         scopes: Sequence[str] = DEFAULT_SCOPES,) -> Credentials:
    
    token_file = Path(token_path)
    creds: Credentials | None = None

    if token_file.exists():
        creds = Credentials.from_authorized_user_file(str(token_file), scopes)

    # Refresh or run full flow
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(credentials_path, scopes)
            creds = flow.run_local_server(port=0)
    
    token_file.parent.mkdir(parents=True, exist_ok=True)
    token_file.write_text(creds.to_json())

    return creds