from __future__ import annotations
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
MAGIC_GARDEN_ADDRESS = (
    "Краснодарский край, с. Эсто-Садок, ул. Берёзовая, 58"
)
MSK_TZ = timezone(timedelta(hours=3))
FREE_OK = "tg_free_ok_chats.json"
PROFILES_FILE = "tg_rider_profiles.json"
GEARS = {"ski": "Лыжи", "board": "Сноуборд"}
LEVELS = {"beg": "Новичок", "mid": "Уверенный", "pro": "Фрирайд"}
DATA = {
    ("ski", "beg"): (
        "спокойное катание на лыжах и первые уверенные дуги",
        "Роза Хутор — Средний ярус / Волчья скала (1600 м)",
        "ровный уклон под плуг и мягкие повороты",
        "Газпром (Лаура) — Верхние лесные трассы (1660 м)",
    ),
    ("ski", "mid"): (
        "ритмичный карвинг и длинные связки на лыжах",
        "Роза Хутор — Заповедный лес (1600 м)",
        "ровное покрытие под кант без резких сужений",
        "Лаура / Альпика A2–A3 (1660 м)",
    ),
    ("ski", "pro"): (
        "внетрассовые линии и мягкий снег на лыжах",
        "Красная Поляна — Цирк-2 (проверь видимость и ветер)",
        "слой 11 см и ветер до 5 км/ч дают читаемый рельеф",
        "Роза Хутор — Заповедный лес (уход в лес при тумане)",
    ),
    ("board", "beg"): (
        "перекантовки на сноуборде без лишних выстёгиваний",
        "Газпром (Лаура) — Верхние лесные трассы (1660 м)",
        "широкий профиль и минимум плоских переходов",
        "Роза Хутор — Средний ярус / Волчья скала (1600 м)",
    ),
    ("board", "mid"): (
        "широкие дуги и ровный ход на сноуборде",
        "Лаура / Альпика A2–A3 (1660 м)",
        "широкие трассы без длинных плоских траверсов",
        "Роза Хутор — Заповедный лес (1600 м)",
    ),
    ("board", "pro"): (
        "фрирайд и лесные карманы на сноуборде",
        "Красная Поляна — Цирк-2 (сверь лавинную сводку)",
        "ветер до 5 км/ч и слой 11 см без жёсткой корки",
        "Роза Хутор — Заповедный лес (понятный выкат)",
    ),
}
def _p(name, d=None):
    b = Path(d) if d is not None else Path(__file__).resolve().parent
    return b / name
def _rj(name, default, d=None):
    p = _p(name, d)
    if not p.exists():
        return default
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return default
def _wj(name, val, d=None):
    p = _p(name, d)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(val, ensure_ascii=False), encoding="utf-8")
    tmp.replace(p)
def load_free_ok_chats(store_dir=None):
    r = _rj(FREE_OK, [], store_dir)
    return {str(x) for x in r} if isinstance(r, list) else set()
def footer_for_msk(now_dt=None, free_ok=False):
    if free_ok:
        return ""
    dt = (now_dt or datetime.now(MSK_TZ)).astimezone(MSK_TZ)
    m = dt.hour * 60 + dt.minute
    rit = (
        "🌿 Вечерний ритуал после горы:\n"
        "Дровяная баня с купелью «Тёплый лес» (3 ч) — 10 000 ₽."
    )
    if m < 930:
        return (
            rit + "\nВстреча в 13:30. Прокат polyana.rent, "
            "промокод MAGICGARDEN (−10%)."
        )
    if m < 1170:
        return (
            rit + " Ещё: «Апре-ски в саду» и "
            "«Ледяной рекавери» (08:30–16:00)."
        )
    return (
        rit + "\nНочной ски-сервис: парафин от 1 200 ₽, "
        "канты+парафин от 2 200 ₽, ремонт от 1 500 ₽ "
        "(2 фото скользяка до курьера)."
    )
def _kb(g, lv, free_ok):
    rows = [
        [
            {"text": ("• " if g == k else "") + v,
             "callback_data": f"ride:gear:{k}"}
            for k, v in GEARS.items()
        ],
        [
            {"text": ("• " if lv == k else "") + v,
             "callback_data": f"ride:lvl:{k}"}
            for k, v in LEVELS.items()
        ],
        [
            {"text": "Центральный сектор",
             "callback_data": "sector:kp_central"},
            {"text": "Восточный сектор",
             "callback_data": "sector:kp_east"},
        ],
        [
            {"text": "Цирк-2", "callback_data": "sector:kp_cirk2"},
            {"text": "Олимпия", "callback_data": "sector:rh_olympia"},
        ],
        [
            {"text": "Заповедный лес",
             "callback_data": "sector:rh_zapovedny"},
            {"text": "Кавказский Экспресс",
             "callback_data": "sector:rh_kavkaz"},
        ],
        [
            {"text": "Лаура A/A1", "callback_data": "sector:gp_laura_a"},
            {"text": "Лаура / Альпика A2–A3",
             "callback_data": "sector:gp_a2_a3"},
        ],
        [{"text": "• Альпика K1–K5",
          "callback_data": "sector:gp_alpika_k"}],
    ]
    if not free_ok:
        rows.append([
            {"text": "🪵 Открыть и настроить ритуал",
             "callback_data": "banya"}
        ])
    rows.append([
        {"text": "Сегодня", "callback_data": "verdict:now"},
        {"text": "Достаточно", "callback_data": "verdict:free_ok"},
        {"text": "Назад", "callback_data": "home"},
    ])
    return rows
