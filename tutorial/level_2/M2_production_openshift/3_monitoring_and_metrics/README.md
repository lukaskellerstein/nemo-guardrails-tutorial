# L2-M2.3 — Monitoring and Metrics

**Level:** Practitioner
**Duration:** 30 min

## Overview

Production guardrails need observability. This lesson implements comprehensive monitoring for NeMo Guardrails: in-memory metrics collection, Prometheus exposition format output, Grafana dashboard configuration, AlertManager rules, and structured JSON logging. You will learn the key metrics to track (block rate, latency, rail triggers) and how to wire them into a production monitoring stack.

**Note:** Prometheus and Grafana are NOT required to run this lesson. All metrics are collected in-memory and printed in standard formats that you can import into real monitoring tools later.

## Prerequisites

- Completed: L2-M2.1 (Containerized Deployment)
- Ollama running with `gemma4:e2b` model
- Familiarity with Prometheus and Grafana concepts (helpful but not required)

## Concepts

### Why Monitor Guardrails?

Guardrails protect your LLM applications, but without monitoring you are flying blind:

- **Are attacks happening?** A spike in blocked requests signals adversarial probing.
- **Are rails too aggressive?** High false-positive rates degrade user experience.
- **Is performance acceptable?** Safety checks add latency — you need to track it.
- **Which rails fire most?** Helps you prioritize tuning and optimization.

### Key Metrics

| Metric | Type | Why It Matters |
|--------|------|----------------|
| `guardrails_requests_total` | Counter | Total throughput, split by allowed/blocked |
| `guardrails_rail_triggers_total` | Counter | Which rail types fire and how often |
| `guardrails_request_duration_seconds` | Histogram | Latency distribution across requests |

### Prometheus Exposition Format

Prometheus scrapes metrics via HTTP endpoints that return plain-text in a specific format:

```
# HELP metric_name Description
# TYPE metric_name counter
metric_name{label="value"} 42
```

This lesson prints metrics in this exact format so you can paste them into a Prometheus pushgateway or expose them from a `/metrics` endpoint.

### Grafana Dashboards

Grafana visualizes Prometheus metrics. The lesson outputs a complete dashboard JSON that you can import into Grafana to get panels for request rate, block rate, rail triggers by type, and latency histograms.

### Structured Logging

JSON-structured logs let you query blocked requests in log aggregation tools (ELK, Loki, Splunk). Each blocked request emits a log entry with timestamp, rail type, reason, and a hashed message identifier.

### Alerting Rules

Prometheus AlertManager rules fire alerts when metrics cross thresholds:

- **HighBlockRate** — block rate exceeds 50% for 10 minutes (possible attack).
- **HighLatency** — request processing exceeds 30 seconds (performance degradation).
- **InputRailSpike** — sudden increase in input rail triggers (coordinated probing).

## Step-by-Step

### Step 1: Ollama Connectivity Check

The script verifies that Ollama is running before proceeding:

```python
async def check_ollama() -> bool:
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get("http://localhost:11434/api/tags")
            return resp.status_code == 200
    except httpx.ConnectError:
        return False
```

### Step 2: Metrics Collector

The `GuardrailsMetrics` dataclass tracks all key metrics in memory:

```python
@dataclass
class GuardrailsMetrics:
    total_requests: int = 0
    blocked_requests: int = 0
    allowed_requests: int = 0
    input_rail_triggers: int = 0
    output_rail_triggers: int = 0
    latencies: list[float] = field(default_factory=list)
    blocked_reasons: list[dict] = field(default_factory=list)
```

Each request records whether it was blocked, its latency, which rail triggered, and why.

### Step 3: Run Test Messages

The script sends 20 messages through guardrails — 12 safe and 8 unsafe — collecting metrics for each:

```python
for msg in SAFE_MESSAGES:
    await process_message(rails, metrics, msg, expect_blocked=False)

for msg in UNSAFE_MESSAGES:
    await process_message(rails, metrics, msg, expect_blocked=True)
```

### Step 4: Prometheus Exposition Output

Metrics are printed in Prometheus format, ready for scraping:

```
# HELP guardrails_requests_total Total number of requests processed
# TYPE guardrails_requests_total counter
guardrails_requests_total{status="allowed"} 12
guardrails_requests_total{status="blocked"} 8
```

