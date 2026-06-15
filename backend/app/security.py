from __future__ import annotations

import re
from hmac import compare_digest
from typing import Any

from fastapi import Header, HTTPException, status

from app.config import get_settings


SENSITIVE_KEY_PATTERN = re.compile(
    r"(token|secret|password|passwd|senha|authorization|cookie|api[_-]?key|private[_-]?key)",
    re.IGNORECASE,
)

SENSITIVE_VALUE_PATTERNS = [
    re.compile(r"(?i)(Bearer\s+)[A-Za-z0-9._~+/=-]+"),
    re.compile(r"(?i)((?:token|secret|password|senha|api[_-]?key)\s*[:=]\s*)[^\s,;}]+"),
    re.compile(r"-----BEGIN [A-Z ]+PRIVATE KEY-----.*?-----END [A-Z ]+PRIVATE KEY-----", re.DOTALL),
]


def verify_ingest_key(x_dukh_ingest_key: str | None = Header(default=None)) -> None:
    expected = get_settings().ingest_key
    if not x_dukh_ingest_key or not compare_digest(x_dukh_ingest_key, expected):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid ingest key",
        )


def redact_text(value: str) -> str:
    redacted = value
    for pattern in SENSITIVE_VALUE_PATTERNS:
        redacted = pattern.sub(lambda match: f"{match.group(1) if match.groups() else ''}[REDACTED]", redacted)
    return redacted


def redact_obj(value: Any) -> Any:
    if isinstance(value, dict):
        clean: dict[str, Any] = {}
        for key, item in value.items():
            if SENSITIVE_KEY_PATTERN.search(str(key)):
                clean[str(key)] = "[REDACTED]"
            else:
                clean[str(key)] = redact_obj(item)
        return clean
    if isinstance(value, list):
        return [redact_obj(item) for item in value]
    if isinstance(value, str):
        return redact_text(value)
    return value

