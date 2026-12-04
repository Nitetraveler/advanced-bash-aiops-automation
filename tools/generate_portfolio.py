#!/usr/bin/env python3

"""Generate the Advanced Bash AIOps laboratory portfolio.

Author: Tariq Hussain
"""

import json
import re
from pathlib import Path
from collections import Counter, defaultdict

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "portfolio"

AUTHOR = "Tariq Hussain"

BG = "#0b1220"
PANEL = "#172338"
WHITE = "#f1f5f9"
MUTED = "#94a3b8"
BLUE = "#38bdf8"
GREEN = "#34d399"
RED = "#fb7185"
AMBER = "#fbbf24"
PURPLE = "#a78bfa"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 12,
    "text.color": WHITE,
    "axes.labelcolor": WHITE,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "axes.edgecolor": MUTED,
    "axes.facecolor": PANEL,
    "figure.facecolor": BG,
    "grid.color": "#334155",
    "grid.alpha": 0.5,
})

def load(name):
    return json.loads((ROOT / "reports" / name).read_text())

anomalies = load("challenge-anomalies.json")
replay = load("challenge-replay-metrics.json")
bounded = load("challenge-bounded-state.json")

raw = (ROOT / "data/app.log").read_text().splitlines()

events = []
for line in raw:
    if not re.match(r"^\d{4}-\d\d-\d\dT", line):
        continue

    fields = dict(re.findall(
        r"(service|status|latency_ms|level)=([^\s]+)", line
    ))

    events.append({
        "minute": int(line[14:16]),
        "service": fields["service"],
        "status": int(fields["status"]),
        "latency": int(fields["latency_ms"]),
    })

errors = Counter()
totals = Counter()
latencies = defaultdict(list)
services = Counter()
incident_services = Counter()

incident_minutes = {
    int(a["minute"][-2:]) for a in anomalies
}

for event in events:
    m = event["minute"]
    totals[m] += 1
    latencies[m].append(event["latency"])

    if event["status"] >= 500:
        errors[m] += 1
        services[event["service"]] += 1

        if m in incident_minutes:
            incident_services[event["service"]] += 1

minutes = list(range(60))
error_values = [errors[m] for m in minutes]
latency_values = [
    np.mean(latencies[m]) for m in minutes
]

mean = np.mean(error_values)
sd = np.std(error_values)

zscores = [
    (v - mean) / sd if sd else 0
    for v in error_values
]

incident_latency = [
    e["latency"] for e in events
    if e["minute"] in incident_minutes
]

normal_latency = [
    e["latency"] for e in events
    if e["minute"] not in incident_minutes
]

validation = (
    ROOT / "evidence/final-original-validation.log"
).read_text()

bats = (
    ROOT / "evidence/challenge-bats-validation.log"
).read_text()

validator_pass = len(re.findall(
    r"^PASS\s+T", validation, re.M
))

bats_pass = len(re.findall(r"^ok ", bats, re.M))

assert len(events) == 1200
assert sum(errors.values()) == 87
assert len(anomalies) == 3
assert validator_pass == 16
assert bats_pass == 16

created = []

def base(title, subtitle):
    fig = plt.figure(figsize=(16, 9), facecolor=BG)

    fig.text(
        0.055, 0.925, title,
        fontsize=27, weight="bold", color=WHITE
    )

    fig.text(
        0.055, 0.875, subtitle,
        fontsize=13, color=MUTED
    )

    fig.text(
        0.055, 0.045,
        f"ADVANCED BASH AIOPS  |  {AUTHOR}",
        fontsize=11, color=BLUE, weight="bold"
    )

    fig.text(
        0.945, 0.045,
        "LAB PORTFOLIO  |  DECEMBER 2026",
        fontsize=10, color=MUTED, ha="right"
    )

    return fig

def save(fig, folder, filename):
    path = OUT / folder / filename
    path.parent.mkdir(parents=True, exist_ok=True)

    fig.savefig(path, dpi=150, facecolor=BG)
    plt.close(fig)

    created.append(str(path.relative_to(ROOT)))
    print("CREATED:", path.relative_to(ROOT))

