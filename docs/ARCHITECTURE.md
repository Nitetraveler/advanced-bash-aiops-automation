# Technical Architecture

Author: Tariq Hussain

## System Overview

The AIOps detector implements a modular Bash pipeline
for collecting, processing and analysing application logs.

![Architecture](../portfolio/architecture/01-system-architecture.png)

## Processing Pipeline

1. Load configuration defaults.
2. Load trusted configuration file.
3. Apply CLI overrides.
4. Validate inputs and dependencies.
5. Collect file, journal or Docker logs.
6. Normalize and sort events.
7. Aggregate minute-level statistics.
8. Calculate population Z-scores.
9. Apply error and latency detection rules.
10. Attribute errors to the leading service.
11. Generate JSON or TSV output.
12. Deliver alerts unless dry-run mode is enabled.

## Component Responsibilities

| Component | Responsibility |
|---|---|
| bin/aiops-detect | CLI orchestration |
| bin/gen-logs | Synthetic log generation |
| lib/common.sh | Shared logging and helpers |
| lib/collect.sh | Multi-source collection |
| lib/detect.sh | Statistical detection |
| lib/alert.sh | Delivery, deduplication and replay |
| webhook/receiver.py | HTTP alert receiver |
| systemd/ | Scheduled automation |
| tests/ | Automated validation |

## Statistical Model

Population Z-score:

    z = (x - mean) / population_standard_deviation

Default detection rules:

- Z-score >= 3 and error count >= 3.
- Average latency >= 500 milliseconds.
- Either rule can independently identify anomalies.
- Zero standard deviation produces a Z-score of zero.

![Detection](../portfolio/architecture/04-detection-engine.png)

## Alerting Architecture

Alerts are delivered through HTTP POST requests.

Failed deliveries use exponential retry delays before
being retained in a persistent offline spool.

Exclusive flock locking coordinates concurrent operations.

Successful alert keys are retained in a bounded history
of up to 1000 entries.

![Alert Delivery](../portfolio/architecture/05-alert-delivery.png)

## Offline Replay

The replay option processes queued payloads without
collecting new application logs.

Failed payloads remain queued. Successful deliveries
are removed through atomic spool replacement.

![Replay](../portfolio/architecture/06-replay-workflow.png)

## Scheduled Automation

Systemd provides a two-minute execution schedule.
Cron provides an alternative five-minute schedule.

![Scheduling](../portfolio/architecture/08-scheduled-automation.png)
