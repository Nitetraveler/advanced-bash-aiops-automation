# Advanced Bash Automation for AIOps

## Building a Robust Log-Anomaly Detection and Alerting Script

**Author:** Tariq Hussain  
**Completed:** 4 December 2026  
**Platform:** Ubuntu 24.04 LTS  
**Status:** 100% Technical Laboratory Validation

![Final Validation](portfolio/summary/25-final-validation.png)

![Bash](https://img.shields.io/badge/Bash-Automation-green)
![Docker](https://img.shields.io/badge/Docker-Enabled-blue)
![Validation](https://img.shields.io/badge/Validation-16%2F16-brightgreen)
![Bats](https://img.shields.io/badge/Bats-16%2F16-brightgreen)
![Challenge](https://img.shields.io/badge/Challenge-4%2F4-brightgreen)

## Project Overview

A complete AIOps automation laboratory implementing
statistical log anomaly detection, multi-source collection,
reliable webhook alerting, offline recovery, service
attribution and scheduled operations using advanced Bash.

## System Architecture

![Architecture](portfolio/architecture/01-system-architecture.png)

## Verified Results

| Metric | Result |
|---|---:|
| Mandatory tasks | 7/7 |
| Original validation | 16/16 |
| Challenge components | 4/4 |
| Automated Bats tests | 16/16 |
| Failed final checks | 0 |
| Original log lines | 1202 |
| Valid events | 1200 |
| Error events | 87 |
| Detected anomalous minutes | 3 |
| Incident Z-score | 4.36 |
| Incident average latency | 973.5 ms |
| Leading incident service | checkout |
| Recovered queued alerts | 3/3 |
| Remaining queued alerts | 0 |
| Deduplication key limit | 1000 |
| Professional graphics | 30 |

## Mandatory Tasks

| Task | Implementation | Status |
|---|---|---|
| 1 | Robust Bash CLI and configuration | PASS |
| 2 | Synthetic logs and text processing | PASS |
| 3 | Statistical anomaly detection | PASS |
| 4 | File, journald and Docker collection | PASS |
| 5 | Reliable webhook alerting | PASS |
| 6 | Automated regression testing | PASS |
| 7 | Systemd and cron scheduling | PASS |

## Statistical Analytics

![Error Timeline](portfolio/analytics/09-error-timeline.png)

![Latency Timeline](portfolio/analytics/10-latency-timeline.png)

![Z-score Timeline](portfolio/analytics/11-zscore-timeline.png)

The detector uses population Z-scores and independent
latency thresholds to identify anomalous minute buckets.

Default rules:

- Error spike: Z-score >= 3 and at least 3 errors.
- High latency: average latency >= 500 milliseconds.

## Challenge Extension

- Offline alert replay using the -r option.
- Service attribution through the top_service field.
- Bounded deduplication history of 1000 keys.
- Five additional automated challenge tests.

![Replay Recovery](portfolio/reliability/17-replay-recovery.png)

![Bounded State](portfolio/reliability/19-bounded-state.png)

## Incident Detection

| Minute | Errors | Events | Latency ms | Z-score | Service |
|---|---:|---:|---:|---:|---|
| 10:30 | 10 | 20 | 973.5 | 4.36 | checkout |
| 10:31 | 10 | 20 | 973.5 | 4.36 | checkout |
| 10:32 | 10 | 20 | 973.5 | 4.36 | checkout |

## Technology Stack

Bash, AWK, sed, grep, jq, Python, Docker, systemd,
journald, cron, curl, flock, SHA256, Bats, ShellCheck,
Matplotlib and NumPy.

## Repository Structure

| Directory | Purpose |
|---|---|
| bin | Executable CLI and log generator |
| lib | Collection, detection and alerting libraries |
| etc | Configuration |
| data | Synthetic datasets |
| tests | Automated tests |
| webhook | Python HTTP receiver |
| systemd | Service and timer definitions |
| scratch | Fault injection utility |
| reports | Measured analytical reports |
| evidence | Execution and validation evidence |
| portfolio | 30 professional graphics |
| docs | Technical documentation |
| tools | Portfolio generation utilities |

## Quick Start

    git clone https://github.com/Nitetraveler/advanced-bash-aiops-automation.git
    cd advanced-bash-aiops-automation

Inspect configuration:

    bin/aiops-detect -p

Execute deterministic anomaly detection:

    bin/aiops-detect -s file -f data/app.log -n

An exit status of 2 indicates detected anomalies.

## Documentation

- [Reproduction Guide](docs/REPRODUCTION.md)
- [Technical Architecture](docs/ARCHITECTURE.md)
- [Operational Runbook](docs/OPERATIONS.md)
- [Security and Reliability](docs/SECURITY.md)
- [Validation Report](docs/VALIDATION.md)
- [Complete Portfolio Gallery](portfolio/README.md)

## Validation Evidence

- [Original Validator](evidence/final-original-validation.log)
- [Challenge Validation](evidence/final-challenge-validation.log)
- [Automated Tests](evidence/challenge-bats-validation.log)
- [Replay Validation](evidence/challenge-replay.log)
- [Portfolio Manifest](reports/portfolio-manifest.json)

## Scope and Limitations

This educational implementation uses deterministic
synthetic data and controlled fault injection.

Local deduplication does not guarantee exactly-once
network delivery. The demonstration webhook is intended
for localhost use and does not implement authentication
or TLS.

The 100% validation result refers to laboratory
acceptance checks, not universal detection accuracy.

## Author

**Tariq Hussain**

AIOps | DevOps | Linux Automation | Observability |
Reliability Engineering

![Project Completion](portfolio/summary/30-project-completion.png)

- [Public Repository Privacy Review](docs/PRIVACY.md)