def flow(folder, filename, title, subtitle, nodes):
    fig = base(title, subtitle)
    ax = fig.add_axes([0.055, 0.15, 0.89, 0.65])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    n = len(nodes)
    gap = 0.025
    width = (0.96 - gap * (n - 1)) / n

    for i, (label, detail) in enumerate(nodes):
        x = 0.02 + i * (width + gap)
        color = [BLUE, PURPLE, GREEN, AMBER][i % 4]

        patch = FancyBboxPatch(
            (x, 0.28), width, 0.44,
            boxstyle="round,pad=0.008,rounding_size=0.025",
            facecolor=PANEL, edgecolor=color, linewidth=2
        )
        ax.add_patch(patch)

        ax.text(
            x + width / 2, 0.60, label,
            ha="center", va="center",
            fontsize=14, weight="bold", color=color
        )

        ax.text(
            x + width / 2, 0.43, detail,
            ha="center", va="center",
            fontsize=11, linespacing=1.6
        )

        if i < n - 1:
            ax.annotate(
                "", xy=(x + width + gap, 0.50),
                xytext=(x + width, 0.50),
                arrowprops=dict(
                    arrowstyle="->", color=MUTED, lw=2
                )
            )

    save(fig, folder, filename)

def bar(folder, filename, title, subtitle,
        labels, values, ylabel, colors=None):
    fig = base(title, subtitle)
    ax = fig.add_axes([0.10, 0.18, 0.83, 0.61])

    bars = ax.bar(
        labels, values,
        color=colors or [BLUE] * len(values),
        width=0.58
    )

    ax.bar_label(
        bars, fmt="%.4g", padding=8,
        color=WHITE, fontsize=14
    )

    ax.set_ylabel(ylabel)
    ax.set_ylim(0, max(values + [1]) * 1.25)
    ax.grid(axis="y")
    ax.set_axisbelow(True)

    save(fig, folder, filename)

def timeline(filename, title, subtitle,
             values, ylabel, threshold=None):
    fig = base(title, subtitle)
    ax = fig.add_axes([0.10, 0.18, 0.83, 0.61])

    ax.plot(minutes, values, color=BLUE, lw=2.5)

    ax.axvspan(
        min(incident_minutes) - 0.5,
        max(incident_minutes) + 0.5,
        color=RED, alpha=0.18,
        label="Injected incident"
    )

    if threshold is not None:
        ax.axhline(
            threshold, color=AMBER, linestyle="--",
            label=f"Threshold: {threshold}"
        )

    ax.set_xlabel("Minute of synthetic log hour")
    ax.set_ylabel(ylabel)
    ax.grid(True)
    ax.legend(facecolor=PANEL, labelcolor=WHITE)

    save(fig, "analytics", filename)

def metrics(folder, filename, title, subtitle, items):
    fig = base(title, subtitle)
    ax = fig.add_axes([0.055, 0.15, 0.89, 0.65])
    ax.axis("off")

    cols = 3
    rows = (len(items) + cols - 1) // cols

    for i, (value, label) in enumerate(items):
        row, col = divmod(i, cols)

        x = col / cols + 0.012
        y = 1 - (row + 1) / rows + 0.035
        w = 1 / cols - 0.025
        h = 1 / rows - 0.065

        ax.add_patch(FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.008",
            facecolor=PANEL, edgecolor="#334155"
        ))

        ax.text(
            x + w / 2, y + h * 0.63,
            str(value), fontsize=30, weight="bold",
            color=GREEN, ha="center", va="center"
        )

        ax.text(
            x + w / 2, y + h * 0.25,
            label, fontsize=12, color=MUTED,
            ha="center", va="center"
        )

    save(fig, folder, filename)

# 01–08: Architecture diagrams.

architecture = [
    ("01-system-architecture.png",
     "AIOps System Architecture",
     "Implemented end-to-end detection and alerting pipeline",
     [("Sources", "File\nJournal\nDocker"),
      ("Processing", "Normalize\nAggregate"),
      ("Detection", "Z-score\nLatency"),
      ("Alerting", "Webhook\nOffline spool")]),

    ("02-cli-configuration.png",
     "CLI Configuration Precedence",
     "Configuration loading and execution flow",
     [("Defaults", "Built-in\nparameters"),
      ("Config", "etc/aiops.conf"),
      ("CLI", "Argument\noverrides"),
      ("Validation", "Execute or\nreject")]),

    ("03-collection-pipeline.png",
     "Multi-source Log Collection",
     "Unified event processing across three input sources",
     [("Collect", "cat\njournalctl\ndocker logs"),
      ("Normalize", "Timestamp filter\nCRLF cleanup"),
      ("Sort", "Chronological\nordering"),
      ("Aggregate", "Minute-level\nstatistics")]),

    ("04-detection-engine.png",
     "Statistical Detection Engine",
     "Population Z-score and latency-based rules",
     [("Aggregate", "Errors\nTotal\nLatency"),
      ("Statistics", "Mean\nStandard deviation"),
      ("Rules", "Z >= 3\nLatency >= 500"),
      ("Output", "Reasons\nTop service")]),

    ("05-alert-delivery.png",
     "Reliable Alert Delivery",
     "Local deduplication and webhook delivery",
     [("Anomaly", "Minute-level\nrecord"),
      ("Dedup", "SHA256 key\nExclusive lock"),
      ("Delivery", "HTTP POST\nRetry policy"),
      ("Outcome", "Sent keys\nOffline spool")]),

    ("06-replay-workflow.png",
     "Offline Replay Architecture",
     "Recovery without collecting new logs",
     [("Replay", "CLI -r"),
      ("Lock", "Exclusive\nflock"),
      ("Retry", "POST queued\npayloads"),
      ("Persist", "Atomic spool\nreplacement")]),

    ("07-state-management.png",
     "Bounded State Management",
     "Deduplication history limited to 1,000 keys",
     [("Lock", "Protect shared\nstate"),
      ("Record", "Successful\nalert keys"),
      ("Trim", "Newest 1000\nentries"),
      ("Replace", "Atomic file\nreplacement")]),

    ("08-scheduled-automation.png",
     "Scheduled AIOps Operations",
     "Systemd timer and alternative cron scheduling",
     [("Scheduler", "Systemd: 2 min\nCron: 5 min"),
      ("Service", "Non-root\nexecution"),
      ("Detector", "Docker logs\n5 min window"),
      ("Audit", "Journald\nExit status")]),
]

