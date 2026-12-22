# User memory

## Chat archive (2026-12-13)

- User's 33 OpenHands conversations were exported, then 32 deleted (only the
  current conversation kept). Archive lives in that conversation's sandbox:
  `/workspace/project/chat_archive/` (~469 MB):
  `CHATS_HISTORY.md` (8.8 MB, all dialogues), `transcripts/`, `dialogues/`,
  `raw/*.json.gz` (full event streams), `manifest.json`, `README.md`.
  Download bundle: `/workspace/project/chat_archive_bundle.tar.gz` (16 MB, no raw).
- Export tooling: `chat_archive/tools/{export_chats,verify_archive,delete_chats}.py`.
- Cloud API facts: list `GET /api/v1/app-conversations/search?limit=100`;
  events `GET /api/v1/conversation/{id}/events/search?limit=100&page_id=N`
  (`page_id` is an offset cursor; stop when `next_page_id` is null);
  delete `DELETE /api/v1/app-conversations/{id}`;
  count `GET /api/v1/conversation/{id}/events/count` (reports ~2 hidden events
  more than `events/search` exposes — not data loss).
- Published (2026-12-13) to public repo `grigoriy131112-sketch/deeprealm-site`,
  branch `openhands-memory`, folder `.openhands/memory/all-chats-2026-12-13/`
  (CHATS_HISTORY.md + dialogues/ + transcripts/ + INDEX.md + manifest.json).
  Pushed copy is **redacted** (GitHub tokens, Telegram bot token + webhook secret,
  session keys, Bearer, OpenAI/Anthropic/GCP/Groq keys → `[REDACTED]`).
  Raw/ and the unredacted archive stayed local only.
- Песочница у каждой беседы своя: в новом чате архива не видно — приложить
  `CHATS_HISTORY.md`/бандл или дать ссылку на папку в репозитории выше.
- User: grigoriy131112@gmail.com / GitHub grigoriy131112-sketch («Гриб»).

## Сайты на заказ (сводка)

- `SITES_AND_ORDERS.md` (в этой папке) — всё про бизнес «ВебФабрика»
  (@vebfabric): первый пост канала, два брифа, типы сайтов, прайс и механика
  Telegram Stars, процесс заказа, 3 способа передачи сайта клиенту, описание
  всех наших сайтов (Deeprealm, «Пожиратель Пустоты», «Волна», «Логос»,
  Grimhollow, FlowKit), технические правила (только статика на GitHub Pages),
  чек-лист перед сдачей, продвижение, навигация по архиву.
- Ключевые факты: 1000 ★ ≈ 1200 ₽ на руки, вывод от 1000 ★, холд 21 день;
  `GITHUB_TOKEN` не может создавать репо и включать Pages (403); серверные
  сайты на Pages не живут — только статика или сборка в `gh-pages`.

## Ограничения

- Telegram-каналы читать не могу: нет аккаунта. Приватный канал по `t.me/+…`
  отдаёт только название/описание/число подписчиков. Для содержимого нужен
  экспорт истории (Telegram Desktop → Export chat history, JSON/HTML без медиа)
  или пересланные посты/скриншоты.
- Канал `RingsRP | info` (`t.me/+YW0q6VZs6pQxMWIy`) — см. ниже.
- Картинки из сообщений: `data:image/...;base64` в
  `/var/openhands/conversations/<id>/events/*.json`. Карта RingsRP —
  `.openhands/memory/assets/ringsrp-map.jpeg`.

## RingsRP | info (RP-проект по «Властелину колец», 18+)

- Полный текст канала — `RINGSRP_INFO.md`: правила, нормы активности (70
  сообщений флуда/нед, 1 РП-пост/нед, рест 7 дней, бронь 5 дней, 3 варна =
  исключение), структура администрации, правила OC (сила ≤ среднего мага,
  Гэндальф-уровень по согласованию, Саурон-уровень запрещён, драконы ниже
  Смауга, новые расы нельзя), ивенты (локальные/неделя, региональные/~2
  недели, глобальные/~месяц), требования к постам (имя в начале, ≥30 строк,
  третье лицо, художественный стиль), анкета OC (11 пунктов), реестр ~130
  ролей по фракциям, альтернативный сюжет 1595 г. Второй эпохи, команда,
  награды, описание карты.
- Занятые роли: Трандуил, Азог Осквернитель.
- Владелец — @Exobase (Саурон), совладелец — @Omega_Gribcha (Барлог), это
  пользователь. Остальные должности вакантны.
- Сюжет: Эрегион жив, Келебримбор и Мирдания живы, Аннатар исчез, Единое
  Кольцо не создано, Эребор у Смауга, Торин в изгнании, Саурон в Мордоре
  (50 тыс. орков), Адар с 10 тыс. уруков на севере, Нуменор существует.

## LEGENDS & NIGHTMARES (Minecraft Bedrock RPG, add-on)

- Alpha 1.8: 27 3D-моделей оружия (generate_models3d.py MODELS/part-DSL,
  Atlas 256, model_for по подстроке), броня рисуется по граням, волосы
  перенесены за голову (были «носом»).
  Alpha 1.7: магия как система — мана (60+4*lvl, +2/с), книга заклинаний
  (Кодекс), свитки учат 334 заклинания SRD, 26 посохов, 35 народов, 14 классов
  по 3 способности, броня на ванильной геометрии armor, тёмные глаза.
  Файлы: tools/js/magic.js + BP/scripts/data.js (генерируется).
  Alpha 1.6: иконки 32×32, свечения, физическая магия, отдача, наплечники.
  Оба манифеста называются одинаково (одна папка в Bedrock невозможна).
  334 свитка заклинаний (все круги), рост NPC по расам, частица тумана,
  87 attachable (оружие/посохи/щиты), 2 набора (BP со скриптами + RP),
  13 таблиц торговли, 6 народов, живые NPC (волосы/зрачки/веки через кости
  hair/eyes/eyelids), осады с выламыванием дерева, частицы (firefly/dust/ash/
  spark), небо (sun/moon_phases). Всё в одном .mcaddon (BP+RP+Scripts).
  контент SRD в tools/srd_full.py (текстовые таблицы `|`), свитки работают.
  Сборка: `python3 tools/make.py`. Attachable-броня НЕ работает (броня
  исчезает) — удалена, не возвращать без проверки.
  Не сделано: туман/биомы, свои звуки, объёмная броня. Pillow иногда
  пропадает — `pip install pillow`. Исходники: `/workspace/project`; в GitHub —
  `grigoriy131112-sketch/deeprealm-site`, ветка `legends-and-nightmares`.
  Детали и команды — `LEGENDS_AND_NIGHTMARES.md` в этой папке.
- Игра пользователя: Bedrock 26.45 (линейка 1.26.x). `minecraft:pushable`
  удалён в 1.26.10, яйца спавна — `minecraft:entity_placer`, схемы проверяются
  по официальным формам `content/forms/` из MicrosoftDocs/minecraft-creator.
