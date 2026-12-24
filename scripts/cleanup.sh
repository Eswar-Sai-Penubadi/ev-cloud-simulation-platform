#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
docker compose down --remove-orphans
echo "Stopped the local stack. LocalStack data volume is preserved; use 'docker compose down -v' to erase it."
