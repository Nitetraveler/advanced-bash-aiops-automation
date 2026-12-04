#!/usr/bin/env bash
set -Eeuo pipefail

trap 'docker exec aiops-app rm -f /tmp/fault' EXIT
trap 'exit 130' INT TERM

docker exec aiops-app touch /tmp/fault
sleep "${1:-75}"
