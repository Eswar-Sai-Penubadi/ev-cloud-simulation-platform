#!/usr/bin/env bash
set -euo pipefail
API="${API:-http://localhost:8080}"
BODY='{"name":"smoke check","duration_s":60,"profile":"city","mass_kg":1500,"payload_kg":0,"slope_deg":0,"ambient_c":25,"battery_kwh":40,"fault":"none"}'
ID="$(curl -fsS -X POST "$API/api/runs" -H 'Content-Type: application/json' -d "$BODY" | python3 -c 'import json,sys; print(json.load(sys.stdin)["runId"])')"
echo "Submitted run $ID"
for _ in $(seq 1 90); do
  STATUS="$(curl -fsS "$API/api/runs/$ID" | python3 -c 'import json,sys; print(json.load(sys.stdin)["status"])')"
  echo "status=$STATUS"
  if [[ "$STATUS" == COMPLETED ]]; then curl -fsS "$API/api/runs/$ID/result" >/dev/null; echo "Result is readable."; exit 0; fi
  [[ "$STATUS" == FAILED ]] && exit 1
  sleep 2
done
echo "Timed out waiting for run $ID" >&2
exit 1
