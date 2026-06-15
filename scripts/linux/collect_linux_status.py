from __future__ import annotations

import argparse
import json
import os
import shutil
import socket
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


def read_proc_stat() -> tuple[int, int] | None:
    try:
        fields = Path("/proc/stat").read_text(encoding="utf-8").splitlines()[0].split()[1:]
    except (FileNotFoundError, IndexError):
        return None
    values = [int(value) for value in fields]
    idle = values[3] + (values[4] if len(values) > 4 else 0)
    return idle, sum(values)


def cpu_percent() -> tuple[float, int]:
    first = read_proc_stat()
    if not first:
        return 0.0, 0
    started = time.perf_counter()
    time.sleep(0.2)
    second = read_proc_stat()
    elapsed_ms = round((time.perf_counter() - started) * 1000)
    if not second:
        return 0.0, elapsed_ms
    idle_delta = second[0] - first[0]
    total_delta = second[1] - first[1]
    if total_delta <= 0:
        return 0.0, elapsed_ms
    return max(0.0, min(100.0, round(100 * (1 - idle_delta / total_delta), 1))), elapsed_ms


def memory_gb() -> tuple[float, float]:
    values: dict[str, int] = {}
    try:
        for line in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
            key, raw_value = line.split(":", 1)
            values[key] = int(raw_value.strip().split()[0])
    except FileNotFoundError:
        return 0.0, 0.0
    total_kb = values.get("MemTotal", 0)
    available_kb = values.get("MemAvailable", 0)
    used_kb = max(total_kb - available_kb, 0)
    return round(used_kb / 1024 / 1024, 1), round(total_kb / 1024 / 1024, 1)


def disk_percent(path: str = "/") -> int:
    usage = shutil.disk_usage(path)
    return max(0, min(100, round((usage.used / usage.total) * 100)))


def uptime_label() -> str:
    try:
        seconds = int(float(Path("/proc/uptime").read_text(encoding="utf-8").split()[0]))
    except (FileNotFoundError, IndexError, ValueError):
        return "n/a"
    days, remainder = divmod(seconds, 86400)
    hours, _ = divmod(remainder, 3600)
    if days:
        return f"{days}d {hours}h"
    return f"{hours}h"


def run_command(args: list[str]) -> str:
    try:
        completed = subprocess.run(args, check=False, capture_output=True, text=True, timeout=12)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return ""
    if completed.returncode != 0:
        return ""
    return completed.stdout.strip()


def docker_containers() -> list[dict[str, str]]:
    ps_output = run_command(["docker", "ps", "--format", "{{.Names}}\t{{.Status}}\t{{.Ports}}"])
    if not ps_output:
        return []

    containers: list[dict[str, str]] = []
    for line in ps_output.splitlines():
        parts = line.split("\t")
        if len(parts) < 2:
            continue
        containers.append(
            {
                "name": parts[0],
                "status": parts[1],
                "ports": parts[2] if len(parts) > 2 else "",
            }
        )
    return containers


def collect_report(include_hostname: bool) -> dict[str, Any]:
    ram_used_gb, ram_total_gb = memory_gb()
    cpu_usage, sample_interval_ms = cpu_percent()
    return {
        "host": socket.gethostname() if include_hostname else "local-linux",
        "status": "online",
        "cpu_percent": cpu_usage,
        "ram_used_gb": ram_used_gb,
        "ram_total_gb": ram_total_gb,
        "disk_percent": disk_percent("/"),
        "uptime": uptime_label(),
        "sample_interval_ms": sample_interval_ms,
        "source": "collect_linux_status.py",
        "containers": docker_containers(),
    }


def post_report(api: str, ingest_key: str, report: dict[str, Any]) -> dict[str, Any]:
    request = urllib.request.Request(
        f"{api.rstrip('/')}/api/infra/report",
        data=json.dumps(report).encode("utf-8"),
        headers={"Content-Type": "application/json", "X-Dukh-Ingest-Key": ingest_key},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        print(exc.read().decode("utf-8"))
        raise SystemExit(exc.code) from exc


def main() -> None:
    parser = argparse.ArgumentParser(description="Collect local Linux state and send it to Dukh API.")
    parser.add_argument("--api", default="http://localhost:8000", help="Base URL da API")
    parser.add_argument("--ingest-key", default=os.getenv("DUKH_INGEST_KEY"), help="Chave de ingestao")
    parser.add_argument("--print-json", action="store_true", help="Imprime o relatorio coletado")
    parser.add_argument("--no-post", action="store_true", help="Nao envia para a API")
    parser.add_argument("--include-hostname", action="store_true", help="Inclui hostname real na saida local")
    args = parser.parse_args()

    report = collect_report(include_hostname=args.include_hostname)
    if args.print_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))

    if not args.no_post:
        if not args.ingest_key:
            raise SystemExit("DUKH_INGEST_KEY is required to post the report")
        result = post_report(args.api, args.ingest_key, report)
        print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()