def build_verdict_response(
    chat_id, action, previous_text=None, now_dt=None, store_dir=None
):
    cid = str(chat_id)
    chats = load_free_ok_chats(store_dir)
    if action == "verdict:free_ok":
        chats.add(cid)
        _wj(FREE_OK, sorted(chats), store_dir)
    elif action == "verdict:now" and cid in chats:
        chats.discard(cid)
        _wj(FREE_OK, sorted(chats), store_dir)
    profs = _rj(PROFILES_FILE, {}, store_dir)
    cur = profs.get(cid, {}) if isinstance(profs, dict) else {}
    g = cur.get("gear", "ski")
    lv = cur.get("level", "beg")
    if action.startswith("ride:gear:"):
        v = action.split(":")[2]
        if v in GEARS:
            g = v
            profs[cid] = {"gear": g, "level": lv}
            _wj(PROFILES_FILE, profs, store_dir)
    elif action.startswith("ride:lvl:"):
        v = action.split(":")[2]
        if v in LEVELS:
            lv = v
            profs[cid] = {"gear": g, "level": lv}
            _wj(PROFILES_FILE, profs, store_dir)
    g = g if g in GEARS else "ski"
    lv = lv if lv in LEVELS else "beg"
    goal, pri, why, bak = DATA[(g, lv)]
    free_ok = cid in chats
    lines = [
        f"⛰ Подбор Magic Garden · {GEARS[g]} · {LEVELS[lv]}",
        f"Под задачу «{goal}» подходит {pri}.",
        f"−1…+1 °C, ветер до 5 км/ч, снег 11 см. Почему: {why}.",
        f"Запасной вариант: {bak}.",
        "После заката (16:49 MSK): уточни вечернее катание.",
    ]
    ft = footer_for_msk(now_dt=now_dt, free_ok=free_ok)
    if ft:
        lines.append(ft)
    lines.append(MAGIC_GARDEN_ADDRESS)
    text = "\n\n".join(lines)
    same = previous_text is not None and previous_text.strip() == text.strip()
    return {
        "text": text,
        "reply_markup": {"inline_keyboard": _kb(g, lv, free_ok)},
        "unchanged": same,
        "toast": "Данные актуальны" if same else "",
        "free_ok": free_ok,
    }

import json as _mg_j2, pathlib as _mg_p2, time as _mg_t2
_MG_BASE_BVR = build_verdict_response
def _mg_read_cached_now():
    cf = _mg_p2.Path(__file__).with_name("live_now_cache.json")
    if not cf.exists():
        return None
    try:
        d = _mg_j2.loads(cf.read_text(encoding="utf-8"))
        return d.get("now") if _mg_t2.time() - float(d.get("saved_ts", 0)) <= 10800 else None
    except Exception:
        return None
def format_live_weather_tip(n):
    if not isinstance(n, dict):
        return "За окном: подтягиваем свежий срез неба с Open-Meteo."
    c = n.get("weather_code")
    sn, rn, pr = float(n.get("snow_cm_h") or 0), float(n.get("rain_mm") or 0), float(n.get("precip_mm") or 0)
    cl, w = int(n.get("cloud_pct", 50)), float(n.get("wind_ms") or 0)
    obs = str(n.get("obs_hm") or "")
    is_day = (not obs) or ("07:30" <= obs <= "16:45")
    if sn > 0 or c in (71, 73, 75, 77, 85, 86):
        tip = "сыплет снег — со светлой линзой рельеф читается лучше; держим запасной 1660 м, вечером высушим вещи."
    elif rn > 0 or c in (51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82, 95, 96, 99):
        tip = "внизу влажно — спасает мембрана, а после спуска ждёт жаркая баня «Тёплый лес»."
    elif (c in (0, 1) or cl < 35) and pr == 0:
        tip = (
            "ясно и солнечно — бери тёмную линзу и SPF, после обеда на южных выкатах снег мягче."
            if is_day
            else "небо чистое, но солнце уже уходит за хребет — к спуску заметно свежеет."
        )
    else:
        tip = "облака ходят по хребту — выручит универсальная линза, держим запасной 1660 м."
    if w >= 10:
        tip += f" На гребнях задувает ({w:.1f} м/с) — в лесу сейчас уютнее."
    t_lbl = f" ({obs} MSK)" if obs else ""
    return f"За окном{t_lbl}: {float(n.get('temp_c', 0)):+.1f} °C, {tip}"
def build_verdict_response(*a, **kw):
    now_info = kw.pop("now_info", None)
    if now_info is None:
        now_info = _mg_read_cached_now()
    res = _MG_BASE_BVR(*a, **kw)
    hdr = (
        "Magic Garden · свежая сводка Open-Meteo\n"
        + format_live_weather_tip(now_info)
        + "\nНиже — твой снаряд, уровень и 9 секторов. Кнопка «Достаточно» оставит только маршрут."
    )
    if isinstance(res, dict) and isinstance(res.get("text"), str) and "За окном" not in res["text"]:
        return {**res, "text": hdr + "\n\n" + res["text"]}
    return res
