import json, os
from pathlib import Path
def _read_map(path):
    p = Path(path)
    if not p.exists():
        return {}
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}
def set_active_sector(path, chat_id, sector_title):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    data = _read_map(p)
    key = str(chat_id)
    entry = data.get(key) if isinstance(data.get(key), dict) else {}
    title = str(sector_title)
    if entry.get("active_sector") == title:
        return entry
    entry["active_sector"] = title
    data[key] = entry
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, p)
    return entry
def apply_free_ok_on_sector(path, chat_id):
    data = _read_map(path)
    entry = data.get(str(chat_id)) if isinstance(data.get(str(chat_id)), dict) else {}
    return {"sector": entry.get("active_sector", ""), "show_commercial": False, "show_ritual_button": False}
