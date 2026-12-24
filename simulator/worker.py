"""Redis queue consumer. Set MODE=once and RUN_ID for Kubernetes Jobs."""
import json, os, time, traceback
import boto3
import redis
from model import run_simulation

ENDPOINT = os.getenv("AWS_ENDPOINT_URL") or None
REGION = os.getenv("AWS_REGION", "ap-south-1")
BUCKET, TABLE = os.getenv("BUCKET", "sim-data"), os.getenv("TABLE", "sim_runs")
s3 = boto3.client("s3", endpoint_url=ENDPOINT, region_name=REGION)
db = boto3.resource("dynamodb", endpoint_url=ENDPOINT, region_name=REGION).Table(TABLE)


def set_status(run_id, status, extra=None, error=None):
    expr = "SET #s=:s, updatedAt=:u"
    names, values = {"#s": "status"}, {":s": status, ":u": int(time.time())}
    if extra:
        expr += ", result_key=:k"; values[":k"] = extra
    if error:
        expr += ", error=:e"; values[":e"] = error[:500]
    db.update_item(Key={"runId": run_id}, UpdateExpression=expr,
                   ExpressionAttributeNames=names, ExpressionAttributeValues=values)


def process(run_id):
    try:
        set_status(run_id, "RUNNING")
        body = s3.get_object(Bucket=BUCKET, Key=f"scenarios/{run_id}.json")["Body"].read()
        result = run_simulation(json.loads(body))
        key = f"results/{run_id}.json"
        s3.put_object(Bucket=BUCKET, Key=key, Body=json.dumps(result), ContentType="application/json")
        set_status(run_id, "COMPLETED", key)
    except Exception as exc:
        print(f"run failed {run_id}: {exc}"); traceback.print_exc()
        set_status(run_id, "FAILED", error=str(exc))
        raise


if __name__ == "__main__":
    if os.getenv("MODE", "loop") == "once":
        process(os.environ["RUN_ID"])
    else:
        queue = redis.Redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379"))
        while True:
            item = queue.blpop("sim:queue", timeout=5)
            if item:
                try: process(item[1].decode())
                except Exception: pass
