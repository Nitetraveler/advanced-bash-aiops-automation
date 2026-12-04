# shellcheck shell=bash disable=SC2154
# Collectors for files, systemd journal and Docker.

check_source() {
  case "$SOURCE" in
    file)
      [[ -r "$LOG_FILE" ]] ||
        die "cannot read log file: $LOG_FILE"
      ;;
    journal)
      require_cmd journalctl
      ;;
    docker)
      require_cmd docker

      docker info >/dev/null 2>&1 ||
        die "cannot talk to the Docker daemon"

      [[ "$(docker inspect -f '{{.State.Running}}' "$CONTAINER" 2>/dev/null)" == "true" ]] ||
        die "container not running: $CONTAINER"
      ;;
  esac
}

collect_logs() {
  case "$SOURCE" in
    file)
      cat -- "$LOG_FILE"
      ;;
    journal)
      journalctl -q --no-pager -o json \
        -t "$JOURNAL_TAG" \
        --since "-${SINCE_MINUTES}min" |
        jq -r 'select(.MESSAGE | type == "string")
          | ((.__REALTIME_TIMESTAMP | tonumber / 1000000 | floor | todate)
          + " " + .MESSAGE)'
      ;;
    docker)
      docker logs --since "${SINCE_MINUTES}m" "$CONTAINER" 2>&1
      ;;
    *)
      die "unknown source: $SOURCE"
      ;;
  esac
}
