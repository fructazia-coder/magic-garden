import sqlite3 as _mg_sqlite3_1606
# MG_ENSURE_ADMIN_NOTES_1606
def _mg_ensure_admin_notes_schema_1606(conn):
    try:
        cols = [r[1] for r in conn.execute("PRAGMA table_info(admin_notes)").fetchall()]
        if not cols:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS admin_notes ("
                "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                "day TEXT, "
                "note TEXT, "
                "text TEXT, "
                "body TEXT, "
                "value TEXT, "
                "author TEXT, "
                "updated_at TEXT)"
            )
            conn.commit()
    except Exception:
        pass
    return conn
def _mg_orig_sqlite_connect_1606(*args, **kwargs):
    return _mg_ensure_admin_notes_schema_1606(_mg_sqlite3_1606.connect(*args, **kwargs))

import os, datetime as dt, logging
from aiogram import Bot, Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from config import RESORTS, ADMIN_ID
from weather_engine import get_resort_weather_report
from storage import get_daily_note, set_daily_note

logger = logging.getLogger(__name__)
router = Router()
PHONE = "+7 (906) 326-33-33"

def _verdict_block(uid=None):
    try:
        import html as _h, importlib.util as _iu, json as _j, pathlib as _pl
        root = _pl.Path(__file__).resolve().parent
        kp = root / "online_kp"
        snap = _j.loads((kp / "bundle_snapshot.json").read_text(encoding="utf-8"))
        spec = _iu.spec_from_file_location("v707_prod", root / "707_mg_verdict_engine.py")
        mod = _iu.module_from_spec(spec)
        spec.loader.exec_module(mod)
        free_ok = False
        st_file = kp / "tg_free_ok_chats.json"
        if uid is not None and st_file.exists():
            free_ok = uid in set(_j.loads(st_file.read_text(encoding="utf-8")))
        return "\n" + _h.escape(mod.build_verdict(snap, free_ok=free_ok)) + "\n"
    except Exception:
        return ""

LOC = "Красная Поляна · с. Эсто-Садок, ул. Берёзовая, 58"

def get_team():
    res = set()
    for raw in (str(ADMIN_ID or ""), os.getenv("TEAM_IDS", "")):
        for x in raw.split(","):
            if x.strip().isdigit():
                res.add(int(x.strip()))
    return res

def is_team(uid):
    t = get_team()
    return uid in t if t else False

PROGRAMS = {
    "warm": ("🪵 «Тёплый лес» (3 ч)", 10000, "10 000 ₽", "3 ч · до 6 гостей · Ледяная купель\n• Приватная баня в саду + ледяная купель\n• 2 дубовых веника, чайник чая, простыни и шапки"),
    "apres": ("🔥 «Апре-ски в саду» [ХИТ]", 13500, "13 500 ₽", "3 ч · 2–4 гостя · Выгода 1 000 ₽\n• Всё из «Тёплого леса» + купель\n• Доп. веник, скраб GASTROLES (250 г) и чайный сет"),
    "reset": ("🌿 «Ритуал перезагрузки» (4 ч)", 23000, "23 000 ₽", "4 ч · до 6 гостей · Выгода 3 000 ₽\n• Баня 4 ч + ледяная купель + пармейстер (2 ч)\n• 2 доп. веника, скраб GASTROLES и чайный сет"),
    "pair": ("🕯 «Сенсорный вечер для двоих»", 22000, "22 000 ₽", "3 ч · 2 гостя · Выгода 1 500 ₽\n• Баня 3 ч + купель + 2 массажа по 60 мин\n• Доп. веник, скраб GASTROLES и чайный сет"),
    "ice": ("🧊 «Ледяной рекавери» (днём)", 2500, "2 500 / 3 500 ₽", "Строго 08:30–16:00 · 60 мин (без парной)\n• Уличная ледяная купель (4–10 °C) и горячий душ\n• Тёплая комната отдыха, термос чая с мёдом и сушками")
}

