"""LEGENDS & NIGHTMARES - generate markdown reference docs from the sources."""
import json
import os

from spec import ITEMS, RECIPES, SPAWN_EGGS, NS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BP = os.path.join(ROOT, "ln_addon", "BP")
DOCS = os.path.join(ROOT, "docs")
V = "minecraft:"


def main():
    os.makedirs(DOCS, exist_ok=True)
    recipe_by_item = {}
    for rec in RECIPES:
        target = rec[4] if len(rec) > 4 else f"{NS}:{rec[0]}"
        recipe_by_item.setdefault(target, []).append(rec)

    lines = ["# Предметы LEGENDS & NIGHTMARES (Alpha 0.5)", "",
             f"Всего предметов: **{len(ITEMS) + len(SPAWN_EGGS)}** "
             f"(60 из Alpha 0.3 + монета + 23 предмета экипировки и трофеев "
             f"+ 11 яиц призыва).", "",
             "| ID | Название | Как получить |", "|---|---|---|"]
    for iid, ru, en, shape, palette in ITEMS:
        full = f"{NS}:{iid}"
        recs = recipe_by_item.get(full, [])
        how = "; ".join(
            ("торговля" if not recs else
             ("рецепт бесформенный" if r[1] == "shapeless" else "рецепт по форме"))
            for r in recs) or "торговля / дроп"
        lines.append(f"| `{full}` | {ru} | {how} |")
    for iid, ru, en, colors in SPAWN_EGGS:
        lines.append(f"| `{NS}:{iid}` | {ru} | рецепт бесформенный |")
    with open(os.path.join(DOCS, "ITEMS.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    def name(ref):
        return ref.split(":")[1] if ":" in ref else ref

    lines = ["# Рецепты LEGENDS & NIGHTMARES (Alpha 0.5)", "",
             f"Всего рецептов: **{len(RECIPES)}**. Все рецепты доступны на верстаке.",
             ""]
    for rec in RECIPES:
        name_, kind, payload, count = rec[0], rec[1], rec[2], rec[3]
        result = rec[4] if len(rec) > 4 else f"{NS}:{name_}"
        lines.append(f"### {name(result)} → {count} шт.")
        if kind == "shapeless":
            lines.append("Бесформенный: " + " + ".join(name(i) for i in payload))
        else:
            pattern, key = payload
            lines.append("```")
            for row in pattern:
                lines.append(" ".join(key[c].replace("minecraft:", "").replace("ln:", "")
                                      if c != " " else "." for c in row))
            lines.append("```")
        lines.append("")
    with open(os.path.join(DOCS, "RECIPES.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    lines = ["# Торговля LEGENDS & NIGHTMARES (Alpha 0.5)", "",
             "Цена указана в монетах (`ln:coin`). 1 золотой слиток = 8 монет.", ""]
    for fname, title in (("ln_trader_trades.json", "Странствующий торговец"),
                         ("ln_guard_trades.json", "Стражник"),
                         ("ln_guild_master_trades.json", "Мастер гильдии"),
                         ("ln_smith_trades.json", "Кузнец"),
                         ("ln_alchemist_trades.json", "Алхимик"),
                         ("ln_healer_trades.json", "Лекарь")):
        with open(os.path.join(BP, "trading", fname), encoding="utf-8") as f:
            data = json.load(f)
        lines += [f"## {title}", "", "| Даёт игрок | Получает игрок | Лимит |", "|---|---|---|"]
        for tier in data["tiers"]:
            for group in tier["groups"]:
                for t in group["trades"]:
                    wants = ", ".join(f"{e['quantity']}× {name(e['item'])}" for e in t["wants"])
                    gives = ", ".join(f"{e['quantity']}× {name(e['item'])}" for e in t["gives"])
                    lines.append(f"| {wants} | {gives} | {t['max_uses']} |")
        lines.append("")
    with open(os.path.join(DOCS, "TRADES.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print("docs: ITEMS.md, RECIPES.md, TRADES.md")


if __name__ == "__main__":
    main()
