# LEGENDS & NIGHTMARES — RPG add-on для Minecraft Bedrock

RPG-дополнение для Minecraft Bedrock Edition (Android) в одном файле
`.mcaddon`: предметы, экипировка, торговля, NPC-профессии, монстры и боссы.

**Текущая версия: Alpha 0.5** (собрана, в игре не проверялась).

## Скачать

- `dist/Legends_and_Nightmares_RPG_Core_Alpha_0.5.mcaddon` — готовый файл.
- `dist/index.html` — страница со ссылками (если открыть через локальный сервер).
- `dist/README_ALPHA_0.5.md` — установка, чек-лист проверки, технические заметки.

## Что внутри Alpha 0.5

| | |
|---|---|
| Предметы | 95 |
| Рецепты | 112 |
| Оружие | 6 (урон 5–11, прочность 500–2000) |
| Броня | 3 сета × 4 предмета (защита 1–9) |
| NPC | 6 профессий: торговец, стражник, мастер гильдии, кузнец, алхимик, лекарь |
| Торговля | 72 сделки в 6 таблицах, валюта `ln:coin` |
| Монстры | теневой охотник, скелет-рыцарь, мимик |
| Боссы | Древний лич (220 HP), Пепельный голем (320 HP) |
| Спавн | NPC у деревень, монстры в темноте |

## Структура репозитория

```
ln_addon/BP/        поведение: items, recipes, entities, trading,
                    loot_tables, spawn_rules, texts, manifest.json
ln_addon/RP/        ресурсы: item_texture.json, textures, entity, models,
                    animations, animation_controllers, render_controllers
tools/spec.py       данные предметов и рецептов
tools/generate.py   иконки, предметы, рецепты, языки, иконка паков
tools/generate_npc.py  манифесты, NPC, монстры, боссы, торговля, лут, спавн
tools/gen_docs.py   docs/ITEMS.md, RECIPES.md, TRADES.md
tools/build.py      валидация по официальным схемам + сборка .mcaddon
tools/allowed.json  списки компонентов предметов/сущностей/условий спавна
docs/               README, CHANGELOG, справочники
dist/               собранные файлы и страница скачивания
```

## Пересборка

```bash
pip install pillow
cd tools
python3 generate.py && python3 generate_npc.py && python3 gen_docs.py && python3 build.py
```

Сборщик проверяет JSON, имена компонентов (по официальным формам Microsoft),
ссылки на текстуры, модели, анимации, таблицы торговли и лута, UV моделей.
При ошибке сборка не создаётся.

## Статус и планы

Что работает и чего пока нет — в `docs/README_ALPHA_0.5.md`,
история версий — в `docs/CHANGELOG.md`, полный паспорт проекта —
в `LEGENDS_AND_NIGHTMARES_PASSPORT.md`.

Следующие шаги: диалоги и задания (0.6), поселения (0.7), прогрессия
персонажа (0.8), магия (0.9), Horror Mode (1.0).

Ассеты оригинальные, сторонний контент не используется.
