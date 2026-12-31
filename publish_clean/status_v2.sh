#!/usr/bin/env bash
set -euo pipefail
V2="/home/elina/les/bots/magic-garden-v2"
echo "BOT_SERVICE=$(systemctl --user is-active magic-garden-v2.service || true)"
echo "REFRESH_TIMER=$(systemctl --user is-active magic-garden-refresh.timer || true)"
echo "BOT_PID_COUNT=$(pgrep -fc "$V2/bot_tg.py" || true)"
"$V2/.venv/bin/python" - << 'PYEOF'
import os, time
from pathlib import Path
snap = Path("/home/elina/les/bots/magic-garden-v2/online_kp/bundle_snapshot.json")
age_min = round((time.time() - os.path.getmtime(snap)) / 60, 1)
print(f"SNAPSHOT_AGE_MIN={age_min}")
PYEOF