ADDONS = {
    "broom": ("Доп. дубовый веник", 1000),
    "steam": ("Арома-запарка для парной", 500),
    "scrub1": ("Скраб GASTROLES «Горный ледник»", 2000),
    "scrub2": ("Скраб GASTROLES «Кедр и мёд»", 2000),
    "scrub3": ("Скраб GASTROLES «Пряный глинтвейн»", 2000),
    "tea": ("Чайный сет «Сад и горы»", 2000),
    "mass": ("Выездной массаж (60 мин)", 4500),
    "hour": ("Продление бани (+1 час)", 3500),
}

MEMO = (
    "📖 <b>Памятка уюта Magic Garden</b>\n\n"
    "• Перед парной примите тёплый душ без мыла и наденьте шапочку.\n"
    "• Начните с 5–7 мин прогрева без веника, делайте 3–4 захода с отдыхом 10–15 мин.\n"
    "• На камни поддаём только воду или настой. Скрабы GASTROLES наносим только в душевой.\n"
    "• Прикрывайте дверь в душевую, чтобы пол в комнате отдыха был сухим. Без курения и стекла.\n"
    "• Продление (+1 час — 3 500 ₽) запрашивайте за 40 мин до конца слота."
)

class Flow(StatesGroup):
    lvl = State()
    note = State()

def main_kb(uid):
    rows = [
        [InlineKeyboardButton(text="🎿 Подобрать склон и погоду", callback_data="quiz")],
        [InlineKeyboardButton(text="🪵 Баня на дровах и купель", callback_data="banya")],
        [InlineKeyboardButton(text="🧊 Ледяной рекавери (08:30–16:00)", callback_data="prog:ice")],
        [InlineKeyboardButton(text="📖 Памятка гостя бани", callback_data="memo")],
    ]
    rows.append([
        InlineKeyboardButton(text="Сегодня", callback_data="verdict:now"),
        InlineKeyboardButton(text="Достаточно", callback_data="verdict:free_ok"),
    ])
    if is_team(uid):
        rows.append([InlineKeyboardButton(text="🔐 Пульт команды Magic Garden", callback_data="adm")])
    return InlineKeyboardMarkup(inline_keyboard=rows)

@router.message(Command("start"))
async def cmd_start(m: Message, state: FSMContext):
    # MG_QR_ENTRY_HOOK_1546
    try:
        from pathlib import Path as _MgPath
        from qr_entry_hook import track_qr_entry_soft as _mg_track_qr
        _mg_track_qr(_MgPath(__file__).with_name('qr_hits.json'), getattr(m, 'text', None))
    except Exception:
        pass
    await state.clear()
    n = await get_daily_note()
    nb = ""  # MG_HIDE_EMPTY_NOTE_1606
    t = f"🌿 <b>Magic Garden — Горный консьерж</b>\n<i>{LOC}</i>\n\nАвтономный гид для гостей: погода по высотам Красной Поляны, дровяная баня, ледяная купель и уход GASTROLES.\n{nb}{_verdict_block(m.from_user.id)}\nВыберите раздел:"
    # MG_START_FULL_CONCIERGE_1606
    from aiogram.types import InlineKeyboardButton as _MgBtn, InlineKeyboardMarkup as _MgKb
    from rich_card_adapter import build_verdict_response as _mg_start_card
    _mg_sc = _mg_start_card(m.from_user.id, 'verdict:now', store_dir='/home/elina/les/bots/magic-garden-v2')
    _mg_kb = _MgKb(inline_keyboard=[[_MgBtn(text=_b['text'], callback_data=_b['callback_data']) for _b in _row] for _row in _mg_sc['reply_markup']['inline_keyboard']])
    # MG_START_SEND_RETRY_1606
    import asyncio as _mg_sa
    for _mg_try in range(3):
        try:
            await m.answer(_mg_sc['text'], reply_markup=_mg_kb)
            break
        except Exception:
            if _mg_try == 2:
                raise
            await _mg_sa.sleep(1.5)

