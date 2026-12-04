#!/usr/bin/env bats

setup() {
  LAB_ROOT="$(cd "$BATS_TEST_DIRNAME/.." && pwd)"
  source "$LAB_ROOT/lib/common.sh"
  source "$LAB_ROOT/lib/detect.sh"
  source "$LAB_ROOT/lib/alert.sh"

  STATE_DIR="$BATS_TEST_TMPDIR/state"
  mkdir -p "$STATE_DIR"

  WEBHOOK_URL=http://127.0.0.1:8080/alert
  ALERT_RETRIES=1
  SOURCE=file
  OWNS_FAIL=0
}

teardown() {
  if [ "${OWNS_FAIL:-0}" -eq 1 ]; then
    rm -f "$LAB_ROOT/webhook/data/FAIL"
  fi
}

@test "challenge attributes all three incidents to checkout" {
  "$LAB_ROOT/bin/gen-logs" |
    normalize_logs |
    aggregate_minutes |
    detect_anomalies |
    anomalies_to_json > "$BATS_TEST_TMPDIR/result.json"

  run jq -e '
    length == 3 and
    all(.[]; .top_service == "checkout")
  ' "$BATS_TEST_TMPDIR/result.json"

  [ "$status" -eq 0 ]
}

@test "challenge retains only the newest 1000 keys" {
  seq -w 1 1500 > "$STATE_DIR/sent.keys"

  trim_sent_keys

  [ "$(wc -l < "$STATE_DIR/sent.keys")" -eq 1000 ]
  [ "$(head -n 1 "$STATE_DIR/sent.keys")" = 0501 ]
  [ "$(tail -n 1 "$STATE_DIR/sent.keys")" = 1500 ]
}

@test "challenge spools during outage and replays after recovery" {
  [ ! -e "$LAB_ROOT/webhook/data/FAIL" ]

  OWNS_FAIL=1
  touch "$LAB_ROOT/webhook/data/FAIL"

  printf '2024-05-01T23:30\t10\t20\t973.5\t4.36\terror_spike,high_latency\tcheckout\n' \
    > "$BATS_TEST_TMPDIR/anomaly.tsv"

  run send_alerts "$BATS_TEST_TMPDIR/anomaly.tsv"

  [ "$status" -eq 1 ]
  [ "$(wc -l < "$STATE_DIR/spool.jsonl")" -eq 1 ]

  run replay_spool

  [ "$status" -eq 1 ]
  [ "$(wc -l < "$STATE_DIR/spool.jsonl")" -eq 1 ]

  rm -f "$LAB_ROOT/webhook/data/FAIL"

  run replay_spool

  [ "$status" -eq 0 ]
  [ ! -s "$STATE_DIR/spool.jsonl" ]
  [ "$(wc -l < "$STATE_DIR/sent.keys")" -eq 1 ]
}

@test "challenge empty spool replay succeeds" {
  run replay_spool

  [ "$status" -eq 0 ]
}

@test "challenge busy replay lock returns failure" {
  exec 8>"$STATE_DIR/alert.lock"
  flock -x 8

  run replay_spool

  [ "$status" -eq 1 ]

  exec 8>&-
}
