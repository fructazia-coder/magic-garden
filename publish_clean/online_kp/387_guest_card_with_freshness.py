import re, time
from pathlib import Path
SNAP = Path(__file__).resolve().parent / 'bundle_snapshot.json'
def normalize_valley_line(text):
    t = str(text or '')
    if 'подъемник' not in t.lower() and 'подъёмник' not in t.lower():
        t = re.sub(r'(?<!\S)(\d+\s+из\s+\d+)(?=,\s*трасс)', r'Подъемники \1', t, count=1, flags=re.I)
    return t
def freshness_badge(snap_path=SNAP, now_ts=None, max_age_min=30):
    p = Path(snap_path)
    if not p.exists():
        return 'Свежесть данных: снимок не найден'
    now = time.time() if now_ts is None else float(now_ts)
    age_min = max(0, int((now - p.stat().st_mtime) // 60))
    if age_min <= max_age_min:
        return f'Данные свежие ({age_min} мин назад)'
    return f'Внимание: данные обновлены {age_min} мин назад (старше {max_age_min} мин)'
def format_guest_card(card_text, valley_text='', snap_path=SNAP, now_ts=None):
    parts = [str(card_text or '').strip()]
    if valley_text:
        parts.append(normalize_valley_line(valley_text))
    parts.append(freshness_badge(snap_path=snap_path, now_ts=now_ts))
    return '\n'.join(x for x in parts if x)
if __name__ == '__main__':
    out = format_guest_card('Цирк-2: открыто', 'Эсто-Садок: 0 из 6, трассы 0 из 10 · Закат: 16:49 MSK')
    assert 'Подъемники 0 из 6' in out and ('Данные свежие' in out or 'Внимание: данные обновлены' in out)
    print('GUEST_CARD_387_OK')
