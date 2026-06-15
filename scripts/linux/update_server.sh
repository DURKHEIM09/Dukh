#!/usr/bin/env bash
set -euo pipefail

echo "== System update preview =="

if command -v apt-get >/dev/null 2>&1; then
  sudo apt-get update
  apt list --upgradable 2>/dev/null || true
  echo
  echo "To apply updates manually, run:"
  echo "sudo apt-get upgrade"
  exit 0
fi

if command -v dnf >/dev/null 2>&1; then
  sudo dnf check-update || true
  echo
  echo "To apply updates manually, run:"
  echo "sudo dnf upgrade"
  exit 0
fi

echo "No supported package manager found."

