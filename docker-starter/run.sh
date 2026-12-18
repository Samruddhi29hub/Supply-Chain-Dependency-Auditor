#!/usr/bin/env bash
# One command (Ubuntu/macOS/Git Bash): ./run.sh
# Optional: APP_ENTRY=dashboard/app.py ./run.sh
set -euo pipefail
cd "$(dirname "$0")"
command -v docker >/dev/null 2>&1 || { echo "ERROR: Docker is not installed or not on PATH."; exit 1; }
docker info >/dev/null 2>&1 || { echo "ERROR: Docker is installed but not running. Start Docker first."; exit 1; }
docker build -t pgcp-itiss-007 .
echo "Open http://localhost:8501 (if port 8501 is busy, stop the other app first)"
docker run --rm -e APP_ENTRY="${APP_ENTRY:-app.py}" -p 8501:8501 pgcp-itiss-007
