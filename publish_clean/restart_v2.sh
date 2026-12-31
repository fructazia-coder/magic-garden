#!/usr/bin/env bash
set -euo pipefail
systemctl --user daemon-reload
systemctl --user restart magic-garden-v2.service
systemctl --user restart magic-garden-refresh.timer
sleep 3
/home/elina/les/bots/magic-garden-v2/status_v2.sh
