import importlib.util, pathlib
import datetime
from zoneinfo import ZoneInfo
ADDR = "с. Эсто-Садок, ул. Берёзовая, 58"
def _mins(hhmm):
    h, m = str(hhmm).strip().split(":", 1)
    return int(h) * 60 + int(m)
def quiet_note(now_min, free_ok=False):
    if free_ok:
        return ""
    if now_min < 15 * 60 + 30:
        return "Если снаряжение ещё не брали: в polyana.rent для гостей сада действует MAGICGARDEN (−10%)."
    if now_min < 19 * 60 + 30:
        return "К возвращению можно попросить затопить баню на дровах с купелью («Тёплый лес» или «Апре-ски в саду»); без растопки днём (08:30–16:00) открыт «Ледяной рекавери»."
    return "Если поймали камень или кант не держит: с 19:30 работает ночной ски-сервис (парафин от 1 200 ₽, канты и парафин от 2 200 ₽, ремонт от 1 500 ₽; нужны 2 фото скользяка до курьера)."
def build_verdict(snap, now_hhmm=None, free_ok=False):
    cur = now_hhmm if now_hhmm is not None else datetime.datetime.now(ZoneInfo("Europe/Moscow")).strftime("%H:%M")
    nm = _mins(cur)
    zones = (snap or {}).get("zones") or ()
    vs = (snap or {}).get("valley_summary") or {}
    sunset = str(vs.get("sunset_msk") or "16:49 MSK")
    clean = []
    for z in zones:
        st = str(z.get("status") or "").lower()
        ln = str(z.get("live_note") or "").lower()
        if st == "открыто" and "закрыт" in ln:
            continue
        clean.append(z)
    open_z = [z for z in clean if str(z.get("status") or "").lower() == "открыто"]
    part_z = [z for z in clean if str(z.get("status") or "").lower() == "частично"]
    ranked = open_z + part_z
    pick = ranked[0] if ranked else (clean[0] if clean else None)
    soft = next((z for z in ranked if pick and z.get("id") != pick.get("id")), None)
    lines = [f"Magic Garden · {ADDR}"]
    if nm < 15 * 60 + 30:
        if pick:
            lines.append(f"Сейчас лучше смотреть на: {pick.get('label', pick.get('id'))} — {pick.get('status', 'нет данных')}.")
        else:
            lines.append("По открытым секторам данных нет — этого я не знаю.")
        if soft and pick and soft.get("id") != pick.get("id"):
            lines.append(f"Спокойный вариант рядом: {soft.get('label', soft.get('id'))}. Если компания разделилась — встреча в 13:30.")
        lines.append(f"Закат: {sunset}.")
    elif nm < 19 * 60 + 30:
        lines.append(f"Переход к вечеру (закат {sunset}): пора спускаться с верхов и проверить режим вечернего катания.")
    else:
        head = pick.get("label", pick.get("id")) if pick else "секторах долины"
        lines.append(f"Дневные склоны закрыты (закат был в {sunset}). Утром первым проверь {head}.")
    _p387 = pathlib.Path(__file__).resolve().parent / "387_guest_card_with_freshness.py"
    _sp = importlib.util.spec_from_file_location("g387_v", _p387)
    _m387 = importlib.util.module_from_spec(_sp)
    _sp.loader.exec_module(_m387)
    lines.append(_m387.freshness_badge())
    note = quiet_note(nm, free_ok=free_ok)
    if note:
        lines.append("\n" + note)
    return "\n".join(lines)
