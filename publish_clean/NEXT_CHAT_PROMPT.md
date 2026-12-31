Продолжаем проект Magic Garden (Краснодарский край, с. Эсто-Садок, ул. Берёзовая, 58).
Адрес строго единый везде: Краснодарский край, с. Эсто-Садок, ул. Берёзовая, 58 (старые варианты «29А / 30» вычищены, не возвращать).
Секреты (.env, .env.test, токены) никогда не печатать на экран, не передавать аргументами командной строки и не сохранять в отчёты/снимки/Git. Все команды давать в подоболочке ( ... ) с set -euo pipefail.

Фактическое состояние на 29.12.2026 (23:33 MSK):
1. Подтверждённый коммит в /home/elina/obsidian-discuss/MagicGarden_IP (ветка master): b0e05f3 (закрыт пакет 1397–1426). Пакет 1427–1456 (qr_hits_counter.py) был предложен последним — проверить, запускался ли он, и не дублировать уже сделанное.
2. Рабочие каталоги:
   - /home/elina/obsidian-discuss/MagicGarden_IP/online_kp (эталон, 151_run_all_tests.py: 34/34 passed, все 5 мутационных наборов 100.0%).
   - /home/elina/les/bots/magic-garden-v2 (живой контур, .venv, права на .env и .env.test = 600, ключи .env: ADMIN_ID,BOT_TOKEN; .env.test: TEST_BOT_TOKEN,ADMIN_CHAT_ID).
   - /home/elina/obsidian-discuss/MagicGarden_IP/publish_clean (чистая витрина релиза: LAUNCH_CARD.md, QR_SIGNAGE_COPY.md, qr_signage_print.html, build_qr_cards.py, push_github.sh, systemd/).
   - Архив: /home/elina/obsidian-discuss/MagicGarden_IP/_backups/magic-garden_step1426.tar.gz (20K, без .env*). GIT_ORIGIN=NONE.
3. Работающие сервисы systemd --user (USER_LINGER=yes):
   - magic-garden-v2.service (active, Restart=always, TZ=Europe/Moscow, точка входа _mg_run_polling(), BOT_PID_COUNT=1).
   - magic-garden-refresh.timer (active, каждые 20 мин обновляет метки свежести bundle_snapshot.json через refresh_snapshot_v2.py, не трогая закат 16:49 MSK).
   - magic-garden-logrotate.timer (active, daily, rotate_logs_v2.sh с порогом 2 МБ).
   - Пульт владельца в /home/elina/les/bots/magic-garden-v2: status_v2.sh, restart_v2.sh, start_v2.sh, stop_v2.sh.
4. UX (0 анкет и вопросов на входе; старые коллбэки quiz и lv:* перенаправлены на verdict:now):
   - 00:00–15:29 MSK: приоритет открытых зон + мягкий вариант + встреча в 13:30; внизу одна строка polyana.rent (MAGICGARDEN, −10%).
   - 15:30–19:29 MSK: переход к вечеру вокруг заката 16:49 MSK; внизу баня на дровах с купелью («Тёплый лес» / «Апре-ски в саду») и «Ледяной рекавери» (08:30–16:00).
   - 19:30–23:59 MSK: вечерний режим; внизу ночной ски-сервис (парафин от 1 200 ₽, канты и парафин от 2 200 ₽, ремонт от 1 500 ₽; 2 фото скользяка до курьера).
   - Кнопка «Достаточно» (verdict:free_ok) скрывает нижнюю строку во всех режимах и сохраняет выбор в tg_free_ok_chats.json; повторный клик отвечает «Данные актуальны».
5. План на этот чат:
   - Сначала провести короткий живой тест работающего бота в Telegram (вход /start, кнопки «Сегодня» / «Достаточно» / «Назад», повторный клик, отсутствие старого адреса и вопросов, свежий журнал magic-garden-v2.service с маскировкой токенов).
   - После живого теста двигаться пакетами по 30 шагов (начиная с 1427–1456, если qr_hits_counter.py ещё не создан, иначе с 1457–1486) без повторения уже закрытых проверок.