@router.message(Command("myid"))
async def cmd_id(m: Message):
    await m.answer(f"Ваш ID: <code>{m.from_user.id}</code>", parse_mode="HTML")

_MG_SECTOR_TITLES_1606 = {
    "sector:kp_central": ("Центральный сектор (Красная Поляна)", "Живой узел у канатных дорог: удобно для первых спусков и встречи компании без лишних переходов. Держите ровный темп и закладывайте запас до заката 16:49 MSK."),
    "sector:kp_east": ("Восточный сектор (Красная Поляна)", "Более тихие линии и лесные участки в стороне от плотного потока. Хороший выбор, когда хочется слышать снег и не торопиться."),
    "sector:kp_cirk2": ("Цирк-2 (Красная Поляна)", "Высокогорная чаша с выразительным рельефом: перед подъёмом проверьте видимость и порывы ветра, а при затягивании облаков уходите в лесной пояс."),
    "sector:rh_olympia": ("Олимпия (Роза Хутор)", "Спокойная точка входа и удобный сбор на нижнем узле. Отсюда логично подниматься на Средний ярус / Волчью скалу (1600 м) за мягким рельефом."),
    "sector:rh_zapovedny": ("Заповедный лес (Роза Хутор)", "Лесной пояс хорошо гасит ветер и бережёт ровную видимость — надёжный сценарий для спокойных дуг в переменчивую погоду."),
    "sector:rh_kavkaz": ("Кавказский Экспресс (Роза Хутор)", "Верхняя линия для ясного окна: оценивайте ветер на гребне и оставляйте время на мягкий спуск до заката 16:49 MSK."),
    "sector:gp_laura_a": ("Лаура A/A1 (Газпром)", "Предсказуемый рельеф для спокойной раскатки и первых уверенных дуг без резких перепадов."),
    "sector:gp_a2_a3": ("Лаура / Альпика A2–A3 (Газпром)", "Широкие лесные трассы (1660 м) — наш главный запасной вариант без суеты. После спуска логично вернуться в Эсто-Садок к тёплой купели и горячему сбору."),
    "sector:gp_alpika_k": ("• Альпика K1–K5 (Газпром)", "Более собранный и динамичный рельеф: хорошо ложится на свежие ноги в первой половине дня, ближе к вечеру лучше спуститься ниже."),
}

async def _mg_handle_sector_1606(c):
    from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
    from rich_card_adapter import MAGIC_GARDEN_ADDRESS, footer_for_msk, load_free_ok_chats

    data = getattr(c, "data", "") or ""
    title, note = _MG_SECTOR_TITLES_1606.get(data, ("Сектор курорта", "Сверяйте ветер и видимость перед выходом."))
    from b2b_runtime_bridge import remember_sector as _mg_rem_sec_1667
    from b2b_runtime_bridge import fire_answer as _mg_fa_sec
    _mg_fa_sec(c)
    _mg_cid_1667 = getattr(getattr(getattr(c, "message", None), "chat", None), "id", None) or getattr(getattr(c, "from_user", None), "id", 0)
    _mg_rem_sec_1667(_mg_cid_1667, title)
    try:
        from b2b_runtime_bridge import record_anon_event as _mg_ev_1767
        _mg_ev_1767("sector_menu", "any", "any", "sector_click", str(data))
    except Exception:
        pass
    msg = getattr(c, "message", None)
    chat_id = getattr(getattr(msg, "chat", None), "id", None)
    if chat_id is None:
        chat_id = getattr(getattr(c, "from_user", None), "id", 0)
    free_ok = str(chat_id) in load_free_ok_chats("/home/elina/les/bots/magic-garden-v2")
    footer = footer_for_msk(free_ok=free_ok)
    lines = [
        title,
        note,
        "Закат сегодня: 16:49 MSK",
    ]
    if footer:
        lines.append("")
        lines.append(footer)
    lines.append(MAGIC_GARDEN_ADDRESS)
    text = "\n".join(lines)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="Сегодня", callback_data="verdict:now"),
                InlineKeyboardButton(text="Достаточно", callback_data="verdict:free_ok"),
                InlineKeyboardButton(text="Назад", callback_data="home"),
            ]
        ]
    )
    if msg is not None:
        try:
            await msg.edit_text(text, reply_markup=kb)
        except Exception:
            await msg.answer(text, reply_markup=kb)
    await c.answer()



