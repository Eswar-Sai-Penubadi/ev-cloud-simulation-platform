"""DynamoDB owns the lease. Redis is a low-latency wake-up signal."""

import json
import os
import time
import traceback
import uuid
from model import run_simulation

LEASE_SECONDS = 120
RESCAN_SECONDS = 30


def claim(table, run_id, owner, now):
    try:
        table.update_item(
            Key={"runId": run_id},
            ConditionExpression="#s=:q OR (#s=:r AND (leaseUntil<=:t OR (attribute_not_exists(leaseUntil) AND updatedAt<=:old)))",
            UpdateExpression="SET #s=:r, updatedAt=:t, leaseUntil=:end, leaseOwner=:owner",
            ExpressionAttributeNames={"#s": "status"},
            ExpressionAttributeValues={
                ":r": "RUNNING",
                ":q": "QUEUED",
                ":t": now,
                ":old": now - LEASE_SECONDS,
                ":end": now + LEASE_SECONDS,
                ":owner": owner,
            },
        )
    except table.meta.client.exceptions.ConditionalCheckFailedException:
        return False
    return True


def finish(table, run_id, owner, status, value):
    attr = "result_key" if status == "COMPLETED" else "error"
    table.update_item(
        Key={"runId": run_id},
        ConditionExpression="leaseOwner=:owner AND #s=:running",
        UpdateExpression="SET #s=:s, updatedAt=:t, #attr=:v REMOVE leaseUntil, leaseOwner",
        ExpressionAttributeNames={"#s": "status", "#attr": attr},
        ExpressionAttributeValues={
            ":running": "RUNNING",
            ":owner": owner,
            ":s": status,
            ":v": value,
            ":t": int(time.time()),
        },
    )


def recoverable(table, now):
    cursor = {}
    while True:
        page = table.scan(
            **cursor,
            ProjectionExpression="runId, #s, updatedAt, leaseUntil",
            ExpressionAttributeNames={"#s": "status"},
        )
        for r in page["Items"]:
            if (
                r["status"] == "QUEUED"
                and r.get("updatedAt", now) <= now - RESCAN_SECONDS
            ):
                yield r["runId"]
            if (
                r["status"] == "RUNNING"
                and r.get("leaseUntil", r.get("updatedAt", now) + LEASE_SECONDS) <= now
            ):
                yield r["runId"]
        if not page.get("LastEvaluatedKey"):
            break
        cursor = {"ExclusiveStartKey": page["LastEvaluatedKey"]}


def process(table, s3, bucket, run_id):
    owner = uuid.uuid4().hex
    if not claim(table, run_id, owner, int(time.time())):
        return False
    body = s3.get_object(Bucket=bucket, Key=f"scenarios/{run_id}.json")["Body"].read()
    try:
        result = run_simulation(json.loads(body))
    except (KeyError, TypeError, ValueError, ArithmeticError) as exc:
        finish(table, run_id, owner, "FAILED", str(exc)[:500])
        raise
    key = f"results/{run_id}.json"
    try:
        s3.put_object(
            Bucket=bucket,
            Key=key,
            IfNoneMatch="*",
            Body=json.dumps(result),
            ContentType="application/json",
        )
    except s3.exceptions.ClientError as exc:
        # The previous owner may have crashed after persisting the immutable result.
        if exc.response["ResponseMetadata"]["HTTPStatusCode"] != 412:
            raise
    finish(table, run_id, owner, "COMPLETED", key)
    return True


def main():
    import redis
    import boto3

    config = dict(
        endpoint_url=os.getenv("AWS_ENDPOINT_URL") or None,
        region_name=os.getenv("AWS_REGION", "ap-south-1"),
    )
    s3 = boto3.client("s3", **config)
    table = boto3.resource("dynamodb", **config).Table(os.getenv("TABLE", "sim_runs"))
    bucket = os.getenv("BUCKET", "sim-data")
    if os.getenv("MODE", "loop") == "once":
        process(table, s3, bucket, os.environ["RUN_ID"])
        return
    queue = redis.Redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379"))
    next_scan = 0
    while True:
        try:
            if time.monotonic() >= next_scan:
                next_scan = time.monotonic() + RESCAN_SECONDS
                for run_id in recoverable(table, int(time.time())):
                    try:
                        process(table, s3, bucket, run_id)
                    except Exception:
                        traceback.print_exc()
            item = queue.blpop("sim:queue", timeout=5)
            if item:
                process(table, s3, bucket, item[1].decode())
        except Exception:
            traceback.print_exc()
            time.sleep(1)


if __name__ == "__main__":
    main()
