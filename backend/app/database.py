from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

from app.config import get_settings


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def db_path() -> Path:
    path = get_settings().db_path
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


@contextmanager
def connect() -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(db_path())
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS infra_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                host TEXT NOT NULL,
                status TEXT NOT NULL,
                payload_json TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                title TEXT NOT NULL,
                status TEXT NOT NULL,
                owner TEXT,
                notes TEXT
            );

            CREATE TABLE IF NOT EXISTS actions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                title TEXT NOT NULL,
                risk TEXT NOT NULL,
                status TEXT NOT NULL,
                payload_json TEXT NOT NULL
            );
            """
        )


def row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    return {key: row[key] for key in row.keys()}


def add_infra_report(report: dict[str, Any]) -> dict[str, Any]:
    now = utc_now()
    host = str(report.get("host") or "unknown")
    status = str(report.get("status") or "unknown")
    with connect() as conn:
        cursor = conn.execute(
            "INSERT INTO infra_reports (created_at, host, status, payload_json) VALUES (?, ?, ?, ?)",
            (now, host, status, json.dumps(report, ensure_ascii=False)),
        )
        report_id = int(cursor.lastrowid)
    return {"id": report_id, "created_at": now, "host": host, "status": status}


def latest_infra_report() -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM infra_reports ORDER BY id DESC LIMIT 1").fetchone()
    if not row:
        return None
    data = row_to_dict(row)
    data["payload"] = json.loads(data.pop("payload_json"))
    return data


def list_tasks() -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute("SELECT * FROM tasks ORDER BY id DESC").fetchall()
    return [row_to_dict(row) for row in rows]


def create_task(title: str, owner: str | None = None, notes: str | None = None) -> dict[str, Any]:
    now = utc_now()
    with connect() as conn:
        cursor = conn.execute(
            "INSERT INTO tasks (created_at, title, status, owner, notes) VALUES (?, ?, ?, ?, ?)",
            (now, title, "open", owner, notes),
        )
        task_id = int(cursor.lastrowid)
    return {"id": task_id, "created_at": now, "title": title, "status": "open", "owner": owner, "notes": notes}


def list_pending_actions() -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute("SELECT * FROM actions WHERE status = 'pending' ORDER BY id DESC").fetchall()
    actions: list[dict[str, Any]] = []
    for row in rows:
        data = row_to_dict(row)
        data["payload"] = json.loads(data.pop("payload_json"))
        actions.append(data)
    return actions


def create_action(title: str, risk: str, payload: dict[str, Any]) -> dict[str, Any]:
    now = utc_now()
    with connect() as conn:
        cursor = conn.execute(
            "INSERT INTO actions (created_at, title, risk, status, payload_json) VALUES (?, ?, ?, ?, ?)",
            (now, title, risk, "pending", json.dumps(payload, ensure_ascii=False)),
        )
        action_id = int(cursor.lastrowid)
    return {"id": action_id, "created_at": now, "title": title, "risk": risk, "status": "pending", "payload": payload}


def update_action_status(action_id: int, status_value: str) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM actions WHERE id = ?", (action_id,)).fetchone()
        if not row:
            return None
        conn.execute("UPDATE actions SET status = ? WHERE id = ?", (status_value, action_id))
    data = row_to_dict(row)
    data["status"] = status_value
    data["payload"] = json.loads(data.pop("payload_json"))
    return data

