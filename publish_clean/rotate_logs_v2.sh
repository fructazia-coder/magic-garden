#!/usr/bin/env bash
set -euo pipefail
LOG_FILE="/home/elina/les/bots/magic-garden-v2/run/bot_tg.log"
MAX_BYTES=2097152
if [ -f "$LOG_FILE" ]; then
  SIZE="$(wc -c < "$LOG_FILE")"
  if [ "$SIZE" -gt "$MAX_BYTES" ]; then
    cp -f "$LOG_FILE" "${LOG_FILE}.prev"
    : > "$LOG_FILE"
    echo "LOG_ROTATED PREV_BYTES=$SIZE"
  else
    echo "LOG_OK BYTES=$SIZE"
  fi
else
  echo "LOG_EMPTY"
fi
