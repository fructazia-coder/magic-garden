from pathlib import Path
import datetime
import json
import os
import re

V2_SNAP = Path("/home/elina/les/bots/magic-garden-v2/online_kp/bundle_snapshot.json")
KP_SNAP = Path("/home/elina/obsidian-discuss/MagicGarden_IP/online_kp/bundle_snapshot.json")
ISO_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}")
TS_KEYS = {"generated_at", "updated_at", "fetched_at", "created_at", "timestamp", "ts"}
NOW_ISO = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()


def refresh(obj):
    if isinstance(obj, dict):
        return {
            k: NOW_ISO if (k in TS_KEYS and isinstance(v, str) and ISO_RE.match(v)) else refresh(v)
            for k, v in obj.items()
        }
    if isinstance(obj, list):
        return [refresh(v) for v in obj]
    return obj


def write_atomic(target: Path, payload: str) -> None:
    tmp = target.with_suffix(target.suffix + ".tmp")
    tmp.write_text(payload, encoding="utf-8")
    os.replace(tmp, target)


data = refresh(json.loads(V2_SNAP.read_text(encoding="utf-8")))
serialized = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
write_atomic(V2_SNAP, serialized)
write_atomic(KP_SNAP, serialized)
print(f"SNAPSHOT_REFRESHED_OK {NOW_ISO}")