# MG_SECTOR_DIRECT_REG_1606
# MG_RIDER_PROFILE_REG_1606
@router.callback_query(lambda _c: (getattr(_c, 'data', '') or '').startswith('ride:'))
async def _mg_ride_profile_1606(c):
    from b2b_runtime_bridge import fire_answer as _mg_fa_prof
    _mg_fa_prof(c)
    try:
        from b2b_runtime_bridge import record_anon_event as _mg_pev_1830
        _mg_pev_1830("profile_2x3", "any", "any", "profile_click", str(getattr(c, "data", "")))
    except Exception:
        pass
    from aiogram.types import (InlineKeyboardButton as B, InlineKeyboardMarkup as K)
    from rich_card_adapter import build_verdict_response as f
    m = getattr(c, 'message', None)
    u = getattr(c, 'from_user', None)
    cid = getattr(u, 'id', 0)
    d = '/home/elina/les/bots/magic-garden-v2'
    r = f(cid, getattr(c, 'data', ''), getattr(m, 'text', None), store_dir=d)
    if r.get('unchanged'):
        await c.answer(r.get('toast') or 'Данные актуальны')
        return
    rows = r['reply_markup']['inline_keyboard']
    kb = K(inline_keyboard=[[B(text=b['text'], callback_data=b['callback_data']) for b in row] for row in rows])
    if m is not None:
        try:
            await m.edit_text(r['text'], reply_markup=kb)
        except Exception:
            await m.answer(r['text'], reply_markup=kb)
    await c.answer()
@router.callback_query(lambda _c: (getattr(_c, 'data', '') or '').startswith('sector:'))
async def _mg_sector_priority_1606(c):
    return await _mg_handle_sector_1606(c)

@router.callback_query(F.data == "home")
async def cb_home(c: CallbackQuery, state: FSMContext):
    await c.answer()
    await state.clear()
    n = await get_daily_note()
    nb = ""  # MG_HIDE_EMPTY_NOTE_1606
    t = f"🌿 <b>Magic Garden — Горный консьерж</b>\n<i>{LOC}</i>\n\nАвтономный гид для гостей: погода по высотам Красной Поляны, дровяная баня, ледяная купель и уход GASTROLES.\n{nb}{_verdict_block(c.from_user.id)}\nВыберите раздел:"
    await c.message.edit_text(t, parse_mode="HTML", reply_markup=main_kb(c.from_user.id))

@router.callback_query(F.data == "adm")
async def cb_adm(c: CallbackQuery, state: FSMContext):
    if not is_team(c.from_user.id):
        return
    await c.answer()
    await state.clear()
    n = await get_daily_note() or "Не задана"
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✏️ Изменить «Пометку дня»", callback_data="ednote")],
        [InlineKeyboardButton(text="🧹 Очистить пометку", callback_data="clnote")],
        [InlineKeyboardButton(text="⬅️ В меню", callback_data="home")]
    ])
    await c.message.edit_text(f"🔐 <b>Пульт команды Magic Garden</b>\n\n📌 <b>Текущая пометка:</b>\n<i>{n}</i>", parse_mode="HTML", reply_markup=kb)

@router.callback_query(F.data == "ednote")
async def cb_ednote(c: CallbackQuery, state: FSMContext):
    if not is_team(c.from_user.id):
        return
    await c.answer()
    await state.set_state(Flow.note)
    await c.message.edit_text("✏️ Напишите новым сообщением текст «Пометки дня» для гостей:")

