#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if ! command -v waydroid >/dev/null 2>&1; then
  echo "waydroid command not found."
  exit 1
fi
if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 not found."
  exit 1
fi
echo "This server uses a small, fixed set of Waydroid input commands."
echo "It runs as root so it can use 'waydroid shell' without asking for sudo on every button press."
sudo -v
sudo --preserve-env=REMOTE_PORT python3 server.py
