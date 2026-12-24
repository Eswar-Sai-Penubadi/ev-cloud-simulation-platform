#!/usr/bin/env bash
set -euo pipefail
API="${API:-http://localhost:8080}"
COUNT="${COUNT:-100}"
TIMEOUT="${TIMEOUT:-1800}"
BATCH="benchmark-$(date +%s)-$$"
START="$(date +%s)"
for i in $(seq 1 "$COUNT"); do
  curl -fsS -X POST "$API/api/runs" -H 'Content-Type: application/json' -d "{\"name\":\"$BATCH-$i\",\"duration_s\":60,\"profile\":\"city\",\"mass_kg\":1500,\"payload_kg\":$((i % 501)),\"slope_deg\":1,\"ambient_c\":25,\"battery_kwh\":40,\"fault\":\"none\"}" >/dev/null
done
echo "Submitted $COUNT runs; waiting for completion..."
while true; do
  DATA="$(curl -fsS "$API/api/runs")"
  read -r COMPLETED FAILED < <(python3 -c 'import json,sys; a=json.load(sys.stdin); prefix=sys.argv[1]; print(sum(x["status"]=="COMPLETED" and x["name"].startswith(prefix+"-") for x in a), sum(x["status"]=="FAILED" and x["name"].startswith(prefix+"-") for x in a))' "$BATCH" <<<"$DATA")
  echo "completed=$COMPLETED failed=$FAILED / $COUNT"
  [[ "$COMPLETED" -ge "$COUNT" ]] && break
  [[ "$FAILED" -gt 0 ]] && { echo "At least one benchmark run failed." >&2; exit 1; }
  NOW="$(date +%s)"
  if (( NOW - START >= TIMEOUT )); then echo "Benchmark timed out." >&2; exit 1; fi
  sleep 2
done
END="$(date +%s)"
echo "RESULT count=$COUNT seconds=$((END-START)) workers=${WORKERS:-compose-default}"
