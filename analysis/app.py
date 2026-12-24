"""Deterministic KPI and anomaly analysis over completed simulation objects."""
import json, os
import boto3
from flask import Flask, jsonify

app = Flask(__name__)
s3 = boto3.client("s3", endpoint_url=os.getenv("AWS_ENDPOINT_URL") or None,
                  region_name=os.getenv("AWS_REGION", "ap-south-1"))
BUCKET = os.getenv("BUCKET", "sim-data")


def load(run_id):
    obj = s3.get_object(Bucket=BUCKET, Key=f"results/{run_id}.json")
    return json.loads(obj["Body"].read())


def kpis(result):
    samples = result["series"]
    used = samples[0]["soc"] - samples[-1]["soc"]
    capacity = result["scenario"].get("battery_kwh", 40)
    energy = used * capacity
    distance = result["distance_km"]
    return {"distance_km": distance, "soc_used_pct": round(used * 100, 2),
            "energy_kwh": round(energy, 3),
            "wh_per_km": round(1000 * energy / distance, 1) if distance else None,
            "est_range_km": round(distance / used, 1) if used > 0 else None,
            "peak_temp_c": max(p["temp_c"] for p in samples),
            "min_voltage": min(p["voltage"] for p in samples)}


def flags(values):
    out = []
    if values["peak_temp_c"] > 55: out.append("Battery temperature above 55 C")
    if values["wh_per_km"] and values["wh_per_km"] > 220: out.append("Energy use unusually high")
    if values["est_range_km"] and values["est_range_km"] < 150: out.append("Estimated range below 150 km")
    return out


@app.get("/health")
def health(): return {"status": "ok"}


@app.get("/kpis/<run_id>")
def get_kpis(run_id):
    try:
        values = kpis(load(run_id)); return jsonify({**values, "flags": flags(values)})
    except s3.exceptions.NoSuchKey: return jsonify({"error": "result not found"}), 404
    except Exception as exc: return jsonify({"error": str(exc)}), 503


@app.get("/compare")
def compare():
    from flask import request
    ids = [value for value in request.args.get("ids", "").split(",") if value]
    return jsonify({run_id: kpis(load(run_id)) for run_id in ids})


@app.post("/summary/<run_id>")
def summary(run_id):
    values = kpis(load(run_id)); alerts = flags(values)
    narrative = ("Simulation completed with no rule-based anomalies." if not alerts
                 else "Simulation completed with the following rule-based findings: " + "; ".join(alerts) + ".")
    if os.getenv("LLM_PROVIDER") == "anthropic" and os.getenv("ANTHROPIC_API_KEY"):
        import anthropic
        prompt = ("Summarize these deterministic vehicle simulation KPIs in four sentences and one suggestion. "
                  "Use only supplied numeric values; do not invent numbers. KPIs: " + json.dumps(values) +
                  " Flags: " + json.dumps(alerts))
        response = anthropic.Anthropic().messages.create(model=os.getenv("LLM_MODEL", "claude-sonnet-4-5"),
                   max_tokens=300, messages=[{"role": "user", "content": prompt}])
        narrative = response.content[0].text
    return jsonify({"summary": narrative, "kpis": values, "flags": alerts,
                    "source": "llm" if os.getenv("LLM_PROVIDER") == "anthropic" else "rules"})


if __name__ == "__main__": app.run(host="0.0.0.0", port=5000)
