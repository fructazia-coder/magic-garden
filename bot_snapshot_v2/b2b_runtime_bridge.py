import re, sys, time
from datetime import datetime, timezone, timedelta
from pathlib import Path
PACK_DIR = "/home/elina/obsidian-discuss/MagicGarden_IP/online_kp/b2b_v2"
if PACK_DIR not in sys.path:
    sys.path.insert(0, PACK_DIR)
import tenant_loader, quiet_sector_helper, b2b_event_log
MSK = timezone(timedelta(hours=3))
_CACHE = {"ts": 0.0, "live": "", "prof": None, "files": ()}
def _load_cached(live_dir):
    now = time.monotonic()
    if _CACHE["prof"] is not None and _CACHE["live"] == live_dir and (now - _CACHE["ts"]) < 15.0:
        return _CACHE["prof"], _CACHE["files"]
    prof = tenant_loader.load_tenant_profile(Path(PACK_DIR) / "tenant_profile.json")
    base = Path(live_dir)
    cands = [base / n for n in ("tiers_payload.json", "snapshot.json", "live_snapshot.json")]
    scr = base / "refresh_snapshot_v2.py"
    if scr.exists():
        for m in re.findall(r"([A-Za-z0-9_./-]+\.json)", scr.read_text(encoding="utf-8", errors="ignore")):
            p = Path(m)
            cands.append(p if p.is_absolute() else base / p)
    files = tuple(dict.fromkeys(p for p in cands if p.exists()))
    _CACHE.update({"ts": now, "live": live_dir, "prof": prof, "files": files})
    return prof, files
def resolve_elevation(live_dir="/home/elina/les/bots/magic-garden-v2"):
    prof, files = _load_cached(live_dir)
    now = time.time()
    age_min = None if not files else min(max(0.0, (now - p.stat().st_mtime) / 60.0) for p in files)
    return tenant_loader.pick_elevation(prof, age_min)
def remember_sector(chat_id, title, live_dir="/home/elina/les/bots/magic-garden-v2"):
    return quiet_sector_helper.set_active_sector(Path(live_dir) / "tg_rider_profiles.json", chat_id, title)
def format_free_ok_sector_line(chat_id, live_dir="/home/elina/les/bots/magic-garden-v2"):
    state = quiet_sector_helper.apply_free_ok_on_sector(Path(live_dir) / "tg_rider_profiles.json", chat_id)
    sec = state.get("sector", "").strip()
    return f"Сектор: {sec}" if sec else ""
def record_anon_event(qr_tag, gear, level, action, offer_id, log_path=None):
    target = Path(log_path) if log_path else Path(PACK_DIR) / "b2b_events.jsonl"
    ts = datetime.now(MSK).isoformat(timespec="seconds")
    return b2b_event_log.append_event(target, {"ts_msk": ts, "tenant_id": "magic-garden", "qr_tag": qr_tag, "gear": gear, "level": level, "action": action, "offer_id": offer_id})

import asyncio as _aio
_BG_TASKS = set()
async def _quiet_ans(c):
    try:
        await c.answer()
    except Exception:
        pass
def fire_answer(c):
    t = _aio.create_task(_quiet_ans(c))
    _BG_TASKS.add(t)
    t.add_done_callback(_BG_TASKS.discard)
