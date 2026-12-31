import json
from pathlib import Path
ALLOWED_FIELDS = ("ts_msk", "tenant_id", "qr_tag", "gear", "level", "action", "offer_id")
def sanitize_event(payload):
    clean = {}
    for key in ALLOWED_FIELDS:
        val = str(payload.get(key, "")).strip()
        if not val:
            raise ValueError("empty_or_missing_field:" + key)
        clean[key] = val
    return clean
def append_event(log_path, payload):
    row = sanitize_event(payload)
    target = Path(log_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row
def rank_offers(base_offers, events, qr_tag, min_events=30):
    seen = set()
    scoped = []
    for e in events:
        oid = e.get("offer_id")
        if e.get("qr_tag") != qr_tag or oid not in base_offers:
            continue
        sig = (e.get("ts_msk"), e.get("qr_tag"), e.get("gear"), e.get("level"), e.get("action"), oid)
        if sig in seen:
            continue
        seen.add(sig)
        scoped.append(oid)
    if len(scoped) < min_events:
        return list(base_offers)
    counts = {oid: 0 for oid in base_offers}
    for oid in scoped:
        counts[oid] += 1
    return sorted(base_offers, key=lambda oid: (-counts[oid], base_offers.index(oid)))
