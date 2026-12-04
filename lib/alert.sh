# shellcheck shell=bash disable=SC2154
# Reliable webhook delivery and offline spooling.

: "${WEBHOOK_URL:=http://127.0.0.1:8080/alert}"
: "${ALERT_RETRIES:=3}"
: "${STATE_DIR:=${LAB_ROOT:-.}/state}"
: "${SOURCE:=file}"

alert_key() {
  printf '%s|%s|%s' "$1" "$2" "$3" |
    sha256sum | cut -c1-16
}

already_alerted() {
  local key="$1" db="$STATE_DIR/sent.keys"
  [[ -f "$db" ]] && grep -qxF -- "$key" "$db"
}

mark_alerted() {
  printf '%s\n' "$1" >> "$STATE_DIR/sent.keys"
}

build_payload() {
  local minute="$1" errors="$2" total="$3"
  local lat="$4" z="$5" reasons="$6" top_service="${7:-none}"

  jq -cn \
    --arg host "$(hostname)" \
    --arg source "$SOURCE" \
    --arg minute "$minute" \
    --argjson errors "$errors" \
    --argjson total "$total" \
    --argjson lat "$lat" \
    --argjson z "$z" \
    --arg reasons "$reasons" \
    --arg top_service "$top_service" \
    '{host: $host, source: $source, minute: $minute,
      errors: $errors, total: $total,
      avg_latency_ms: $lat, zscore: $z,
      reasons: ($reasons | split(",")),
      top_service: $top_service,
      severity: (if ($reasons | test("error_spike"))
                 then "critical" else "warning" end),
      detected_at: (now | floor | todate)}'
}

post_with_retry() {
  local payload="$1" attempt=1 delay=1 code

  while :; do
    code="$(curl -sS -o /dev/null \
      -w '%{http_code}' --max-time 5 \
      -H 'Content-Type: application/json' \
      --data "$payload" "$WEBHOOK_URL" 2>/dev/null)" || true

    if [[ "$code" == 2?? ]]; then
      return 0
    fi

    if (( attempt >= ALERT_RETRIES )); then
      log ERROR "webhook delivery failed after $attempt attempt(s) (last HTTP ${code:-000})"
      return 1
    fi

    log WARN "webhook attempt $attempt/$ALERT_RETRIES failed (HTTP ${code:-000}); retrying in ${delay}s"

    sleep "$delay"

    attempt=$((attempt + 1))
    delay=$((delay * 2))
  done
}

send_alerts() {
  local file="$1" minute errors total lat z reasons top_service
  local key payload failed=0 sent=0

  mkdir -p -- "$STATE_DIR"

  exec 9>"$STATE_DIR/alert.lock"

  if ! flock -n 9; then
    log WARN "another instance is sending alerts; skipping this run"
    exec 9>&-
    return 0
  fi

  while IFS=$'\t' read -r minute errors total lat z reasons top_service; do
    [[ -n "$minute" ]] || continue

    key="$(alert_key "$SOURCE" "$minute" "$reasons")"

    if already_alerted "$key"; then
      log INFO "duplicate suppressed: $minute ($reasons)"
      continue
    fi

    payload="$(build_payload "$minute" "$errors" \
      "$total" "$lat" "$z" "$reasons" "$top_service")"

    logger -t aiops-detect -p user.warning -- \
      "anomaly source=$SOURCE minute=$minute errors=$errors/$total avg_latency_ms=$lat z=$z reasons=$reasons"

    if post_with_retry "$payload"; then
      mark_alerted "$key"
      sent=$((sent + 1))
      log INFO "alert sent: $minute ($reasons)"
    else
      printf '%s\n' "$payload" >> "$STATE_DIR/spool.jsonl"
      failed=$((failed + 1))
      log WARN "alert spooled to $STATE_DIR/spool.jsonl: $minute"
    fi
  done < "$file"

  trim_sent_keys || {
    exec 9>&-
    return 1
  }

  exec 9>&-

  log INFO "alerts sent=$sent spooled=$failed"

  (( failed == 0 ))
}

# Challenge: retain only the newest 1000 deduplication keys.
trim_sent_keys() {
  local db="$STATE_DIR/sent.keys" tmp

  [[ -f "$db" ]] || return 0

  tmp="$(mktemp "$STATE_DIR/.sent.keys.XXXXXX")" || return 1

  if tail -n 1000 -- "$db" > "$tmp"; then
    mv -f -- "$tmp" "$db" || return 1
  else
    rm -f -- "$tmp"
    return 1
  fi
}

# Challenge: replay pending webhook payloads.
replay_spool() {
  local spool="$STATE_DIR/spool.jsonl"
  local tmp payload key source minute reasons
  local delivered=0 remaining=0 skipped=0

  mkdir -p -- "$STATE_DIR" || return 1

  exec 9>"$STATE_DIR/alert.lock" || return 1

  if ! flock -n 9; then
    log WARN "alert lock busy; replay deferred"
    exec 9>&-
    return 1
  fi

  if [[ ! -s "$spool" ]]; then
    trim_sent_keys || {
      exec 9>&-
      return 1
    }

    exec 9>&-
    log INFO "spool empty"
    return 0
  fi

  tmp="$(mktemp "$STATE_DIR/.spool.XXXXXX")" || {
    exec 9>&-
    return 1
  }

  while IFS= read -r payload || [[ -n "$payload" ]]; do
    [[ -n "$payload" ]] || continue

    if ! jq -e '
      type == "object" and
      (.source | type == "string") and
      (.minute | type == "string") and
      (.reasons | type == "array")
    ' <<< "$payload" >/dev/null 2>&1; then
      printf '%s\n' "$payload" >> "$tmp" || return 1
      remaining=$((remaining + 1))
      continue
    fi

    source="$(jq -r '.source' <<< "$payload")"
    minute="$(jq -r '.minute' <<< "$payload")"
    reasons="$(jq -r '.reasons | join(",")' <<< "$payload")"

    key="$(alert_key "$source" "$minute" "$reasons")"

    if already_alerted "$key"; then
      skipped=$((skipped + 1))
      continue
    fi

    if post_with_retry "$payload"; then
      mark_alerted "$key" || return 1
      delivered=$((delivered + 1))
      log INFO "replayed alert: $minute"
    else
      printf '%s\n' "$payload" >> "$tmp" || return 1
      remaining=$((remaining + 1))
    fi
  done < "$spool"

  mv -f -- "$tmp" "$spool" || return 1

  trim_sent_keys || return 1

  exec 9>&-

  log INFO "replay delivered=$delivered skipped=$skipped remaining=$remaining"

  (( remaining == 0 ))
}
