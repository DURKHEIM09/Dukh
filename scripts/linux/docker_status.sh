#!/usr/bin/env bash
set -euo pipefail

if ! command -v docker >/dev/null 2>&1; then
  echo "docker_not_installed"
  exit 0
fi

docker ps --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'

