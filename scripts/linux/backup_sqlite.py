from __future__ import annotations

import argparse
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create a SQLite backup.")
    parser.add_argument("--db", type=Path, required=True, help="Source SQLite database path.")
    parser.add_argument("--out-dir", type=Path, default=Path("backups"))
    parser.add_argument("--keep", type=int, default=10, help="Keep only the newest N backups.")
    return parser.parse_args()


def prune_backups(out_dir: Path, stem: str, keep: int) -> list[str]:
    if keep <= 0:
        return []
    backups = sorted(out_dir.glob(f"{stem}-*.db"), key=lambda path: path.stat().st_mtime, reverse=True)
    removed: list[str] = []
    for backup in backups[keep:]:
        backup.unlink()
        removed.append(backup.name)
    return removed


def main() -> None:
    args = parse_args()
    if not args.db.exists():
        raise SystemExit(f"Database not found: {args.db}")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    target = args.out_dir / f"{args.db.stem}-{timestamp}.db"

    with sqlite3.connect(args.db) as src, sqlite3.connect(target) as dst:
        src.backup(dst)

    removed = prune_backups(args.out_dir, args.db.stem, args.keep)
    print(
        json.dumps(
            {
                "ok": True,
                "source": args.db.name,
                "target": str(target),
                "size_bytes": target.stat().st_size,
                "removed": removed,
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()