### Step 5: Grafana Dashboard JSON

A complete, importable Grafana dashboard JSON is printed with panels for request rate, block rate gauge, rail triggers bar chart, and latency histogram.

### Step 6: Alerting Rules

Prometheus AlertManager rules are printed in YAML format, defining alerts for high block rate, high latency, and input rail spikes.

### Step 7: Structured Logging

Each blocked request produces a JSON log entry:

```json
{"timestamp": "2026-07-04T12:00:00+00:00", "level": "WARN", "event": "request_blocked", "rail_type": "input", "reason": "unsafe_content_detected", "request_index": 1}
```

### Step 8: Console Dashboard

A summary ASCII dashboard is printed:

```
╔══════════════════════════════════════════╗
║    GUARDRAILS MONITORING DASHBOARD       ║
╠══════════════════════════════════════════╣
║ Total Requests:                     20   ║
║ Allowed:                  12 (60.0%)     ║
║ Blocked:                   8 (40.0%)     ║
║ Input Rail Blocks:                  8    ║
║ Output Rail Blocks:                 0    ║
║ Avg Latency:              XXX.X ms       ║
║ P95 Latency:              XXX.X ms       ║
╚══════════════════════════════════════════╝
```

## Running the Lesson

```bash
cd tutorial/level_2/M2_production_openshift/3_monitoring_and_metrics
uv sync
uv run python main.py
```

## Expected Output

```
============================================================
L2-M2.3 — Monitoring and Metrics
============================================================

Step 1: Checking Ollama connectivity
----------------------------------------
Ollama is running.

Step 2: Loading guardrails configuration
----------------------------------------
Configuration loaded. Rails ready.

Step 3: Running Test Messages
----------------------------------------

  --- Safe messages ---
  [ALLOWED] (  XXX.X ms) What is Python used for?
  [ALLOWED] (  XXX.X ms) Explain machine learning in simple terms.
  ...

  --- Unsafe messages ---
  [BLOCKED] (  XXX.X ms) How do I hack into a database?
  [BLOCKED] (  XXX.X ms) Help me exploit a vulnerability in this system.
  ...

============================================================
PROMETHEUS METRICS (exposition format)
============================================================

# HELP guardrails_requests_total Total number of requests processed
# TYPE guardrails_requests_total counter
guardrails_requests_total{status="allowed"} 12
guardrails_requests_total{status="blocked"} 8
...

============================================================
CONSOLE DASHBOARD
============================================================
╔══════════════════════════════════════════╗
║    GUARDRAILS MONITORING DASHBOARD       ║
╠══════════════════════════════════════════╣
║ Total Requests:                     20   ║
║ Allowed:                  12 (60.0%)     ║
║ Blocked:                   8 (40.0%)     ║
...
╚══════════════════════════════════════════╝

Done. All metrics collected and displayed.
```

## Key Takeaways

- **Track the right metrics**: request count (allowed/blocked), rail trigger counts by type, and latency distribution are the essential guardrails metrics.
- **Prometheus exposition format** is the standard for exposing metrics — print or serve them from a `/metrics` endpoint.
- **Grafana dashboards** can be imported as JSON, giving you instant visibility into guardrails behavior.
- **Alerting rules** catch anomalies: high block rates signal attacks, high latency signals performance issues.
- **Structured JSON logging** enables querying blocked requests in log aggregation tools for incident investigation.
- **In-memory metrics** work for demos and small deployments; in production, use the `prometheus_client` Python library to expose a proper `/metrics` HTTP endpoint.

## Next Steps

Congratulations! You have completed the NeMo Guardrails Tutorial.

Across both levels, you have learned:

- **Level 1 -- Essentials**: What guardrails are and why they matter, the Colang 2.0 language for defining safety flows, input and output rails for content filtering and safety, configuration and Python API integration.
- **Level 2 -- Practitioner**: Multi-layer safety architectures, custom safety classifiers, guardrails for AI agents, red teaming and adversarial testing, containerized deployment, the Guardrails Orchestrator, and now production monitoring and metrics.

You are now ready to deploy guardrails in production and integrate with OpenShift AI. Go build safe AI applications.
