# Complete Laboratory Reproduction Guide

Author: Tariq Hussain

## 1. Environment Requirements

- Ubuntu 24.04 LTS
- Dedicated laboratory instance
- Docker Engine
- Bash
- systemd and cron
- sudo access
- At least 2 CPU cores and 4 GB recommended RAM

## 2. Install Dependencies

    sudo apt-get update
    sudo apt-get install -y git curl jq shellcheck \
      bats acl cron python3 python3-matplotlib \
      python3-numpy

The original laboratory used Bats 1.11.0.
Use that version or a compatible newer release.

Docker Engine must be installed separately if absent.

Ensure the laboratory user can access Docker and
read the system journal.

Docker group membership is effectively privileged.
Use a dedicated laboratory environment.

## 3. Clone Repository

    git clone https://github.com/Nitetraveler/advanced-bash-aiops-automation.git "$HOME/aiops-lab"
    cd "$HOME/aiops-lab"
    mkdir -p state webhook/data
    source env.sh

## 4. Verify Repository Integrity

    sha256sum -c evidence/SHA256SUMS

All published files should pass checksum verification.

## 5. Generate Synthetic Dataset

    bin/gen-logs > /tmp/aiops-reproduced.log
    cmp /tmp/aiops-reproduced.log data/app.log

Expected results:

- 1202 input lines
- 1200 valid events
- 87 error events
- 60 minute buckets

## 6. Inspect Configuration

    bin/aiops-detect -p

## 7. Execute File Detection

    bin/aiops-detect -s file -f data/app.log -n

Expected:

- Three anomalous minutes
- Z-score 4.36
- Average incident latency 973.5 ms
- Top service checkout
- Exit status 2

## 8. Start Webhook Receiver

    docker run -d \
      --name aiops-webhook \
      --restart unless-stopped \
      --user "$(id -u):$(id -g)" \
      -p 127.0.0.1:8080:8080 \
      -v "$PWD/webhook:/app:ro" \
      -v "$PWD/webhook/data:/data" \
      python:3.12-slim \
      python /app/receiver.py

Verify receiver health:

    curl -fsS http://127.0.0.1:8080/health

## 9. Start Application Log Generator

    docker run -d \
      --name aiops-app \
      --restart unless-stopped \
      alpine:3.19 sh -c '
    while true; do
      ts=$(date -u +%Y-%m-%dT%H:%M:%SZ)
      if [ -f /tmp/fault ]; then
        echo "$ts level=ERROR service=web status=503 latency_ms=1500 msg=backend-unavailable"
      else
        echo "$ts level=INFO service=web status=200 latency_ms=45 msg=ok"
      fi
      sleep 1
    done'

## 10. Generate Initial Alerts

    bin/aiops-detect -s file -f data/app.log

Expected exit status: 2.

A fresh receiver and empty deduplication state should
produce three initial alerts.

Inspect delivered alerts:

    curl -fsS http://127.0.0.1:8080/alerts | jq -s .

## 11. Verify Deduplication

Repeat the previous detection command.

The receiver should not receive duplicate alerts for
the same source, minute and detection reasons.

## 12. Verify Journal Collection

    for i in 1 2 3 4 5; do
      logger -t aiops-demo \
        'level=ERROR service=auth status=500 latency_ms=800 msg=test'
    done

    bin/aiops-detect -s journal -m 5 -n

## 13. Verify Docker Collection

    bin/aiops-detect -s docker -c aiops-app -m 2 -n

## 14. Controlled Fault Injection

    bash scratch/inject-fault.sh

The utility injects a temporary application fault
and removes it through its cleanup trap.

## 15. Offline Alert Recovery

Perform this test before enabling scheduled automation.

    touch webhook/data/FAIL

    bin/aiops-detect -s file -f data/app-hour11.log

The detector should retain failed alerts in the spool.

    bin/aiops-detect -r

Expected replay exit status during outage: 1.

Restore receiver:

    rm -f webhook/data/FAIL

    bin/aiops-detect -r

Expected successful replay exit status: 0.

Verify the queue is empty:

    test ! -s state/spool.jsonl

## 16. Run Automated Tests

    bats tests/

Expected: all 16 tests pass.

## 17. Run Static Analysis

    shellcheck -x -S warning \
      bin/aiops-detect bin/gen-logs lib/*.sh

Expected: no warnings or errors.

## 18. Install Systemd Automation

The supplied unit assumes the ubuntu account and
/home/ubuntu/aiops-lab directory.

Adapt these settings for a different account.

    sudo install -m 644 systemd/aiops-detect.service \
      /etc/systemd/system/aiops-detect.service

    sudo install -m 644 systemd/aiops-detect.timer \
      /etc/systemd/system/aiops-detect.timer

    sudo systemctl daemon-reload
    sudo systemctl enable --now aiops-detect.timer
    sudo systemctl start aiops-detect.service

Verify:

    systemctl is-active aiops-detect.timer
    systemctl show -p Result aiops-detect.service

## 19. Original Laboratory Validator

    ./validate.sh

Expected:

    16 passed, 0 failed

The validator requires the receiver, application
container, journal access and active systemd timer.

Avoid concurrent scheduled execution during controlled
webhook outage tests.

## 20. Regenerate Portfolio Graphics

    python3 tools/generate_portfolio.py

Expected: 30 professional PNG graphics.

Graphics are generated using the archived dataset,
reports and validation evidence.

Binary image checksums may vary across graphics
library versions.

## 21. Safe Cleanup

    sudo systemctl disable --now aiops-detect.timer
    sudo systemctl stop aiops-detect.service

    sudo rm -f /etc/systemd/system/aiops-detect.timer
    sudo rm -f /etc/systemd/system/aiops-detect.service

    sudo systemctl daemon-reload

    docker stop aiops-app aiops-webhook
    docker rm aiops-app aiops-webhook

Preserve the repository, source code, datasets,
reports, evidence and portfolio graphics.

Do not remove unrelated containers, images,
cron entries or system services.

## Final Acceptance

- Mandatory tasks: 7/7
- Original validator: 16/16
- Challenge components: 4/4
- Automated Bats tests: 16/16
- Portfolio graphics: 30/30

Author: Tariq Hussain
