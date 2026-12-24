#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
docker compose up -d localstack redis
until curl -fsS http://localhost:4566/_localstack/health >/dev/null; do sleep 2; done
export AWS_ACCESS_KEY_ID=test AWS_SECRET_ACCESS_KEY=test AWS_DEFAULT_REGION=ap-south-1
aws --endpoint-url=http://localhost:4566 s3 mb s3://sim-data 2>/dev/null || true
aws --endpoint-url=http://localhost:4566 dynamodb describe-table --table-name sim_runs >/dev/null 2>&1 || aws --endpoint-url=http://localhost:4566 dynamodb create-table --table-name sim_runs --attribute-definitions AttributeName=runId,AttributeType=S --key-schema AttributeName=runId,KeyType=HASH --billing-mode PAY_PER_REQUEST
echo "LocalStack bucket and DynamoDB table are ready."
