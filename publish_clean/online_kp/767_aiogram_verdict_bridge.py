import importlib.util, json, pathlib
ONLINE_KP = pathlib.Path(__file__).resolve().parent
STATE_FILE = ONLINE_KP / "tg_free_ok_chats.json"
SNAP_FILE = ONLINE_KP / "bundle_snapshot.json"
def _load_v707():
    s = importlib.util.spec_from_file_location("v707_bridge", ONLINE_KP / "707_mg_verdict_engine.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m
def load_free_ok(state_path=STATE_FILE):
    p = pathlib.Path(state_path)
    try:
        return set(json.loads(p.read_text(encoding="utf-8"))) if p.exists() else set()
    except Exception:
        return set()
def save_free_ok(chats, state_path=STATE_FILE):
    p = pathlib.Path(state_path)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(sorted(chats), ensure_ascii=False), encoding="utf-8")
    tmp.replace(p)
def verdict_controls():
    return [[{"text": "Сегодня", "callback_data": "verdict:now"}, {"text": "Достаточно", "callback_data": "verdict:free_ok"}]]
def handle_verdict_callback(chat_id, action, current_text="", now_hhmm=None, state_path=STATE_FILE, snap_path=SNAP_FILE):
    chats = load_free_ok(state_path)
    if action == "verdict:free_ok" and chat_id is not None:
        chats.add(chat_id)
        save_free_ok(chats, state_path)
    snap = json.loads(pathlib.Path(snap_path).read_text(encoding="utf-8"))
    text = _load_v707().build_verdict(snap, now_hhmm=now_hhmm, free_ok=(chat_id in chats))
    unchanged = str(current_text or "").strip() == text.strip()
    return {"text": text, "unchanged": unchanged, "notice": "Данные актуальны" if unchanged else "", "controls": verdict_controls()}
