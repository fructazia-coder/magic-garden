# Magic Garden — сводный handoff (30.12.2026, 13:07 MSK)
- Единый адрес: Краснодарский край, с. Эсто-Садок, ул. Берёзовая, 58.
- Бот: @mg_test_kp_bot, сервисы magic-garden-v2.service и magic-garden-refresh.timer (systemctl --user).
- Ротация токена выполнена скрыто через getpass.getpass (права .env: 600, временная копия удалена).
- Коммиты B2B v2 в ветке master: 7aff6b4 (пакет 1607-1636), 5ab04bf (пакет 1637-1666), ed2df37 (пакет 1667-1696), 7adc21c (пакет 1697-1726).
- Точки отката без .env* (права 600): _backups/pre_1607_1249.tar.gz, _backups/pre_1607_1249/live_pre_1607.tar.gz, _backups/pre_1637_1252/live_pre_1637.tar.gz, _backups/pre_1667_1255/live_pre_1667.tar.gz, _backups/pre_1697/live_pre_1697.tar.gz, _backups/magic-garden_handoff_1307.tar.gz.
- Снимок погоды: refresh_snapshot_v2.py обновляет bundle_snapshot.json каждые 20 мин; b2b_runtime_bridge.py выбирает 1600 м при свежести до 60 мин и 1660 м при устаревании.
- Печать A5: publish_clean/qr_signage_print.html (4 листа с ISO QR коррекции M: gate, lobby, spa, skiservice).
- Неприкосновенные узлы сохранены: cb_banya, cb_prog, cb_bld, MG_QR_ENTRY_HOOK_1546, _mg_ride_profile_1606 на позиции 0.
- Секреты (.env, .env.test, токены) не выводились и не включались в архивы или Git.
- Живой тест в Telegram (13:21 MSK): /start отвечает полной карточкой, адрес ул. Берёзовая, 58, 2x3, 9 секторов и окно 00:00-15:29 подтверждены.
- Пакет 1727-1756: кэш 15с в b2b_runtime_bridge.py, атомарная запись quiet_sector_helper.py, дедупликация в b2b_event_log.py.
- Пакет 1757-1786: оформлены 4 листа A5 (gate, lobby, spa, skiservice), подключён record_anon_event (7 полей без chat_id), собрана памятка publish_clean/NATALIA_DEMO_GUIDE.md.
- Пакет 1787-1816: smart_upsell_engine.py (72 сценария, порог 30 кликов) и стенд publish_clean/NATALIA_SMART_UPSELL_DEMO.html.
- Правка отклика (13:59 MSK): c.answer в cb_verdict_bridge обёрнут в мягкий перехват при задержке VPN (query is too old), точка отката _backups/pre_1817/live_pre_1817.tar.gz.
- Снимок 30.12.2026 14:16 MSK: суть работы сохранена (пилот Magic Garden, Краснодарский край, с. Эсто-Садок, ул. Берёзовая, 58; @mg_test_kp_bot; B2B-каркас с порогом 30 кликов и 7 обезличенными полями). Мутации 6/6 пойманы. Рекомендации дизайнеров: живые заголовки без техметок на стенде Натальи и верхние индексы 01-04 на листах A5.
- Ускорение переподключения (14:29 MSK): AiohttpSession(timeout=45) -> AiohttpSession(timeout=20) в bot_tg.py, точка отката _backups/pre_1827/live_pre_1827.tar.gz.
- Финальная точка перед показом (31.12.2026): коммиты a7f4248 и 5d30e1b (стенд и 4 листа A5 без техметок, индексы 01-04, адрес Краснодарский край, с. Эсто-Садок, ул. Берёзовая, 58).
- Исправлен UnboundLocalError в _mg_handle_sector_1606 (31.12.2026): PATCHED_SECTOR_CID_OK, точка отката _backups/pre_fix_sector_cid/live_pre.tar.gz.
- Параллельный c.answer() через create_task в секторах и профиле 2x3 (31.12.2026): PARALLEL_CB_ANSWER_OK, точка отката _backups/pre_fast_cb/live_pre.tar.gz.
- Обёртка fire_answer для фонового c.answer() без предупреждений при задержке сети (31.12.2026): QUIET_FIRE_ANSWER_OK.
- Старт теста с Натальей (31.12.2026): включена обезличенная запись секторов, profile_2x3, verdict:now и verdict:free_ok в online_kp/b2b_v2/b2b_events.jsonl (7 полей без chat_id).
- Переезд на VPS pogovo-01 (193.233.127.219, Нидерланды, 31.12.2026): TCP_443_MS=12.0 мс, .env с правами 600, локальный сервис на Happi отключён.

- 31.12.2026: CONSILIUM_1_TO_6=OK (weather_engine.py + rich_card_adapter.py).

- 31.12.2026: выкат на pogovo-01 (COPY_AND_LOGIC=OK, RENDER_MS=0.35, active).
