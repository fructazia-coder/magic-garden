import datetime
from zoneinfo import ZoneInfo
def _to_min(hhmm):
    h, m = str(hhmm).strip().split(":", 1)
    return int(h) * 60 + int(m)
def evening_hint(sunset_hhmm="16:49", now_hhmm=None):
    cur = now_hhmm if now_hhmm is not None else datetime.datetime.now(ZoneInfo("Europe/Moscow")).strftime("%H:%M")
    if _to_min(cur) >= _to_min(sunset_hhmm):
        return f"После заката ({sunset_hhmm} MSK): уточни режим вечернего катания перед выходом."
    return ""
