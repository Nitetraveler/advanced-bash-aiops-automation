# Final Laboratory Validation Report

Author: Tariq Hussain

Completion date: 4 December 2026

## Final Acceptance

| Validation | Passed | Failed |
|---|---:|---:|
| Mandatory tasks | 7 | 0 |
| Original validator | 16 | 0 |
| Original Bats tests | 11 | 0 |
| Challenge Bats tests | 5 | 0 |
| Challenge components | 4 | 0 |

![Validation](../portfolio/summary/25-final-validation.png)

## Measured Dataset Results

| Metric | Result |
|---|---:|
| Original lines | 1202 |
| Valid events | 1200 |
| Malformed records | 2 |
| Error events | 87 |
| Minute buckets | 60 |
| Detected anomalous minutes | 3 |
| Incident Z-score | 4.36 |
| Incident latency | 973.5 ms |

## Incident Attribution

All three incident minutes were attributed to checkout.

Each incident minute contained 10 errors from 20 events
and triggered both statistical and latency rules.

![Attribution](../portfolio/analytics/13-incident-attribution.png)

## Replay Acceptance

| Metric | Result |
|---|---:|
| Alerts before replay | 8 |
| Alerts after replay | 11 |
| Recovered alerts | 3 |
| Remaining queued alerts | 0 |
| Failed replay exit code | 1 |
| Successful replay exit code | 0 |

![Recovery](../portfolio/reliability/17-replay-recovery.png)

## Bounded State Acceptance

- Initial test keys: 1500.
- Retained keys: 1000.
- Removed keys: 500.

![Bounded State](../portfolio/reliability/19-bounded-state.png)

## Integrity Verification

The original dataset checksum and extended detector
checksum were verified after challenge completion.

The historical pre-challenge detector checksum is
retained as evidence and is not expected to match
the extended implementation.

## Validation Evidence

- ../evidence/final-original-validation.log
- ../evidence/final-challenge-validation.log
- ../evidence/challenge-bats-validation.log
- ../evidence/challenge-replay.log
- ../evidence/challenge-attribution.log
- ../evidence/challenge-bounded-state.log

All mandatory and challenge acceptance checks passed.
