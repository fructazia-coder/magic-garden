import re
def _g617():
    p = pathlib.Path(__file__).resolve().parent / '617_evening_guest_hint.py'
    s = importlib.util.spec_from_file_location('g617', p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m
def _add_ev(txt, d, now_hhmm):
    m = re.search(r"(\d{1,2}:\d{2})", str((d.get("valley_summary") or {}).get("sunset_msk") or "16:49"))
    hint = _g617().evening_hint(m.group(1) if m else "16:49", now_hhmm)
    if not hint or hint in txt:
        return txt
    ls = txt.splitlines()
    return "\n".join(ls[:-1] + [hint, ls[-1]]) if len(ls) >= 2 else txt + "\n" + hint
import importlib.util, json, os, pathlib
def _g387():
    p = pathlib.Path(__file__).resolve().parent / "387_guest_card_with_freshness.py"
    s = importlib.util.spec_from_file_location("g387", p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m
def _valley(d):
    vs = d.get("valley_summary") or {}
    sun = vs.get("sunset_msk", "нет данных")
    raw = str(vs.get("summary") or vs.get("text") or vs.get("line") or vs.get("summary_text") or next((v for k, v in vs.items() if isinstance(v, str) and "Эсто-Садок" in v), "") or "").strip()
    if raw:
        ln = raw if "закат" in raw.lower() else f"{raw} · Закат: {sun}"
    elif vs.get("lifts_total") is not None and vs.get("trails_total") is not None:
        ln = f"Эсто-Садок: {vs.get('lifts_open', 0)} из {vs['lifts_total']}, трассы {vs.get('trails_open', 0)} из {vs['trails_total']} · Закат: {sun}"
    else:
        ln = f"Закат: {sun}"
    return __import__("re").sub(r"(?<!\S)(\d+\s+из\s+\d+)(?=,\s*трасс)", r"Подъемники \1", _g387().normalize_valley_line(ln), flags=__import__("re").I)
def build_reply(zone_id, snap_path="bundle_snapshot.json", now_hhmm=None):
    sp = pathlib.Path(snap_path)
    d = json.loads(sp.read_text(encoding="utf-8"))
    z = next((x for x in d.get("zones") or () if x.get("id") == zone_id), None)
    if not z:
        return f"Зона {zone_id} не найдена в снимке."
    lbl = str(z.get("label") or zone_id)
    alt = z.get("elevation_m") or z.get("height_m") or z.get("altitude_m") or z.get("elevation") or z.get("altitude")
    if alt and str(alt) not in lbl:
        lbl = f"{lbl} ({alt if 'м' in str(alt).lower() else str(alt) + ' м'})"
    st = str(z.get("status") or "нет данных")
    ln = str(z.get("live_note") or "").strip()
    warn = " [уточнить до выхода: конфликт со срезом]" if st.lower() == "открыто" and "закрыт" in ln.lower() else ""
    norm_ln = __import__("re").sub(r"(?<!\S)(\d+\s+из\s+\d+)(?=,\s*трасс)", r"Подъемники \1", _g387().normalize_valley_line(ln), flags=__import__("re").I).replace("Подъемники Подъемники", "Подъемники") if ln else ""
    body = f"{lbl} — {st}{warn}\n{norm_ln}" if norm_ln else f"{lbl} — {st}{warn}"
    out = _g387().format_guest_card(body, valley_text=_valley(d), snap_path=sp).replace("Подъемники Подъемники", "Подъемники")
    if len(out) > 4096:
        ls = out.splitlines()
        tail = "\n".join(ls[-2:]) if len(ls) >= 2 else ""
        out = out[:max(0, 4094 - len(tail))].rstrip() + "…\n" + tail if tail else out[:4095] + "…"
    return _add_ev(out, d, now_hhmm)
def main():
    if not os.environ.get("TG_TEST_BOT_TOKEN", "").strip():
        print("SANDBOX_DRY_RUN: TG_TEST_BOT_TOKEN не задан (сеть не вызывается)")
        print(build_reply("kp_cirk2"))
        return
    raise SystemExit("Сетевой опрос запускается только вручную после проверки токена тестового бота.")
if __name__ == "__main__":
    main()
