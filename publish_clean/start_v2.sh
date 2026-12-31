#!/usr/bin/env bash
set -euo pipefail
V2="/home/elina/les/bots/magic-garden-v2"
mkdir -p "$V2/run"
PID_FILE="$V2/run/bot_tg.pid"
LOG_FILE="$V2/run/bot_tg.log"
if [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
  echo "ALREADY_RUNNING PID=$(cat "$PID_FILE")"
  exit 0
fi
cd "$V2"
TZ="Europe/Moscow" nohup "$V2/.venv/bin/python" "$V2/bot_tg.py" >> "$LOG_FILE" 2>&1 &
echo $! > "$PID_FILE"
echo "STARTED PID=$(cat "$PID_FILE")"