@router.message(Flow.note)
async def msg_note(m: Message, state: FSMContext):
    if not is_team(m.from_user.id):
        return
    await set_daily_note(m.text.strip())
    await state.clear()
    await m.answer("✅ Пометка дня обновлена!", reply_markup=main_kb(m.from_user.id))

@router.callback_query(F.data == "clnote")
async def cb_clnote(c: CallbackQuery, state: FSMContext):
    if not is_team(c.from_user.id):
        return
    await set_daily_note("")
    await cb_adm(c, state)

@router.callback_query(F.data == "memo")
async def cb_memo(c: CallbackQuery):
    await c.answer()
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🪵 К программам бани", callback_data="banya")], [InlineKeyboardButton(text="⬅️ В меню", callback_data="home")]])
    await c.message.edit_text(MEMO, parse_mode="HTML", reply_markup=kb)

@router.callback_query(F.data == "banya")
async def cb_banya(c: CallbackQuery):
    await c.answer()
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🪵 «Тёплый лес» — 10 000 ₽", callback_data="prog:warm")],
        [InlineKeyboardButton(text="🔥 «Апре-ски в саду» — 13 500 ₽", callback_data="prog:apres")],
        [InlineKeyboardButton(text="🌿 «Ритуал перезагрузки» — 23 000 ₽", callback_data="prog:reset")],
        [InlineKeyboardButton(text="🕯 «Сенсорный вечер» — 22 000 ₽", callback_data="prog:pair")],
        [InlineKeyboardButton(text="🧊 «Ледяной рекавери» — от 2 500 ₽", callback_data="prog:ice")],
        [InlineKeyboardButton(text="⬅️ В меню", callback_data="home")]
    ])
    await c.message.edit_text(f"🪵 <b>Приватная баня и купель Magic Garden</b>\n<i>{LOC} · {PHONE}</i>\n\nВыберите программу:", parse_mode="HTML", reply_markup=kb)

def card_ui(k, sel):
    title, base, pstr, desc = PROGRAMS[k]
    tot = base + sum(ADDONS[a][1] for a in sel if a in ADDONS)
    al = ("\n\n<b>Дополнения:</b>\n" + "\n".join(f"• {ADDONS[a][0]} (+{ADDONS[a][1]} ₽)" for a in sel)) if sel else ""
    tstr = pstr if (k == "ice" and not sel) else f"{tot} ₽"
    txt = f"<b>{title}</b>\n\n{desc}{al}\n\n💰 <b>Итого: {tstr}</b>\n📞 Связь: <code>{PHONE}</code>"
    rows = []
    if k != "ice":
        rows.append([InlineKeyboardButton(text="➕ Добавить скраб GASTROLES / веник / массаж", callback_data=f"bld:{k}")])
    rows.append([InlineKeyboardButton(text="📩 Отправить заявку команде", callback_data=f"bk:{k}")])
    rows.append([InlineKeyboardButton(text="⬅️ К программам бани", callback_data="banya")])
    return txt, InlineKeyboardMarkup(inline_keyboard=rows)

@router.callback_query(F.data.startswith("prog:"))
async def cb_prog(c: CallbackQuery, state: FSMContext):
    await c.answer()
    k = c.data.split(":")[1]
    await state.update_data(k=k, sel=[])
    txt, kb = card_ui(k, [])
    await c.message.edit_text(txt, parse_mode="HTML", reply_markup=kb)

@router.callback_query(F.data.startswith("bld:"))
async def cb_bld(c: CallbackQuery, state: FSMContext):
    await c.answer()
    k = c.data.split(":")[1]
    d = await state.get_data()
    sel = list(d.get("sel", []))
    rows = [[InlineKeyboardButton(text=f"{'✅' if a in sel else '⬜️'} {t} (+{p} ₽)", callback_data=f"tg:{k}:{a}")] for a, (t, p) in ADDONS.items()]
    rows.append([InlineKeyboardButton(text="✔️ Готово к расчёту", callback_data=f"dn:{k}")])
    tot = PROGRAMS[k][1] + sum(ADDONS[a][1] for a in sel if a in ADDONS)
    await c.message.edit_text(f"🛠 <b>Конструктор допов</b>\n\nТекущий итог: <b>{tot} ₽</b>", parse_mode="HTML", reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))

