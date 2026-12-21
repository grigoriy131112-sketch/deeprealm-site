"""LEGENDS & NIGHTMARES - Russian display names for every entity.

The eggs and the mobs showed raw ids in game because no entity.<id>.name lines
were written. This module collects the Russian names from every generator table
and rewrites the entity block of ru_RU.lang.
"""
import os
import re

import bestiary
import generate_npc
import srd
import srd_full

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RP = os.path.join(ROOT, "ln_addon", "RP")
LANG = os.path.join(RP, "texts", "ru_RU.lang")

MOB_RU = {
    "skeleton_knight": "рыцарь-скелет", "shadow_hunter": "теневой охотник",
    "mimic": "мимик", "vampire": "вампир", "werewolf": "оборотень",
    "wraith": "призрак", "minotaur": "минотавр", "demon": "демон", "fey": "фея",
    "lich": "лич", "golem": "голем", "demon_lord": "владыка демонов",
    "wyrm": "древний вирм", "griffin": "грифон", "basilisk": "василиск",
    "manticore": "мантикора", "wyvern_srd": "виверна", "ghast_srd": "гаст",
    "iron_golem_srd": "железный голем", "minotaur_srd": "минотавр-бестия",
    "skeleton_knight": "рыцарь-скелет",
}


def names():
    out = {}
    for eid, ru, en, hp, dmg, spd, kind, pal, xp, spawn, box in srd.CREATURES:
        out[eid] = ru
    for row in srd_full.MONSTERS:
        out[row[0]] = row[1]
    for npc in generate_npc.NPCS:
        out[npc[0]] = npc[4]
    for mob in generate_npc.MOBS:
        eid = mob[0]
        out[eid] = MOB_RU.get(eid, eid.replace("_", " "))
    for eid, ru in getattr(bestiary, "NAMES", {}).items():
        out[eid] = ru
    return out


def write():
    path = LANG
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w", encoding="utf-8").close()
    with open(path, encoding="utf-8") as f:
        lines = [l for l in f.read().splitlines() if not l.startswith("entity.ln:")]
    have = set()
    for line in lines:
        if line.startswith("item.ln:") and line.endswith("_spawn_egg=Яйцо призыва: "):
            have.add(line)
    for eid, ru in sorted(names().items()):
        lines.append(f"entity.ln:{eid}.name={ru}")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"lang: {len(names())} entity names")


if __name__ == "__main__":
    write()