for filename, title, subtitle, nodes in architecture:
    flow("architecture", filename, title, subtitle, nodes)

# 09–16: Measured analytics.

timeline(
    "09-error-timeline.png",
    "Error Events by Minute",
    "Measured from 1,200 valid synthetic events",
    error_values, "HTTP 5xx events"
)

timeline(
    "10-latency-timeline.png",
    "Average Latency by Minute",
    "Latency threshold: 500 milliseconds",
    latency_values, "Average latency (ms)", 500
)

timeline(
    "11-zscore-timeline.png",
    "Statistical Z-score Timeline",
    "Population standard deviation across 60 minutes",
    zscores, "Z-score", 3
)

bar(
    "analytics", "12-errors-by-service.png",
    "Errors by Service",
    "Measured across the complete synthetic dataset",
    list(services.keys()), list(services.values()),
    "Error events", [BLUE, PURPLE, RED]
)

bar(
    "analytics", "13-incident-attribution.png",
    "Incident Service Attribution",
    "Error distribution during the three incident minutes",
    list(incident_services.keys()),
    list(incident_services.values()),
    "Incident errors", [RED, BLUE, PURPLE]
)

bar(
    "analytics", "14-latency-comparison.png",
    "Normal vs Incident Latency",
    "Measured mean latency from the original dataset",
    ["Normal", "Incident"],
    [float(np.mean(normal_latency)),
     float(np.mean(incident_latency))],
    "Latency (ms)", [GREEN, RED]
)

bar(
    "analytics", "15-normalization-results.png",
    "Log Normalization Results",
    "Valid events retained and malformed records excluded",
    ["Input lines", "Valid events", "Excluded"],
    [len(raw), len(events), len(raw) - len(events)],
    "Log records", [BLUE, GREEN, AMBER]
)

bar(
    "analytics", "16-incident-zscores.png",
    "Detected Incident Z-scores",
    "All three incident minutes exceeded the configured threshold",
    [a["minute"][-5:] for a in anomalies],
    [a["zscore"] for a in anomalies],
    "Z-score", [RED] * 3
)

# 17–24: Reliability and security.

bar(
    "reliability", "17-replay-recovery.png",
    "Offline Alert Recovery",
    "Measured receiver counts before and after replay",
    ["Before replay", "After replay"],
    [replay["before"], replay["after"]],
    "Delivered alerts", [BLUE, GREEN]
)

bar(
    "reliability", "18-spool-drain.png",
    "Offline Spool Drain",
    "All original queued alerts recovered successfully",
    ["Queued", "Recovered", "Remaining"],
    [replay["recovered"] + replay["remaining"],
     replay["recovered"], replay["remaining"]],
    "Alerts", [AMBER, GREEN, RED]
)

bar(
    "reliability", "19-bounded-state.png",
    "Bounded Deduplication State",
    "Measured isolated state-retention test",
    ["Initial", "Retained", "Removed"],
    [bounded["initial"], bounded["retained"],
     bounded["removed"]],
    "Deduplication keys", [BLUE, GREEN, AMBER]
)

bar(
    "reliability", "20-automated-testing.png",
    "Automated Test Coverage",
    "Executed original and challenge Bats test counts",
    ["Original", "Challenge", "Total"],
    [11, bats_pass - 11, bats_pass],
    "Passing tests", [BLUE, PURPLE, GREEN]
)

