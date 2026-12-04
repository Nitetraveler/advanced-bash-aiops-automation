# shellcheck shell=bash
# Common helpers: logging, fatal errors and dependency checks.

: "${LOG_LEVEL:=INFO}"

_level_num() {
  case "$1" in
    DEBUG) echo 10 ;;
    INFO)  echo 20 ;;
    WARN)  echo 30 ;;
    ERROR) echo 40 ;;
    *)     echo 20 ;;
  esac
}

log() {
  local level="$1"
  shift
  if (( $(_level_num "$level") >= $(_level_num "$LOG_LEVEL") )); then
    printf '%s [%s] %s: %s\n' \
      "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
      "$level" "${SCRIPT_NAME:-aiops}" "$*" >&2
  fi
}

die() {
  log ERROR "$*"
  exit 1
}

require_cmd() {
  local c missing=0
  for c in "$@"; do
    if ! command -v "$c" >/dev/null 2>&1; then
      log ERROR "missing dependency: $c"
      missing=1
    fi
  done
  (( missing == 0 )) || exit 3
}
