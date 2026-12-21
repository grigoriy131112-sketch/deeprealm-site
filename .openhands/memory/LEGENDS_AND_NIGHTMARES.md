# LEGENDS & NIGHTMARES — рабочие заметки

Minecraft Bedrock RPG add-on для Android. Namespace `ln`, русские названия,
один файл `.mcaddon`.

## Где что лежит

```
/workspace/project/
  ln_addon/BP/          поведение: items/, recipes/, entities/, trading/,
                        loot_tables/entities/, texts/, manifest.json
  ln_addon/RP/          ресурсы: item_texture.json, textures/items|entity,
                        entity/, models/entity, animations/,
                        animation_controllers/, render_controllers/, texts/
  tools/spec.py         данные: 60+ предметов и 86 рецептов
  tools/generate.py     иконки 16×16, предметы, рецепты, языки, pack_icon
  tools/generate_npc.py манифесты, 3 NPC, торговля, лут, геометрия, скины
  tools/gen_docs.py     docs/ITEMS.md, RECIPES.md, TRADES.md
  tools/build.py        валидация + сборка .mcpack/.mcaddon
  docs/                 README_ALPHA_0.4.md, CHANGELOG.md, справочники
  dist/                 готовые файлы + index.html (страница скачивания)
  LEGENDS_AND_NIGHTMARES_PASSPORT.md
```

Пересборка:

```
cd tools && python3 generate.py && python3 generate_npc.py \
  && python3 gen_docs.py && python3 build.py
```

Нужен `pillow` (`pip install pillow`). Сборка ~67 КБ, 164 файла в BP,
80 в RP.

## Состояние Alpha 0.5 (2026-12-21)

Репозиторий: `grigoriy131112-sketch/deeprealm-site`, ветка
`legends-and-nightmares` (создать отдельный репозиторий токен не может, 403).

Сделано и работает (по коду, в игре не проверялось):

- 95 предметов, 112 рецептов, 11 сущностей, 72 сделки в 6 таблицах.
- Экипировка: 6 оружий (damage/durability/enchantable), 3 сета брони
  (wearable slot+protection), 5 трофеев, 11 яиц призыва.
- NPC: trader, guard, guild_master, smith, alchemist, healer.
- Монстры: skeleton_knight, shadow_hunter, mimic. Боссы: lich (220 HP),
  golem (320 HP) с `minecraft:boss`, `on_hurt_by_player` → группа `ln:enraged`.
- Спавн: spawn_rules с `spawn_player_in_village_filter` для NPC,
  brightness/underground для монстров, density_limit для мобилок.
- NPC `ln:trader`, `ln:guard`, `ln:guild_master`: геометрия `geometry.ln_npc`
  (6 кубов, скин-раскладка 64×64), свои анимации (idle/walk/look_at_target),
  контроллер `controller.animation.ln_npc.move`, рендер-контроллер
  `controller.render.ln_npc`.
- Торговля: `minecraft:trade_table` + `trading/ln_*_trades.json` (tiers →
  groups{num_to_select, trades} → wants/gives/max_uses/trader_exp).
- Стражник: `nearest_attackable_target` по семьям monster/zombie/skeleton/
  spider/illager + `melee_attack`; торговец: `panic` + `avoid_mob_type`.
- Яйца спавна: предмет `ln:<npc>_spawn_egg` + компонент
  `minecraft:entity_placer: {"entity": "ln:<npc>"}`.
- Лут: `loot_tables/entities/ln_*.json`.

Не реализовано: диалоги, задания, репутация, поселения, оборона, Horror Mode,
классы/уровни/магия. Автоспавна NPC в деревнях нет — только яйца и `/summon`.

## Технические факты Bedrock (проверено по официальным формам)

Источник истины: репозиторий `MicrosoftDocs/minecraft-creator`, папка
`content/forms/**` (JSON-описания всех компонентов) и
`creator/Reference/Source/VanillaBehaviorPack/` (ванильные примеры).
Raw-ссылки: `https://raw.githubusercontent.com/MicrosoftDocs/minecraft-creator/main/<path>`.

- Версия игры пользователя — **26.45**, то есть линейка 1.26.x (в доках есть
  `minecraft_item_v1_26_0`, заметки про 1.26.0 и 1.26.10).
- `minecraft:pushable` **удалён в 1.26.10** (заменён на
  `pushable_by_block` / `pushable_by_entity`). Не использовать.
- Компонента `minecraft:spawn_egg` в актуальном списке item-компонентов нет:
  яйца делаются через `minecraft:entity_placer` + своя иконка.
- `minecraft:icon` в 1.26.0 по-прежнему `{"texture": "<ключ item_texture>"}`
  (поле `textures` — новее, но `texture` не удалён).
- `minecraft:display_name`: `{"value": "..."}`; `max_stack_size` — число.
- `minecraft:navigation.walk` не имеет `can_path_over_water` (это для полёта).
- `minecraft:trade_table`: поля `table`, `display_name`, `new_screen`,
  `persist_trades`, `convert_trades_economy`.
- Схемы 1.26.0 строже: неизвестные поля в `look_at_player`, `melee_attack`
  и др. приводят к отказу парсинга — проверять по формам.
- **Атлас предметов обязан лежать в `RP/textures/item_texture.json`.**
  В 0.5.0 он оказался в корне RP — все предметы были без иконок («невидимые»).
  В build.py добавлена проверка, чтобы это не повторилось.
- Используемые форматы: item 1.20.50, recipe 1.20.10, entity 1.21.0,
  geometry 1.12.0, animations/controllers 1.10.0, manifest 2,
  `min_engine_version [1,21,0]`.
- UUID: BP `7c1f3a40-6b2e-4c8e-9a51-2f4d0c7b1101` (модуль …1102),
  RP `…1201` (модуль …1202); BP зависит от RP.

## Раздача файла

Песочницы временные, `/mnt/data` из прошлых чатов недоступен. Рабочая схема:

```
cd /workspace/project/dist
nohup python3 -m http.server 12000 --directory /workspace/project/dist &
```

Ссылка: `https://work-1-djskizvradmtozec.prod-runtime.all-hands.dev/<файл>`
(порт 12001 → work-2). Страница `index.html` в `dist/` — витрина со ссылками.

## Что делать в Alpha 0.6+

1. Дождаться отчёта о запуске 0.5 (Content Log + версия игры).
2. Диалоги/задания/репутация/уровни/классы/заклинания без Script API не
   сделать: нужен BP-модуль `script` с `@minecraft/server` и
   `@minecraft/server-ui`. Версия модуля зависит от движка (1.26.x — вероятно
   2.x); проверять только на устройстве пользователя, иначе пакет не
   загрузится. План: отдельный script-пакет рядом с data-пакетом.
3. Фазы боссов: сейчас одна стадия ярости; для нескольких фаз нужны
   компонент-группы + условия по здоровью (через скрипты).
4. Поселения с постройками — структуры (`structures/`) или скриптовая генерация.
