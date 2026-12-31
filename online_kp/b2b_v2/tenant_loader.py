import json
from pathlib import Path
CANONICAL_ADDRESS = "Краснодарский край, с. Эсто-Садок, ул. Берёзовая, 58"
FORBIDDEN_TOKENS = ("29А", "29a", "Берёзовая, 30", "Березовая, 30")
def load_tenant_profile(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if data.get("address", "") != CANONICAL_ADDRESS:
        raise ValueError("address_mismatch")
    raw = json.dumps(data, ensure_ascii=False)
    for bad in FORBIDDEN_TOKENS:
        if bad in raw:
            raise ValueError("forbidden_legacy_address")
    if int(data.get("snapshot_max_age_min", 0)) <= 0:
        raise ValueError("invalid_snapshot_max_age")
    if int(data.get("min_events_for_rerank", 0)) < 30:
        raise ValueError("min_events_threshold_too_low")
    return data
def pick_elevation(profile, snapshot_age_min):
    if snapshot_age_min is None or snapshot_age_min > profile["snapshot_max_age_min"]:
        return profile["elevation_fallback_m"]
    return profile["elevation_primary_m"]
