# Operational Runbook

Author: Tariq Hussain

## Inspect Configuration

    bin/aiops-detect -p

## File Detection

    bin/aiops-detect -s file -f data/app.log -n

## Journal Detection

    bin/aiops-detect -s journal -m 10 -n

## Docker Detection

    bin/aiops-detect -s docker -c aiops-app -m 5 -n

## TSV Output

    bin/aiops-detect -s file -f data/app.log -o tsv -n

## Webhook Health

    curl -fsS http://127.0.0.1:8080/health

## Inspect Received Alerts

    curl -fsS http://127.0.0.1:8080/alerts | jq -s .

## Offline Replay

    bin/aiops-detect -r

Exit 0 indicates successful or empty replay.
Exit 1 indicates incomplete or deferred replay.

## Scheduler Inspection

    systemctl status aiops-detect.timer
    systemctl list-timers aiops-detect.timer
    systemctl status aiops-detect.service
    journalctl -t aiops-detect --no-pager

## Controlled Fault Injection

    bash scratch/inject-fault.sh

Use only against the dedicated laboratory container.

## Webhook Outage Simulation

Pause scheduled execution before testing.

    sudo systemctl stop aiops-detect.timer
    sudo systemctl stop aiops-detect.service
    touch webhook/data/FAIL

Restore normal operations:

    rm -f webhook/data/FAIL
    bin/aiops-detect -r
    sudo systemctl start aiops-detect.timer

## Exit Codes

| Code | Meaning |
|---|---|
| 0 | No anomalies or successful replay |
| 1 | Runtime failure or incomplete replay |
| 2 | Anomalies detected |
| 3 | Missing dependency |
| 64 | Invalid command-line usage |

## Troubleshooting

- Verify Docker and journal permissions.
- Inspect the selected log source.
- Confirm webhook health.
- Check configuration and detection thresholds.
- Review retry and spool evidence.
- Preserve queued alerts until successful recovery.
- Treat exit code 2 as an anomaly result.

## Maintenance

Preserve source code, reports and validation evidence
before removing laboratory runtime services.
