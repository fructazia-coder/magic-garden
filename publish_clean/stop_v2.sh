#!/usr/bin/env bash
set -euo pipefail
PID_FILE="/home/elina/les/bots/magic-garden-v2/run/bot_tg.pid"
if [ ! -f "$PID_FILE" ]; then
  echo "NOT_RUNNING"
  exit 0
fi
PID="$(cat "$PID_FILE")"
if kill -0 "$PID" 2>/dev/null; then
  kill "$PID"
  sleep 1
  echo "STOPPED PID=$PID"
else
  echo "STALE_PID_REMOVED PID=$PID"
fi
rm -f "$PID_FILE"
