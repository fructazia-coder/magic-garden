_FREE_OK_FILE = __import__("pathlib").Path(__file__).resolve().parent / "tg_free_ok_chats.json"
def _load_free_ok():
    try:
        return set(json.loads(_FREE_OK_FILE.read_text(encoding="utf-8"))) if _FREE_OK_FILE.exists() else set()
    except Exception:
        return set()
def _save_free_ok(chats):
    tmp = _FREE_OK_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(sorted(chats), ensure_ascii=False), encoding="utf-8")
    tmp.replace(_FREE_OK_FILE)
_FREE_OK_CHATS = _load_free_ok()
import importlib.util, json, pathlib
def _g387():
    p = pathlib.Path(__file__).resolve().parent / "387_guest_card_with_freshness.py"
    s = importlib.util.spec_from_file_location("g387", p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m
def _v707():
    p = pathlib.Path(__file__).resolve().parent / "707_mg_verdict_engine.py"
    s = importlib.util.spec_from_file_location("v707", p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m
def build_keyboard(snap, active_zone=None, include_controls=False):
    btns = list()
    for z in snap.get("zones") or ():
        zid = z.get("id")
        lbl = str(z.get("label") or zid).split(" (", 1)[0].strip()
        if zid:
            pref = "• " if active_zone and zid == active_zone else ""
            btns.append({"text": f"{pref}{lbl}", "callback_data": f"zone:{zid}"})
    rows = [btns[i:i + 2] for i in range(0, len(btns), 2)]
    if include_controls:
        rows.append([{"text": "Сегодня", "callback_data": "verdict:now"}, {"text": "Достаточно", "callback_data": "verdict:free_ok"}])
    return {"inline_keyboard": rows}
def build_welcome_text(snap, now_hhmm=None):
    vs = (snap or {}).get("valley_summary") or {}
    sun = vs.get("sunset_msk", "нет данных")
    raw = str(vs.get("summary") or vs.get("text") or vs.get("line") or vs.get("summary_text") or next((v for k, v in vs.items() if isinstance(v, str) and "Эсто-Садок" in v), "") or "").strip()
    if raw:
        v = raw if "закат" in raw.lower() else f"{raw} · Закат: {sun}"
    elif vs.get("lifts_total") is not None and vs.get("trails_total") is not None:
        v = f"Эсто-Садок: {vs.get('lifts_open', 0)} из {vs['lifts_total']}, трассы {vs.get('trails_open', 0)} из {vs['trails_total']} · Закат: {sun}"
    else:
        v = f"Эсто-Садок · Закат: {sun}"
    sp = pathlib.Path(__file__).resolve().parent / '617_evening_guest_hint.py'
    spec = importlib.util.spec_from_file_location('g617', sp)
    m617 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m617)
    hm = __import__("re").search(r"(\d{1,2}:\d{2})", str(sun))
    ev = m617.evening_hint(hm.group(1) if hm else "16:49", now_hhmm)
    mid = ("\n" + ev) if ev else ""
    return "Magic Garden · Эсто-Садок, ул. Берёзовая, 58\n" + _g387().normalize_valley_line(v) + mid + "\nВыбери сектор ниже — карточка обновится здесь же:"
def plan_actions(upd, snap, reply_fn):
    actions = list()
    valid = {z.get("id") for z in snap.get("zones") or () if z.get("id")}
    if "message" in upd and isinstance(upd["message"], dict):
        cid = (upd["message"].get("chat") or {}).get("id")
        if cid is not None:
            kb_json = json.dumps(build_keyboard(snap, include_controls=True), ensure_ascii=False)
            actions.append(("sendMessage", {"chat_id": cid, "text": _v707().build_verdict(snap), "reply_markup": kb_json,}))
    elif "callback_query" in upd and isinstance(upd["callback_query"], dict):
        cq = upd["callback_query"]
        cq_id = cq.get("id")
        data = str(cq.get("data") or "")
        if data in ("verdict:now", "verdict:free_ok"):
            msg = cq.get("message") if isinstance(cq.get("message"), dict) else {}
            cid = (msg.get("chat") or {}).get("id")
            msg_id = msg.get("message_id")
            if data == "verdict:free_ok" and cid is not None:
                _FREE_OK_CHATS.add(cid)
                _save_free_ok(_FREE_OK_CHATS)
            v_text = _v707().build_verdict(snap, free_ok=(cid in _FREE_OK_CHATS))
            v_same = bool(msg_id) and str(msg.get("text") or "").strip() == v_text.strip()
            if cq_id is not None:
                cb_v = {"callback_query_id": cq_id}
                if v_same:
                    cb_v["text"] = "Данные актуальны"
                actions.append(("answerCallbackQuery", cb_v))
            if cid is not None and not v_same:
                kb_json = json.dumps(build_keyboard(snap, include_controls=True), ensure_ascii=False)
                p = {"chat_id": cid, "text": v_text, "reply_markup": kb_json,}
                if msg_id:
                    p["message_id"] = msg_id
                    actions.append(("edit" + "MessageText", p))
                else:
                    actions.append(("sendMessage", p))
            return actions
        raw_z = data.split(":", 1)[1] if data.startswith("zone:") else ""
        zid = raw_z if raw_z in valid else ("kp_central" if "kp_central" in valid else next(iter(valid), ""))
        msg = cq.get("message") or {}
        cid = (msg.get("chat") or {}).get("id")
        msg_id = msg.get("message_id")
        text = reply_fn(zid) if (cid is not None and zid) else ""
        unchanged = bool(text) and msg_id is not None and str(msg.get("text") or "").strip() == text.strip()
        if cq_id is not None:
            cb = {"callback_query_id": cq_id}
            if unchanged:
                cb["text"] = "Данные актуальны"
            actions.append(("answerCallbackQuery", cb))
        if cid is not None and zid and not unchanged:
            kb_json = json.dumps(build_keyboard(snap, active_zone=zid, include_controls=True), ensure_ascii=False)
            p = {"chat_id": cid, "text": text, "reply_markup": kb_json,}
            if msg_id is not None:
                p["message_id"] = msg_id
                actions.append(("editMessageText", p))
            else:
                actions.append(("sendMessage", p))
    return actions
