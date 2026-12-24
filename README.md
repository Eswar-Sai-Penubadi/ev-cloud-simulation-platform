# EV Cloud Simulation Platform

[**Compare payloads**](https://eswar-sai-penubadi.github.io/Eswar-Sai-Penubadi/#drive) · [Dashboard screenshot](https://github.com/Eswar-Sai-Penubadi/ev-cloud-simulation-platform/releases/download/v1.0.0/dashboard.png) · [Release v1.0.0](https://github.com/Eswar-Sai-Penubadi/ev-cloud-simulation-platform/releases/tag/v1.0.0)

Run electric vehicle scenarios in parallel and explore the telemetry in a React dashboard. A Spring Boot API accepts each request immediately, while Python workers run the drive model in the background. Docker Compose runs the full stack locally with Redis and LocalStack.

![EV simulation dashboard with a completed drive and telemetry](https://github.com/Eswar-Sai-Penubadi/ev-cloud-simulation-platform/releases/download/v1.0.0/dashboard.png)

[Quick start](#quick-start) · [Sample results](#sample-results) · [Architecture](#architecture) · [REST API](#rest-api) · [Tests](#tests)

## Quick start

Install Docker with the Compose plugin. The containers include Java, Python and Node.js. LocalStack provides S3 and DynamoDB on your machine, so you can run the demo without an AWS account.

```bash
git clone https://github.com/Eswar-Sai-Penubadi/ev-cloud-simulation-platform.git
cd ev-cloud-simulation-platform
docker compose up --build -d
docker compose ps
```

Open the [dashboard](http://localhost:5173) once [API health](http://localhost:8080/actuator/health) reports `UP`. For a first experiment, set **Batch runs** to **3** and select **Launch 3 runs**. This varies payload across 0, 250 and 500 kg. Select a completed run to inspect battery power, state of charge, temperature and speed. **Explain results** shows the rule-based findings.

To stop the stack, run `docker compose down`. The named LocalStack volume stays on disk. If a run stalls, check `docker compose logs --tail=80 init-aws api worker analysis`.

## Sample results

You can reproduce the [30-minute city drive](simulator/sample_scenario.json) with Python alone. This path skips the web services and writes a report and one telemetry sample per simulated second to `results/`.

```bash
python3 scripts/run_simulation.py
```

With a 1,500 kg vehicle, 200 kg payload, 40 kWh battery, 2° climb and 30 °C ambient temperature, the model travels **15.144 km** and uses **3.988 kWh**. See the [reference report](examples/city_kpis.json) for all 1,800 samples' aggregate values.

To see how payload affects energy use, keep the same scenario and vary only the load.

| Payload | Distance | Energy used | Consumption | Peak temperature |
| ---: | ---: | ---: | ---: | ---: |
| 0 kg | 15.144 km | 3.552 kWh | 234.6 Wh/km | 31.393 °C |
| 250 kg | 15.144 km | 4.097 kWh | 270.5 Wh/km | 31.853 °C |
| 500 kg | 15.144 km | 4.642 kWh | 306.5 Wh/km | 32.380 °C |

The speed profile fixes the distance. In this uphill example, the heavier vehicle needs more energy to follow that same profile. These figures come from a simplified model with synthetic drive cycles.

## Architecture

```mermaid
flowchart TD
  UI["React dashboard"] -->|"Submit and poll"| API["Spring Boot API"]
  API -->|"Queue run ID"| Q[("Redis")]
  Q -->|"Claim run"| W["Python workers"]
  API -->|"Store input"| S[("S3")]
  API -->|"Create and read status"| D[("DynamoDB")]
  W -->|"Read input and write telemetry"| S
  W -->|"Update status"| D
  API -->|"Request KPIs"| A["Flask analysis"]
  A -->|"Read telemetry"| S
```

The API sends only the run ID through Redis. Larger scenario and result documents stay in S3. Two workers consume the queue by default. The dashboard polls every two seconds and fetches charts after the run completes.

| Directory | Responsibility |
| --- | --- |
| [api/](api/) | Java 17, Spring Boot, input validation, storage and job submission |
| [simulator/](simulator/) | Longitudinal drive model, battery model, fault simulation and queue consumer |
| [analysis/](analysis/) | Energy, range, thermal metrics and summary rules |
| [frontend/](frontend/) | React, Vite, Recharts and Nginx reverse proxy |
| [scripts/](scripts/) | Standalone simulation, smoke test, benchmark and local deployment helpers |
| [k8s/](k8s/) | Experimental local manifests and Helm chart for the API and workers |
| [tests/](tests/) · [examples/](examples/) | Regression checks and reference output |

## REST API

Use [Swagger UI](http://localhost:8080/swagger-ui.html) to explore the schema, or submit the sample from the repository root.

```bash
curl -fsS http://localhost:8080/api/runs \
  -H 'Content-Type: application/json' \
  --data-binary @simulator/sample_scenario.json
```

The API returns HTTP `202 Accepted` with a `runId`. Follow that ID through `QUEUED`, `RUNNING` and either `COMPLETED` or `FAILED`.

| Method | Route | Returns |
| --- | --- | --- |
| POST | `/api/runs` | New run and ID |
| GET | `/api/runs` | Runs in reverse creation order |
| GET | `/api/runs/{id}` | Current status and any error |
| GET | `/api/runs/{id}/result` | Completed telemetry |
| GET | `/api/runs/{id}/kpis` | Calculated metrics and flags |
| POST | `/api/runs/{id}/summary` | Summary of completed results |

Choose `city` or `highway` and a duration from 60 to 7,200 seconds. Fault options are `none`, `poor_cooling`, `cell_imbalance` and `sensor_drift`. See [ScenarioRequest.java](api/src/main/java/com/simplatform/api/model/ScenarioRequest.java) for the remaining bounds.

## Recovering interrupted jobs

Redis wakes workers. A conditional DynamoDB update assigns a 120-second lease, and only its current owner can complete the job. Every 30 seconds workers also scan for stranded queue entries and expired leases. A repeated delivery cannot claim a completed job. A conditional S3 write protects an existing result if a worker exits after uploading it.

This is an at-least-once design. A long drive can be computed twice if it exceeds the lease. A larger deployment would need lease renewal, bounded retries and an indexed recovery queue in place of table scans.

## Tests

```bash
# After installing backend/requirements.txt
python3 -m unittest discover -s tests -v

# With the stack running, Bash, curl and Python 3
bash scripts/smoke.sh
COUNT=10 bash scripts/benchmark.sh
```

To compare worker counts, use `docker compose up -d --scale worker=4` and repeat the benchmark. It measures elapsed time for the batch, including submission and polling.

## Local deployment notes

- Compose binds services to localhost. It exposes the dashboard on 5173, API on 8080, analysis on 5001, Redis on 6379 and LocalStack on 4566. The [Compose file](docker-compose.yml) initializes the `sim-data` bucket and `sim_runs` table.
- Summaries use local rules by default. Enabling the optional Anthropic integration sends computed metrics and flags to that provider. Keep any API key outside version control.
- The Kubernetes examples cover part of the stack. Compose is the complete local setup, including the dashboard, storage initialization and analysis service.
- A shared deployment would need authentication and access controls. The simulation is intended for software experiments and has no vehicle-level validation.

**Related project** · [EV Risk Advisor](https://github.com/Eswar-Sai-Penubadi/ev-risk-advisor) predicts a scenario's risk label before running a similar drive model.
