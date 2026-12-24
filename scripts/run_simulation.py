#!/usr/bin/env python3
"""Run the EV model locally and save telemetry and a compact KPI report."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "simulator"))
from model import run_simulation  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", type=Path, default=ROOT / "simulator/sample_scenario.json")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results")
    args = parser.parse_args()

    scenario = json.loads(args.scenario.read_text())
    result = run_simulation(scenario)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    result_path = args.output_dir / "local_simulation_result.json"
    kpis_path = args.output_dir / "local_simulation_kpis.json"
    result_path.write_text(json.dumps(result, indent=2) + "\n")

    samples = result["series"]
    soc_used = samples[0]["soc"] - samples[-1]["soc"]
    energy_kwh = soc_used * scenario.get("battery_kwh", 40)
    distance = result["distance_km"]
    kpis = {
        "scenario_name": scenario["name"],
        "duration_s": scenario["duration_s"],
        "sample_count": len(samples),
        "distance_km": distance,
        "soc_start": samples[0]["soc"],
        "soc_end": samples[-1]["soc"],
        "soc_used_pct": round(soc_used * 100, 2),
        "estimated_energy_kwh": round(energy_kwh, 3),
        "wh_per_km": round(1000 * energy_kwh / distance, 1) if distance else None,
        "peak_temp_c": max(point["temp_c"] for point in samples),
        "minimum_voltage_v": min(point["voltage"] for point in samples),
        "result_file": str(result_path),
    }
    kpis_path.write_text(json.dumps(kpis, indent=2) + "\n")
    print(json.dumps(kpis, indent=2))


if __name__ == "__main__":
    main()