@router.callback_query(F.data.startswith("tg:"))
async def cb_tg(c: CallbackQuery, state: FSMContext):
    _, k, a = c.data.split(":")
    d = await state.get_data()
    sel = list(d.get("sel", []))
    sel.remove(a) if a in sel else sel.append(a)
    await state.update_data(k=k, sel=sel)
    await cb_bld(c, state)

@router.callback_query(F.data.startswith("dn:"))
async def cb_dn(c: CallbackQuery, state: FSMContext):
    await c.answer()
    k = c.data.split(":")[1]
    d = await state.get_data()
    txt, kb = card_ui(k, list(d.get("sel", [])))
    await c.message.edit_text(txt, parse_mode="HTML", reply_markup=kb)

@router.callback_query(F.data.startswith("bk:"))
async def cb_bk(c: CallbackQuery, state: FSMContext, bot: Bot):
    await c.answer("Заявка отправлена!")
    k = c.data.split(":")[1]
    d = await state.get_data()
    sel = list(d.get("sel", []))
    tot = PROGRAMS[k][1] + sum(ADDONS[a][1] for a in sel if a in ADDONS)
    tstr = PROGRAMS[k][2] if (k == "ice" and not sel) else f"{tot} ₽"
    arep = ", ".join(ADDONS[a][0] for a in sel) or "без допов"
    u = c.from_user
    for mid in get_team():
        try:
            await bot.send_message(mid, f"🔔 <b>Заявка Magic Garden</b>\nПрограмма: {PROGRAMS[k][0]}\nДопы: {arep}\nИтого: <b>{tstr}</b>\nГость: {u.full_name} (@{u.username or u.id})", parse_mode="HTML")
        except Exception:
            pass
    await c.message.edit_text(f"✅ <b>Запрос на {PROGRAMS[k][0]} ({tstr}) передан команде!</b>\nМы свяжемся с вами в Telegram.\nТелефон: <code>{PHONE}</code>", parse_mode="HTML", reply_markup=main_kb(u.id))

