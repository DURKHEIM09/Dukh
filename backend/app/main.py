from __future__ import annotations

from typing import Any

from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import BaseModel, Field

from app import database
from app.config import get_settings
from app.security import redact_obj, verify_ingest_key


app = FastAPI(
    title="Dukh Public API",
    version="0.1.0",
    description="Backend publico e sanitizado inspirado no Hermes Central.",
)


class InfraReportIn(BaseModel):
    host: str = Field(default="local")
    status: str = Field(default="online")
    cpu_percent: float | None = None
    ram_used_gb: float | None = None
    ram_total_gb: float | None = None
    disk_percent: int | None = None
    uptime: str | None = None
    containers: list[dict[str, Any]] = Field(default_factory=list)
    extra: dict[str, Any] = Field(default_factory=dict)


class TaskIn(BaseModel):
    title: str = Field(min_length=3, max_length=160)
    owner: str | None = Field(default=None, max_length=80)
    notes: str | None = Field(default=None, max_length=2000)


class ActionIn(BaseModel):
    title: str = Field(min_length=3, max_length=160)
    risk: str = Field(default="low", pattern="^(low|medium|high)$")
    payload: dict[str, Any] = Field(default_factory=dict)


@app.on_event("startup")
def startup() -> None:
    database.init_db()


@app.get("/api/health")
def health() -> dict[str, Any]:
    settings = get_settings()
    return {
        "ok": True,
        "service": "dukh-public-api",
        "env": settings.env,
        "public_url_configured": bool(settings.public_url),
        "telegram_configured": bool(settings.telegram_bot_token),
    }


@app.post("/api/infra/report", dependencies=[Depends(verify_ingest_key)], status_code=201)
def receive_infra_report(report: InfraReportIn) -> dict[str, Any]:
    clean_report = redact_obj(report.model_dump())
    stored = database.add_infra_report(clean_report)
    return {"ok": True, "stored": stored}


@app.get("/api/infra/latest")
def get_latest_infra_report() -> dict[str, Any]:
    report = database.latest_infra_report()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No infra report found")
    return report


@app.get("/api/tasks")
def get_tasks() -> list[dict[str, Any]]:
    return database.list_tasks()


@app.post("/api/tasks", status_code=201)
def post_task(task: TaskIn) -> dict[str, Any]:
    return database.create_task(task.title, owner=task.owner, notes=task.notes)


@app.get("/api/actions/pending")
def get_pending_actions() -> list[dict[str, Any]]:
    return database.list_pending_actions()


@app.post("/api/actions", status_code=201)
def post_action(action: ActionIn) -> dict[str, Any]:
    clean_payload = redact_obj(action.payload)
    return database.create_action(action.title, action.risk, clean_payload)


@app.post("/api/actions/{action_id}/approve")
def approve_action(action_id: int) -> dict[str, Any]:
    action = database.update_action_status(action_id, "approved")
    if not action:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Action not found")
    return action


@app.post("/api/actions/{action_id}/reject")
def reject_action(action_id: int) -> dict[str, Any]:
    action = database.update_action_status(action_id, "rejected")
    if not action:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Action not found")
    return action

