#!/usr/bin/env python3
"""
stake-monitor entry point (additive; does not modify src/ modules).

Polls enabled bonus-code sources, detects new codes via src.parser,
persists state to SQLite and notifies a Discord webhook.

Modes:
  ONESHOT=1  -> run a single poll cycle, exit (for GitHub Actions cron)
  default    -> poll forever every POLL_INTERVAL_SEC (self-host / Render)

Env:
  POLL_INTERVAL_SEC   default 900 (15 min)
  DISCORD_WEBHOOK_URL optional notify target
  PORT                default 3081 (/health + /api/codes JSON endpoints)
  DB_PATH             default ./data/monitor.db
  SOURCE              optional: poll only this source id
"""

import json
import os
import sqlite3
import sys
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import requests
from bs4 import BeautifulSoup

from src.parser import parser
from src.sources import source_manager

POLL_INTERVAL_SEC = int(os.environ.get("POLL_INTERVAL_SEC", "900"))
ONESHOT = os.environ.get("ONESHOT") == "1"
DISCORD_WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL", "")
PORT = int(os.environ.get("PORT", "3081"))
DB_PATH = Path(os.environ.get("DB_PATH", "./data/monitor.db"))
SOURCE_FILTER = os.environ.get("SOURCE", "")

USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36 stake-monitor/1.0"
)

DB_PATH.parent.mkdir(parents=True, exist_ok=True)
db = sqlite3.connect(DB_PATH, check_same_thread=False)
db.execute(
    """CREATE TABLE IF NOT EXISTS seen_codes (
        code TEXT PRIMARY KEY,
        platform TEXT,
        source TEXT,
        amount TEXT,
        currency TEXT,
        first_seen TEXT,
        last_seen TEXT,
        context TEXT
    )"""
)
db.commit()
db_lock = threading.Lock()


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def log(msg: str) -> None:
    print(f"[{now_iso()}] {msg}", flush=True)


def notify_discord(code: dict) -> None:
    if not DISCORD_WEBHOOK_URL:
        return
    payload = {
        "embeds": [
            {
                "title": f"🎁 New bonus code detected: {code['code']}",
                "description": (
                    f"**Platform:** {code.get('platform', 'unknown')}\n"
                    f"**Source:** {code.get('source', 'unknown')}\n"
                    f"**Amount:** {code.get('amount') or '?'} "
                    f"{code.get('currency') or ''}"
                ),
                "color": 0x10b981,
                "timestamp": now_iso(),
            }
        ]
    }
    try:
        requests.post(DISCORD_WEBHOOK_URL, json=payload, timeout=10).raise_for_status()
    except Exception as exc:  # noqa: BLE001 - notify must never kill the poller
        log(f"webhook notify failed: {exc}")


def fetch_source_text(url: str) -> str:
    resp = requests.get(
        url,
        headers={"User-Agent": USER_AGENT, "Accept-Language": "en-US,en;q=0.9"},
        timeout=20,
    )
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    return soup.get_text(" ", strip=True)


def poll_once() -> dict:
    """One pass over enabled sources. Returns {new: [...], errors: [...]}."""
    found_new, errors = [], []
    sources = source_manager.get_enabled_sources()
    if SOURCE_FILTER:
        sources = {SOURCE_FILTER: sources[SOURCE_FILTER]} if SOURCE_FILTER in sources else {}

    for source_id, source in sources.items():
        try:
            text = fetch_source_text(source.url)
        except Exception as exc:  # noqa: BLE001 - one bad source must not stop the run
            errors.append({"source": source_id, "error": str(exc)})
            log(f"fetch failed {source_id}: {exc}")
            continue

        for code in parser.parse_text(text, source.name):
            with db_lock:
                row = db.execute(
                    "SELECT 1 FROM seen_codes WHERE code = ?", (code["code"],)
                ).fetchone()
                if row:
                    db.execute(
                        "UPDATE seen_codes SET last_seen = ? WHERE code = ?",
                        (now_iso(), code["code"]),
                    )
                    continue
                db.execute(
                    """INSERT INTO seen_codes
                       (code, platform, source, amount, currency, first_seen, last_seen, context)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        code["code"],
                        code.get("platform"),
                        code.get("source"),
                        str(code.get("amount") or ""),
                        code.get("currency"),
                        now_iso(),
                        now_iso(),
                        (code.get("context") or "")[:200],
                    ),
                )
                db.commit()
            found_new.append(code)
            log(f"NEW code: {code['code']} ({code.get('platform')}) via {source_id}")
            notify_discord(code)

        time.sleep(2)  # polite pacing between sources
    return {"new": found_new, "errors": errors}


def start_http() -> None:
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802 - stdlib naming
            if self.path == "/health":
                body = {"ok": True, "service": "stake-monitor", "time": now_iso()}
                status = 200
            elif self.path == "/api/codes":
                with db_lock:
                    rows = db.execute(
                        "SELECT code, platform, source, amount, currency, first_seen, last_seen"
                        " FROM seen_codes ORDER BY first_seen DESC LIMIT 500"
                    ).fetchall()
                body = {"codes": [dict(zip(
                    ("code", "platform", "source", "amount", "currency", "first_seen", "last_seen"),
                    r)) for r in rows]}
                status = 200
            else:
                body = {"error": "not found"}
                status = 404
            data = json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, fmt, *args):  # quiet
            pass

    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    log(f"health endpoint on :{PORT} (/health, /api/codes)")


def main() -> int:
    log(f"stake-monitor starting — {len(source_manager.get_enabled_sources())} sources enabled")
    start_http()
    while True:
        result = poll_once()
        log(f"poll done — {len(result['new'])} new, {len(result['errors'])} errors")
        if ONESHOT:
            return 0
        time.sleep(POLL_INTERVAL_SEC)


if __name__ == "__main__":
    sys.exit(main())