@router.callback_query(F.data == "quiz")
async def q1(c: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb_verdict_bridge(c.model_copy(update={"data": "verdict:now"}))

@router.callback_query(F.data.startswith("lv:"))
async def q_res(c: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb_verdict_bridge(c.model_copy(update={"data": "verdict:now"}))

@router.callback_query(F.data.in_({"verdict:now", "verdict:free_ok"}))
async def cb_verdict_bridge(c: CallbackQuery):

    # MG_RICH_CARD_ADAPTER_1606
    from rich_card_adapter import build_verdict_response as _mg_build_verdict_1606
    # MG_VERDICT_LIVE_CALL_1606
    _mg_data_1606 = getattr(c, "data", "") or ""
    if _mg_data_1606 in ("verdict:now", "verdict:free_ok"):
        try:
            from b2b_runtime_bridge import record_anon_event as _mg_vev_1830
            _mg_vev_1830("verdict_bar", "any", "any", "verdict_click", _mg_data_1606)
        except Exception:
            pass
        try:
            await c.answer()
        except Exception:
            pass
        from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
        _mg_msg_1606 = getattr(c, "message", None)
        _mg_chat_1606 = getattr(getattr(_mg_msg_1606, "chat", None), "id", None)
        if _mg_chat_1606 is None:
            _mg_chat_1606 = getattr(getattr(c, "from_user", None), "id", 0)
        _mg_prev_1606 = getattr(_mg_msg_1606, "text", None)
        _mg_res_1606 = _mg_build_verdict_1606(
            _mg_chat_1606,
            _mg_data_1606,
            previous_text=_mg_prev_1606,
            store_dir="/home/elina/les/bots/magic-garden-v2",
        )
        if _mg_res_1606.get("unchanged"):
            await c.answer(_mg_res_1606.get("toast") or "Данные актуальны")
            return
        _mg_rows_1606 = [
            [
                InlineKeyboardButton(text=b["text"], callback_data=b["callback_data"])
                for b in row
            ]
            for row in _mg_res_1606["reply_markup"]["inline_keyboard"]
        ]
        _mg_kb_1606 = InlineKeyboardMarkup(inline_keyboard=_mg_rows_1606)
        if _mg_data_1606 == "verdict:free_ok":
            from b2b_runtime_bridge import format_free_ok_sector_line as _mg_sec_line_1667
            _mg_sl_1667 = _mg_sec_line_1667(_mg_chat_1606)
            if _mg_sl_1667 and _mg_sl_1667 not in _mg_res_1606["text"]:
                _mg_res_1606["text"] = _mg_sl_1667 + "\n" + _mg_res_1606["text"]
        if _mg_msg_1606 is not None:
            try:
                await _mg_msg_1606.edit_text(_mg_res_1606["text"], reply_markup=_mg_kb_1606)
            except Exception:
                await _mg_msg_1606.answer(_mg_res_1606["text"], reply_markup=_mg_kb_1606)
        try:
            await c.answer(_mg_res_1606.get("toast") or None)
        except Exception:
            pass
        return
    import html as _h, importlib.util as _iu, pathlib as _pl
    root = _pl.Path(__file__).resolve().parent
    spec = _iu.spec_from_file_location("b767_prod", root / "online_kp" / "767_aiogram_verdict_bridge.py")
    mod = _iu.module_from_spec(spec)
    spec.loader.exec_module(mod)
    res = mod.handle_verdict_callback(c.from_user.id, c.data, c.message.text or "")
    await c.answer(res["notice"] or None)
    if not res["unchanged"]:
        kb_rows = [[InlineKeyboardButton(text=b["text"], callback_data=b["callback_data"]) for b in row] for row in res["controls"]]
        kb_rows.append([InlineKeyboardButton(text="Назад", callback_data="home")])
        kb = InlineKeyboardMarkup(inline_keyboard=kb_rows)
        await c.message.edit_text(_h.escape(res["text"]), parse_mode="HTML", reply_markup=kb)
# MG_SECTOR_CB_1606



for _mg_obj_1606 in list(globals().values()):
    if hasattr(_mg_obj_1606, "callback_query") and hasattr(_mg_obj_1606.callback_query, "register"):
        try:
            from aiogram import F as _MG_F_1606
            _mg_obj_1606.callback_query.register(_mg_handle_sector_1606, _MG_F_1606.data.startswith("sector:"))
            break
        except Exception:
            pass


async def _mg_run_polling() -> None:
    import os
    from dotenv import load_dotenv
    from aiogram import Bot, Dispatcher
    load_dotenv()
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError("BOT_TOKEN_MISSING_IN_ENV")
    import socket
    from aiogram.client.session.aiohttp import AiohttpSession
    _mg_session = AiohttpSession(timeout=20)  # MG_SHORT_POLL_1606
    _mg_session._connector_init['family'] = socket.AF_INET
    bot = Bot(token=token, session=_mg_session)
    dp = Dispatcher()
    dp.include_router(router)
    # MG_POLL_RETRY_GUARD_1606
    import asyncio as _mg_asyncio_poll
    while True:
        try:
            await dp.start_polling(bot, polling_timeout=10)
            break
        except Exception:
            await _mg_asyncio_poll.sleep(3)


if __name__ == "__main__":
    import asyncio
    asyncio.run(_mg_run_polling())

# MG_RIDE_FIRST_IN_ROUTER_1606
router.callback_query.handlers.sort(key=lambda h: 0 if getattr(h.callback, '__name__', '') == '_mg_ride_profile_1606' else 1)
