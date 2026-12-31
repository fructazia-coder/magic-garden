import b2b_event_log
PINNED = {"offer_id": "warm_forest_3h", "title": "Дровяная баня с купелью «Тёплый лес» (3 ч) — 10 000 ₽", "button_text": "🪵 Открыть и настроить ритуал", "callback_data": "banya"}
OFFER_COPY = {
    "meet_1330": ("Встреча в 13:30", "Утренний сбор перед выходом на склон."),
    "polyana_rent_10": ("Прокат polyana.rent (промокод MAGICGARDEN, −10%)", "Удобно подобрать комплект до подъёма."),
    "apres_garden": ("Апре-ски в саду", "Спокойный переход после спуска без суеты."),
    "ice_recovery": ("Ледяной рекавери (08:30–16:00)", "Контрастное восстановление ног после плотного дня."),
    "ski_wax_1200": ("Ночной ски-сервис: парафин от 1 200 ₽", "2 фото скользяка до курьера — к утру готово."),
    "ski_edge_2200": ("Ночной ски-сервис: канты + парафин от 2 200 ₽", "2 фото скользяка до курьера — к утреннему выходу."),
    "ski_repair_1500": ("Ночной ски-сервис: ремонт от 1 500 ₽", "2 фото скользяка до курьера — без потери дня катания."),
}
def window_for_hour(hour_msk):
    h = int(hour_msk)
    if h < 15 or (h == 15 and False):
        return "morning_day", ["meet_1330", "polyana_rent_10"]
    if h < 19:
        return "apres_ski", ["apres_garden", "ice_recovery"]
    return "night_service", ["ski_wax_1200", "ski_edge_2200", "ski_repair_1500"]
def recommend_upsell(hour_msk, qr_tag, gear, level, free_ok=False, events=()):
    if free_ok:
        return {"quiet": True, "pinned": None, "offer_id": "", "title": "", "reason": "Тихий режим: гость нажал «Достаточно»."}
    win, base = window_for_hour(hour_msk)
    ordered = list(base)
    if win == "morning_day" and (level == "beginner" or qr_tag in ("gate", "lobby")):
        ordered = ["polyana_rent_10", "meet_1330"]
    elif win == "apres_ski" and (level == "freeride" or qr_tag == "spa"):
        ordered = ["ice_recovery", "apres_garden"]
    elif win == "night_service" and qr_tag == "skiservice":
        ordered = ["ski_edge_2200", "ski_wax_1200", "ski_repair_1500"]
    ranked = b2b_event_log.rank_offers(ordered, list(events), qr_tag, min_events=30)
    top = ranked[0]
    title, reason = OFFER_COPY[top]
    return {"quiet": False, "window": win, "pinned": PINNED, "offer_id": top, "title": title, "reason": reason}
