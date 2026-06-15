from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Settings:
    env: str
    db_path: Path
    ingest_key: str
    public_url: str | None
    telegram_bot_token: str | None
    telegram_allowed_user_ids: tuple[str, ...]


def _split_csv(value: str | None) -> tuple[str, ...]:
    if not value:
        return ()
    return tuple(item.strip() for item in value.replace(";", ",").split(",") if item.strip())


def get_settings() -> Settings:
    env = os.getenv("DUKH_ENV", "local")
    db_path = Path(os.getenv("DUKH_DB_PATH", str(PROJECT_ROOT / "data" / "dukh.db")))
    ingest_key = os.getenv("DUKH_INGEST_KEY")

    if not ingest_key:
        if env == "local":
            ingest_key = "dev-local-key"
        else:
            raise RuntimeError("DUKH_INGEST_KEY is required outside local mode")

    return Settings(
        env=env,
        db_path=db_path,
        ingest_key=ingest_key,
        public_url=os.getenv("DUKH_PUBLIC_URL") or None,
        telegram_bot_token=os.getenv("DUKH_TELEGRAM_BOT_TOKEN") or None,
        telegram_allowed_user_ids=_split_csv(os.getenv("DUKH_TELEGRAM_ALLOWED_USER_IDS")),
    )