flow(
    "reliability", "21-retry-policy.png",
    "Exponential Retry Policy",
    "Configured and exercised HTTP 503 retry sequence",
    [("Attempt 1", "HTTP 503\nWait 1 second"),
     ("Attempt 2", "HTTP 503\nWait 2 seconds"),
     ("Attempt 3", "HTTP 503\nRetry limit"),
     ("Spool", "Preserve\npayload")]
)

flow(
    "reliability", "22-regression-testing.png",
    "Regression Detection Workflow",
    "Deliberate defects tested and original behavior restored",
    [("Baseline", "11 tests\npassing"),
     ("Mutation", "Break detection\nor TSV test"),
     ("Detect", "Regression\nfailure"),
     ("Restore", "Original suite\npasses")]
)

flow(
    "reliability", "23-concurrency-control.png",
    "Concurrency Control",
    "Verified competing replay execution is rejected",
    [("Process A", "Acquire\nexclusive lock"),
     ("Process B", "Lock busy\nExit 1"),
     ("Process A", "Update state\nRelease lock")]
)

metrics(
    "reliability", "24-assurance-dashboard.png",
    "Security and Reliability Assurance",
    "Verified laboratory controls and acceptance results",
    [("PASS", "ShellCheck"),
     ("PASS", "Exclusive locking"),
     ("PASS", "Dataset integrity"),
     ("PASS", "Atomic replay"),
     ("1000", "State key limit"),
     ("0", "Remaining spool")]
)

# 25–30: Executive summaries.

metrics(
    "summary", "25-final-validation.png",
    "Final Laboratory Validation",
    "Original acceptance criteria and challenge results",
    [("16/16", "Original validator"),
     ("4/4", "Challenge components"),
     ("16/16", "Bats tests"),
     ("7/7", "Mandatory tasks"),
     ("0", "Failed final checks"),
     ("100%", "Technical acceptance")]
)

metrics(
    "summary", "26-dataset-overview.png",
    "Dataset Overview",
    "Measured synthetic application log statistics",
    [(len(raw), "Input lines"),
     (len(events), "Valid events"),
     (sum(errors.values()), "Error events"),
     (len(totals), "Minute buckets"),
     (len(anomalies), "Anomalous minutes"),
     (len(services), "Error-producing services")]
)

metrics(
    "summary", "27-incident-summary.png",
    "Incident Detection Summary",
    "Verified results for the three injected incident minutes",
    [(len(anomalies), "Detected minutes"),
     (anomalies[0]["zscore"], "Incident Z-score"),
     (anomalies[0]["avg_latency_ms"], "Average latency ms"),
     (anomalies[0]["errors"], "Errors per incident minute"),
     ("Checkout", "Leading error service"),
     ("2", "Detection reasons")]
)

metrics(
    "summary", "28-recovery-summary.png",
    "Operational Recovery Summary",
    "Measured offline replay acceptance",
    [(replay["before"], "Alerts before replay"),
     (replay["after"], "Alerts after replay"),
     (replay["recovered"], "Recovered alerts"),
     (replay["remaining"], "Remaining queued alerts"),
     ("1", "Outage replay exit code"),
     ("0", "Successful replay exit code")]
)

metrics(
    "summary", "29-technology-stack.png",
    "Technology Stack",
    "Implemented tools and operational components",
    [("Bash", "Automation engine"),
     ("AWK", "Statistical processing"),
     ("jq", "Structured JSON"),
     ("Docker", "Runtime services"),
     ("Bats", "Automated testing"),
     ("systemd", "Scheduled execution")]
)

metrics(
    "summary", "30-project-completion.png",
    "Advanced Bash Automation for AIOps",
    "Completed technical laboratory and challenge extension",
    [("7/7", "Mandatory tasks"),
     ("4/4", "Challenge components"),
     ("16/16", "Original validation"),
     ("16/16", "Automated tests"),
     ("3/3", "Recovered alerts"),
     ("PASS", "Technical completion")]
)

assert len(created) == 30

(ROOT / "reports/portfolio-manifest.json").write_text(
    json.dumps({
        "author": AUTHOR,
        "graphics_count": len(created),
        "graphics": created,
        "valid_events": len(events),
        "error_events": sum(errors.values()),
        "detected_anomalies": len(anomalies),
        "validator_passed": validator_pass,
        "bats_passed": bats_pass,
        "recovered_alerts": replay["recovered"],
    }, indent=2) + "\n"
)

print("=" * 55)
print("ALL 30 PORTFOLIO GRAPHICS GENERATED")
print("AUTHOR:", AUTHOR)
print("=" * 55)
