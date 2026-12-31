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
    await state.clear()
    n = await get_daily_note()
    nb = f"\n📌 <b>Пометка дня:</b> <i>{n}</i>\n" if n else ""
    t = f"🌿 <b>Magic Garden — Горный консьерж</b>\n<i>{LOC}</i>\n\nАвтономный гид для гостей: погода по высотам Красной Поляны, дровяная баня, ледяная купель и уход GASTROLES.\n{nb}{_verdict_block(m.from_user.id)}\nВыберите раздел:"
    await m.answer(t, parse_mode="HTML", reply_markup=main_kb(m.from_user.id))

@router.message(Command("myid"))
async def cmd_id(m: Message):
    await m.answer(f"Ваш ID: <code>{m.from_user.id}</code>", parse_mode="HTML")

@router.callback_query(F.data == "home")
async def cb_home(c: CallbackQuery, state: FSMContext):
    await c.answer()
    await state.clear()
    n = await get_daily_note()
    nb = f"\n📌 <b>Пометка дня:</b> <i>{n}</i>\n" if n else ""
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
async def _mg_run_polling() -> None:
    import os
    from dotenv import load_dotenv
    from aiogram import Bot, Dispatcher
    load_dotenv()
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError("BOT_TOKEN_MISSING_IN_ENV")
    bot = Bot(token=token)
    dp = Dispatcher()
    dp.include_router(router)
    await dp.start_polling(bot)


if __name__ == "__main__":
    import asyncio
    asyncio.run(_mg_run_polling())
