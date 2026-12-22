"""LEGENDS & NIGHTMARES - Alpha 0.5: NPC, monsters, bosses, trading, loot, spawn rules."""
import json
import os
import random

from PIL import Image, ImageDraw

from spec import NS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BP = os.path.join(ROOT, "ln_addon", "BP")
RP = os.path.join(ROOT, "ln_addon", "RP")

VERSION = [1, 8, 0]
BP_UUID = "7c1f3a40-6b2e-4c8e-9a51-2f4d0c7b1101"
BP_MODULE = "7c1f3a40-6b2e-4c8e-9a51-2f4d0c7b1102"
RP_UUID = "7c1f3a40-6b2e-4c8e-9a51-2f4d0c7b1201"
RP_MODULE = "7c1f3a40-6b2e-4c8e-9a51-2f4d0c7b1202"


def w(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def hx(c):
    if isinstance(c, tuple):
        return c
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def shade(col, k):
    r, g, b, a = hx(col)
    return (max(0, min(255, int(r * k))), max(0, min(255, int(g * k))),
            max(0, min(255, int(b * k))), a)


# --- manifests --------------------------------------------------------------
def manifests():
    w(os.path.join(BP, "manifest.json"), {
        "format_version": 2,
        "header": {
            "name": "LEGENDS & NIGHTMARES",
            "description": "Alpha 1.5: один мод — 334 заклинания, 341 существо, анимации всех",
            "uuid": BP_UUID,
            "version": VERSION,
            "min_engine_version": [1, 21, 0],
        },
        "modules": [{"type": "data", "uuid": BP_MODULE, "version": VERSION}],
        "dependencies": [{"uuid": RP_UUID, "version": VERSION}],
        "metadata": {
            "authors": ["LEGENDS & NIGHTMARES"],
            "license": "Original assets, no third-party content",
        },
    })
    w(os.path.join(RP, "manifest.json"), {
        "format_version": 2,
        "header": {
            "name": "LEGENDS & NIGHTMARES",
            "description": "Alpha 1.5: иконки, модели и анимации всего бестиария",
            "uuid": RP_UUID,
            "version": VERSION,
            "min_engine_version": [1, 21, 0],
        },
        "modules": [{"type": "resources", "uuid": RP_MODULE, "version": VERSION}],
        "metadata": {
            "authors": ["LEGENDS & NIGHTMARES"],
            "license": "Original assets, no third-party content",
        },
    })


# --- entity building blocks -------------------------------------------------
def base(health, speed, loot, families, extra=None):
    comps = {
        "minecraft:type_family": {"family": families},
        "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0},
        "minecraft:health": {"value": health, "max": health},
        "minecraft:conditional_bandwidth_optimization": {},
        "minecraft:collision_box": {"width": 0.6, "height": 1.95},
        "minecraft:movement": {"value": speed},
        "minecraft:navigation.walk": {"avoid_water": True, "avoid_damage_blocks": True},
        "minecraft:movement.basic": {},
        "minecraft:jump.static": {},
        "minecraft:can_climb": {},
        "minecraft:physics": {},
        "minecraft:persistent": {},
        "minecraft:nameable": {},
        "minecraft:loot": {"table": loot},
        "minecraft:behavior.float": {"priority": 0},
    }
    if extra:
        comps.update(extra)
    return comps


NPC_SCALE = {
    "dwarf_smith": 0.86, "dwarf_guard": 0.88, "goblin_trader": 0.78,
    "goblin_guard": 0.8, "elf_trader": 1.04, "elf_guard": 1.05,
    "drow_trader": 1.03, "drow_guard": 1.04, "orc_trader": 1.1,
    "orc_guard": 1.12, "captain": 1.05,
}


def npc_entity(eid, health, speed, trade_file, trade_name, stroll=True, avoid=True):
    extra = {
        "minecraft:scale": {"value": NPC_SCALE.get(eid, 1.0)},
        "minecraft:trade_table": {"table": trade_file, "display_name": trade_name},
        "minecraft:behavior.look_at_player": {
            "priority": 5, "look_distance": 8, "probability": 0.06},
        "minecraft:behavior.random_look_around": {"priority": 7},
    }
    if stroll:
        extra["minecraft:behavior.random_stroll"] = {"priority": 6, "speed_multiplier": 0.6}
    if avoid:
        extra["minecraft:behavior.panic"] = {"priority": 1, "speed_multiplier": 1.3}
        extra["minecraft:behavior.avoid_mob_type"] = {
            "priority": 1,
            "entity_types": [
                {"filters": {"any_of": [
                    {"test": "is_family", "subject": "other", "value": "monster"},
                    {"test": "is_family", "subject": "other", "value": "zombie"},
                ]}, "max_dist": 6, "walk_speed_multiplier": 1.2,
                    "sprint_speed_multiplier": 1.6},
            ],
        }
    return {
        "format_version": "1.21.0",
        "minecraft:entity": {
            "description": {
                "identifier": f"{NS}:{eid}",
                "is_spawnable": True,
                "is_summonable": True,
                "is_experimental": False,
            },
            "components": base(health, speed, f"loot_tables/entities/ln_{eid}.json",
                               ["ln_npc", f"ln_{eid}", "mob"], extra),
            "events": {},
        },
    }


def hostile_entity(eid, health, speed, damage, loot, attack_range=16, families=None,
                   extra=None, box=(0.6, 1.95), keep=False):
    fam = families or ["ln_monster", f"ln_{eid}", "monster", "mob"]
    comps_extra = {
        "minecraft:attack": {"damage": damage},
        "minecraft:behavior.nearest_attackable_target": {
            "priority": 1,
            "must_see": True,
            "reselect_targets": True,
            "within_radius": attack_range,
            "entity_types": [
                {"filters": {"any_of": [
                    {"test": "is_family", "subject": "other", "value": "player"},
                    {"test": "is_family", "subject": "other", "value": "ln_npc"},
                    {"test": "is_family", "subject": "other", "value": "villager"},
                ]}, "max_dist": attack_range},
            ],
        },
        "minecraft:behavior.melee_attack": {
            "priority": 2, "speed_multiplier": 1.0, "track_target": True},
        "minecraft:behavior.hurt_by_target": {"priority": 3},
        "minecraft:behavior.look_at_player": {
            "priority": 6, "look_distance": 12, "probability": 0.05},
        "minecraft:behavior.random_stroll": {"priority": 7, "speed_multiplier": 0.8},
        "minecraft:behavior.random_look_around": {"priority": 8},
        "minecraft:conditional_bandwidth_optimization": {},
        "minecraft:collision_box": {"width": box[0], "height": box[1]},
    }
    if keep:
        comps_extra["minecraft:persistent"] = {}
    if extra:
        comps_extra.update(extra)
    return {
        "format_version": "1.21.0",
        "minecraft:entity": {
            "description": {
                "identifier": f"{NS}:{eid}",
                "is_spawnable": True,
                "is_summonable": True,
                "is_experimental": False,
            },
            "components": base(health, speed, loot, fam, comps_extra),
            "events": {},
        },
    }


BOSS_ANIMS = {
    "roar": "animation.ln_boss.roar",
}


def boss_entity(eid, health, speed, damage, loot, name, box, enraged_damage,
                enraged_speed, exp=100):
    data = hostile_entity(
        eid, health, speed, damage, loot,
        attack_range=24,
        families=["ln_boss", f"ln_{eid}", "monster", "mob"],
        box=box,
        keep=True,
        extra={
            "minecraft:boss": {"name": name, "hud_range": 55, "should_darken_sky": False},
            "minecraft:knockback_resistance": {"value": 0.9, "max": 1.0},
            "minecraft:fire_immune": {},
            "minecraft:experience_reward": {
                "on_death": "query.last_hit_by_player ? %d : 0" % exp},
            "minecraft:on_hurt_by_player": {"event": "ln:enrage"},
            "minecraft:movement": {"value": speed},
        })
    data["minecraft:entity"]["component_groups"] = {
        "ln:enraged": {
            "minecraft:attack": {"damage": enraged_damage},
            "minecraft:movement": {"value": enraged_speed},
        },
        "ln:phase2": {
            "minecraft:attack": {"damage": damage + 3},
            "minecraft:movement": {"value": round(speed + 0.02, 3)},
        },
        "ln:phase3": {
            "minecraft:attack": {"damage": damage + 6},
            "minecraft:movement": {"value": round(speed + 0.04, 3)},
            "minecraft:knockback_resistance": {"value": 1.0, "max": 1.0},
        },
    }
    data["minecraft:entity"]["events"] = {
        "ln:enrage": {"add": {"component_groups": ["ln:enraged"]}},
        "ln:phase2": {"add": {"component_groups": ["ln:phase2"]}},
        "ln:phase3": {"add": {"component_groups": ["ln:phase3"]}},
    }
    return data


NPCS = [
    ("trader", 20, 0.25, "trading/ln_trader_trades.json", "Торговец", True, True),
    ("guard", 40, 0.30, "trading/ln_guard_trades.json", "Стражник", True, False),
    ("guild_master", 30, 0.22, "trading/ln_guild_master_trades.json", "Гильдия", False, False),
    ("smith", 30, 0.24, "trading/ln_smith_trades.json", "Кузнец", True, True),
    ("alchemist", 24, 0.24, "trading/ln_alchemist_trades.json", "Алхимик", True, True),
    ("healer", 24, 0.24, "trading/ln_healer_trades.json", "Лекарь", True, True),
    ("builder", 28, 0.24, "trading/ln_builder_trades.json", "Строитель", True, True),
    ("captain", 55, 0.30, "trading/ln_captain_trades.json", "Капитан", True, False),
    ("elf_trader", 26, 0.26, "trading/ln_elf_trades.json", "Эльф-торговец", True, True),
    ("elf_guard", 50, 0.32, "trading/ln_elf_trades.json", "Эльфийский страж", False, False),
    ("dwarf_smith", 34, 0.24, "trading/ln_dwarf_trades.json", "Гном-кузнец", True, True),
    ("dwarf_guard", 52, 0.26, "trading/ln_dwarf_trades.json", "Гном-страж", False, False),
    ("orc_trader", 34, 0.28, "trading/ln_orc_trades.json", "Орк-торговец", True, True),
    ("orc_guard", 60, 0.34, "trading/ln_orc_trades.json", "Орк-страж", False, False),
    ("goblin_trader", 20, 0.32, "trading/ln_goblin_trades.json", "Гоблин-торговец", True, True),
    ("goblin_guard", 28, 0.34, "trading/ln_goblin_trades.json", "Гоблин-страж", False, False),
    ("drow_trader", 32, 0.30, "trading/ln_drow_trades.json", "Дроу-торговец", True, True),
    ("drow_guard", 58, 0.34, "trading/ln_drow_trades.json", "Дроу-страж", False, False),
]

MOBS = [
    ("skeleton_knight", 45, 0.30, 6, 12, (0.6, 1.95), False),
    ("shadow_hunter", 30, 0.38, 4, 16, (0.6, 1.9), False),
    ("mimic", 55, 0.22, 8, 5, (0.9, 1.0), False),
    ("vampire", 55, 0.34, 6, 16, (0.6, 1.95), False),
    ("werewolf", 65, 0.42, 7, 18, (0.7, 1.95), False),
    ("wraith", 40, 0.30, 5, 14, (0.6, 1.9), False),
    ("minotaur", 95, 0.28, 10, 18, (0.9, 2.3), False),
    ("demon", 85, 0.30, 9, 18, (0.7, 2.1), False),
    ("fey", 25, 0.40, 3, 12, (0.5, 1.4), False),
]

BOSSES = [
    ("lich", 220, 0.28, 10, "Древний лич", (0.7, 2.1), 15, 0.34, 150),
    ("golem", 320, 0.22, 12, "Пепельный голем", (1.4, 2.6), 18, 0.26, 250),
    ("demon_lord", 400, 0.26, 14, "Владыка Бездны", (1.0, 2.4), 20, 0.30, 300),
]


def entities():
    for eid, hp, spd, table, name, stroll, avoid in NPCS:
        w(os.path.join(BP, "entities", f"{eid}.json"),
          npc_entity(eid, hp, spd, table, name, stroll, avoid))
    for eid, hp, spd, dmg, radius, box, keep in MOBS:
        w(os.path.join(BP, "entities", f"{eid}.json"),
          hostile_entity(eid, hp, spd, dmg,
                         f"loot_tables/entities/ln_{eid}.json",
                         attack_range=radius, box=box, keep=keep))
    for eid, hp, spd, dmg, name, box, edmg, espd, exp in BOSSES:
        w(os.path.join(BP, "entities", f"{eid}.json"),
          boss_entity(eid, hp, spd, dmg, f"loot_tables/entities/ln_{eid}.json",
                      name, box, edmg, espd, exp))


# --- trades -----------------------------------------------------------------
def ref(name):
    return name if ":" in name else f"{NS}:{name}"


def trade(wants, gives, max_uses=12, exp=1):
    return {
        "wants": [{"item": ref(i), "quantity": q} for i, q in wants],
        "gives": [{"item": ref(i), "quantity": q} for i, q in gives],
        "max_uses": max_uses,
        "trader_exp": exp,
    }


TRADES = {
    "ln_trader_trades.json": [
        {"groups": [{"num_to_select": 4, "trades": [
            trade([("coin", 2)], [("arcane_dust", 1)], 16, 1),
            trade([("coin", 3)], [("alchemical_reagent", 1)], 16, 1),
            trade([("coin", 4)], [("monster_bone", 2)], 16, 1),
            trade([("coin", 5)], [("silver_ingot", 1)], 12, 2),
            trade([("coin", 6)], [("moonstone", 1)], 12, 2),
            trade([("coin", 8)], [("griffin_feather", 1)], 8, 3),
        ]}]},
        {"groups": [{"num_to_select": 3, "trades": [
            trade([("coin", 10)], [("mithril_ingot", 1)], 8, 4),
            trade([("coin", 12)], [("frost_crystal", 1)], 8, 4),
            trade([("coin", 14)], [("ember_essence", 2)], 8, 4),
            trade([("coin", 16)], [("arcane_crystal", 1)], 6, 5),
            trade([("coin", 20)], [("dragon_scale", 1)], 4, 6),
        ]}]},
        {"groups": [{"num_to_select": 3, "trades": [
            trade([("monster_bone", 4)], [("coin", 1)], 24, 1),
            trade([("alchemical_reagent", 2)], [("coin", 1)], 24, 1),
            trade([("arcane_dust", 2)], [("coin", 1)], 24, 1),
            trade([("wyrm_hide", 1)], [("coin", 3)], 12, 2),
            trade([("vampire_dust", 2)], [("coin", 3)], 12, 2),
            trade([("shadow_fragment", 1)], [("coin", 8)], 8, 3),
        ]}]},
    ],
    "ln_guard_trades.json": [
        {"groups": [{"num_to_select": 3, "trades": [
            trade([("coin", 6)], [("iron_fittings", 2)], 16, 2),
            trade([("coin", 8)], [("ranger_trap_parts", 1)], 12, 2),
            trade([("coin", 10)], [("guard_shield_core", 1)], 8, 3),
            trade([("coin", 12)], [("defense_parts", 1)], 8, 3),
            trade([("coin", 14)], [("barricade_kit", 1)], 6, 4),
            trade([("coin", 16)], [("watchtower_lantern", 1)], 6, 4),
        ]}]},
        {"groups": [{"num_to_select": 2, "trades": [
            trade([("monster_bone", 2)], [("coin", 1)], 24, 1),
            trade([("giant_fang", 1)], [("coin", 4)], 12, 2),
            trade([("demon_ichor", 1)], [("coin", 6)], 8, 3),
            trade([("knight_bone", 1)], [("coin", 6)], 8, 3),
        ]}]},
    ],
    "ln_guild_master_trades.json": [
        {"groups": [{"num_to_select": 4, "trades": [
            trade([("coin", 15)], [("guild_contract", 1)], 8, 4),
            trade([("coin", 20)], [("bounty_poster", 1)], 8, 4),
            trade([("coin", 25)], [("dungeon_map", 1)], 6, 5),
            trade([("coin", 30)], [("guild_rank_badge", 1)], 4, 6),
            trade([("coin", 40)], [("settlement_charter", 1)], 4, 8),
            trade([("coin", 50)], [("village_permit", 1)], 3, 10),
            trade([("coin", 60)], [("guild_trophy", 1)], 2, 12),
        ]}]},
        {"groups": [{"num_to_select": 2, "trades": [
            trade([("ancient_coin", 1)], [("coin", 20)], 24, 4),
            trade([("rune_shard", 2)], [("coin", 6)], 24, 2),
            trade([("dragon_scale", 1)], [("coin", 12)], 12, 3),
            trade([("lich_crown", 1)], [("coin", 60)], 4, 10),
            trade([("golem_core", 1)], [("coin", 45)], 4, 8),
            trade([("mimic_tooth", 2)], [("coin", 10)], 12, 3),
            trade([("vampire_fang", 1)], [("coin", 8)], 12, 3),
            trade([("werewolf_pelt", 1)], [("coin", 6)], 12, 2),
            trade([("wraith_veil", 1)], [("coin", 10)], 10, 3),
            trade([("minotaur_horn", 1)], [("coin", 12)], 8, 4),
            trade([("demon_horn", 1)], [("coin", 14)], 8, 4),
            trade([("basilisk_eye", 1)], [("coin", 16)], 6, 5),
            trade([("griffin_talon", 1)], [("coin", 7)], 12, 2),
            trade([("wyrm_heart", 1)], [("coin", 30)], 4, 6),
        ]}]},
    ],
    "ln_smith_trades.json": [
        {"groups": [{"num_to_select": 4, "trades": [
            trade([("coin", 35)], [("scout_helmet", 1)], 6, 3),
            trade([("coin", 45)], [("scout_chest", 1)], 6, 3),
            trade([("coin", 40)], [("scout_legs", 1)], 6, 3),
            trade([("coin", 30)], [("scout_boots", 1)], 6, 3),
            trade([("coin", 55)], [("mithril_sword", 1)], 4, 5),
            trade([("coin", 70)], [("war_hammer", 1)], 3, 6),
        ]}]},
        {"groups": [{"num_to_select": 3, "trades": [
            trade([("coin", 110)], [("ebony_sword", 1)], 3, 8),
            trade([("coin", 150)], [("adamantine_helmet", 1)], 2, 10),
            trade([("coin", 220)], [("adamantine_chest", 1)], 2, 12),
            trade([("coin", 190)], [("adamantine_legs", 1)], 2, 11),
            trade([("coin", 140)], [("adamantine_boots", 1)], 2, 9),
        ]}]},
        {"groups": [{"num_to_select": 3, "trades": [
            trade([("minecraft:iron_ingot", 4)], [("coin", 1)], 32, 1),
            trade([("mithril_ingot", 1)], [("coin", 12)], 16, 2),
            trade([("adamantine_ingot", 1)], [("coin", 25)], 8, 4),
            trade([("golem_core", 1)], [("coin", 45)], 4, 6),
        ]}]},
    ],
    "ln_alchemist_trades.json": [
        {"groups": [{"num_to_select": 4, "trades": [
            trade([("coin", 3)], [("alchemical_reagent", 2)], 24, 1),
            trade([("coin", 4)], [("arcane_dust", 2)], 24, 1),
            trade([("coin", 8)], [("moonstone", 1)], 12, 2),
            trade([("coin", 12)], [("holy_essence", 1)], 10, 3),
            trade([("coin", 14)], [("frost_crystal", 1)], 8, 3),
            trade([("coin", 18)], [("arcane_crystal", 1)], 6, 4),
        ]}]},
        {"groups": [{"num_to_select": 2, "trades": [
            trade([("mimic_tooth", 1)], [("coin", 5)], 12, 2),
            trade([("vampire_dust", 2)], [("coin", 3)], 16, 1),
            trade([("shadow_fragment", 1)], [("coin", 8)], 8, 3),
            trade([("giant_fang", 1)], [("coin", 4)], 12, 2),
        ]}]},
    ],
    "ln_healer_trades.json": [
        {"groups": [{"num_to_select": 3, "trades": [
            trade([("coin", 10)], [("holy_essence", 1)], 12, 2),
            trade([("coin", 20)], [("healers_satchel", 1)], 6, 3),
            trade([("coin", 15)], [("alchemical_reagent", 4)], 12, 2),
            trade([("coin", 25)], [("moonstone", 2)], 8, 3),
        ]}]},
        {"groups": [{"num_to_select": 2, "trades": [
            trade([("monster_bone", 2)], [("coin", 1)], 24, 1),
            trade([("knight_bone", 1)], [("coin", 6)], 8, 3),
            trade([("wyrm_hide", 1)], [("coin", 3)], 12, 2),
        ]}]},
    ],
    "ln_builder_trades.json": [
        {"groups": [{"num_to_select": 3, "trades": [
            trade([("coin", 6)], [("reinforced_plank", 4)], 16, 2),
            trade([("coin", 8)], [("stone_brick_bundle", 4)], 16, 2),
            trade([("coin", 10)], [("wooden_gate_parts", 1)], 8, 3),
            trade([("coin", 12)], [("stone_foundation", 2)], 8, 3),
            trade([("coin", 18)], [("watchtower_lantern", 1)], 6, 4),
        ]}]},
        {"groups": [{"num_to_select": 2, "trades": [
            trade([("monster_bone", 3)], [("coin", 1)], 24, 1),
            trade([("reinforced_plank", 2)], [("coin", 1)], 24, 1),
            trade([("stone_brick_bundle", 2)], [("coin", 1)], 24, 1),
        ]}]},
    ],
    "ln_captain_trades.json": [
        {"groups": [{"num_to_select": 3, "trades": [
            trade([("coin", 12)], [("guard_insignia", 1)], 12, 3),
            trade([("coin", 18)], [("guard_shield_core", 1)], 8, 4),
            trade([("coin", 24)], [("barricade_kit", 1)], 6, 4),
            trade([("coin", 30)], [("defense_parts", 1)], 6, 5),
            trade([("coin", 40)], [("banner_cloth", 2)], 6, 5),
        ]}]},
        {"groups": [{"num_to_select": 2, "trades": [
            trade([("vampire_fang", 1)], [("coin", 8)], 12, 3),
            trade([("knight_bone", 1)], [("coin", 6)], 12, 3),
            trade([("demon_ichor", 1)], [("coin", 6)], 8, 3),
            trade([("coin", 60)], [("warden_badge", 1)], 2, 8),
        ]}]},
    ],
    "ln_elf_trades.json": [
        {"groups": [{"num_to_select": 3, "trades": [
            trade([("coin", 8)], [("enchanted_wood", 4)], 16, 2),
            trade([("coin", 10)], [("moonstone", 2)], 12, 2),
            trade([("coin", 14)], [("griffin_feather", 2)], 10, 3),
            trade([("coin", 22)], [("scout_helmet", 1)], 6, 4),
            trade([("coin", 26)], [("scout_chest", 1)], 6, 4),
        ]}]},
        {"groups": [{"num_to_select": 2, "trades": [
            trade([("alchemical_reagent", 4)], [("coin", 1)], 24, 1),
            trade([("griffin_talon", 1)], [("coin", 7)], 12, 2),
            trade([("moonstone", 1)], [("coin", 5)], 16, 2),
        ]}]},
    ],
    "ln_dwarf_trades.json": [
        {"groups": [{"num_to_select": 3, "trades": [
            trade([("coin", 5)], [("iron_fittings", 4)], 20, 1),
            trade([("coin", 12)], [("mithril_ingot", 1)], 10, 3),
            trade([("coin", 20)], [("adamantine_ingot", 1)], 6, 5),
            trade([("coin", 30)], [("war_hammer", 1)], 4, 5),
            trade([("coin", 40)], [("adamantine_helmet", 1)], 3, 6),
        ]}]},
        {"groups": [{"num_to_select": 2, "trades": [
            trade([("minecraft:iron_ingot", 2)], [("coin", 1)], 32, 1),
            trade([("mithril_ingot", 1)], [("coin", 12)], 12, 3),
            trade([("adamantine_ingot", 1)], [("coin", 24)], 8, 5),
        ]}]},
    ],
    "ln_orc_trades.json": [
        {"groups": [{"num_to_select": 3, "trades": [
            trade([("coin", 6)], [("monster_bone", 4)], 20, 1),
            trade([("coin", 10)], [("giant_fang", 1)], 12, 2),
            trade([("coin", 16)], [("belt_giant_strength", 1)], 6, 4),
            trade([("coin", 24)], [("greataxe_plus1", 1)], 4, 5),
            trade([("coin", 34)], [("ebony_sword", 1)], 4, 6),
        ]}]},
        {"groups": [{"num_to_select": 2, "trades": [
            trade([("monster_bone", 4)], [("coin", 1)], 24, 1),
            trade([("knight_bone", 1)], [("coin", 6)], 12, 3),
            trade([("minotaur_horn", 1)], [("coin", 12)], 8, 4),
        ]}]},
    ],
    "ln_goblin_trades.json": [
        {"groups": [{"num_to_select": 3, "trades": [
            trade([("coin", 3)], [("alchemical_reagent", 2)], 24, 1),
            trade([("coin", 5)], [("rune_shard", 1)], 16, 2),
            trade([("coin", 9)], [("arcane_dust", 3)], 16, 2),
            trade([("coin", 15)], [("dagger_plus1", 1)], 6, 4),
            trade([("coin", 25)], [("bag_tricks", 1)], 3, 5),
        ]}]},
        {"groups": [{"num_to_select": 2, "trades": [
            trade([("arcane_crystal", 1)], [("coin", 8)], 12, 3),
            trade([("mimic_tooth", 1)], [("coin", 5)], 12, 2),
            trade([("rune_shard", 2)], [("coin", 6)], 16, 2),
        ]}]},
    ],
    "ln_drow_trades.json": [
        {"groups": [{"num_to_select": 3, "trades": [
            trade([("coin", 9)], [("shadow_essence", 2)], 16, 2),
            trade([("coin", 14)], [("shadow_fragment", 1)], 12, 3),
            trade([("coin", 22)], [("arcane_robe", 1)], 6, 4),
            trade([("coin", 30)], [("frost_brand", 1)], 4, 6),
            trade([("coin", 40)], [("cloak_invisibility", 1)], 3, 7),
        ]}]},
        {"groups": [{"num_to_select": 2, "trades": [
            trade([("vampire_fang", 1)], [("coin", 8)], 12, 3),
            trade([("shadow_fragment", 1)], [("coin", 7)], 12, 3),
            trade([("wraith_veil", 1)], [("coin", 10)], 8, 4),
        ]}]},
    ],
}


def trades():
    for fname, tiers in TRADES.items():
        w(os.path.join(BP, "trading", fname), {"tiers": tiers})


# --- loot -------------------------------------------------------------------
def loot():
    def item(name, lo, hi, weight=1):
        return {"type": "item", "name": f"{NS}:{name}", "weight": weight,
                "functions": [{"function": "set_count", "count": {"min": lo, "max": hi}}]}

    def chance(name, weight, empty=7):
        return [{"type": "item", "name": f"{NS}:{name}", "weight": weight},
                {"type": "empty", "weight": empty}]

    tables = {
        "ln_trader": [[item("coin", 1, 3)], chance("merchant_badge", 2)],
        "ln_guard": [[item("coin", 1, 2)], chance("guard_insignia", 3),
                     chance("iron_fittings", 4, 6)],
        "ln_guild_master": [[item("coin", 2, 5)], chance("guild_seal", 3),
                            chance("guild_archive_page", 2)],
        "ln_smith": [[item("coin", 1, 3)], chance("iron_fittings", 3)],
        "ln_alchemist": [[item("coin", 1, 3)], chance("alchemical_reagent", 3)],
        "ln_healer": [[item("coin", 1, 3)], chance("healers_satchel", 2)],
        "ln_builder": [[item("coin", 1, 3)], chance("reinforced_plank", 4),
                       chance("stone_brick_bundle", 3)],
        "ln_captain": [[item("coin", 2, 5)], chance("guard_insignia", 4),
                       chance("coin", 2, 3)],
        "ln_elf_trader": [[item("coin", 1, 3)], chance("moonstone", 3)],
        "ln_elf_guard": [[item("coin", 1, 3)], chance("griffin_feather", 3)],
        "ln_dwarf_smith": [[item("coin", 1, 3)], chance("iron_fittings", 4)],
        "ln_dwarf_guard": [[item("coin", 1, 3)], chance("iron_fittings", 4)],
        "ln_orc_trader": [[item("coin", 1, 3)], chance("monster_bone", 4)],
        "ln_orc_guard": [[item("coin", 1, 3)], chance("giant_fang", 3)],
        "ln_goblin_trader": [[item("coin", 1, 2)], chance("alchemical_reagent", 4)],
        "ln_goblin_guard": [[item("coin", 1, 2)], chance("rune_shard", 2)],
        "ln_drow_trader": [[item("coin", 1, 3)], chance("shadow_fragment", 3)],
        "ln_drow_guard": [[item("coin", 1, 3)], chance("shadow_essence", 2)],
        "ln_skeleton_knight": [[item("knight_bone", 1, 2)], [item("coin", 1, 3)],
                               chance("iron_fittings", 4, 6)],
        "ln_shadow_hunter": [[item("shadow_fragment", 1, 1)], [item("coin", 1, 2)]],
        "ln_mimic": [[item("mimic_tooth", 1, 2)], [item("coin", 2, 5)],
                     chance("ancient_coin", 1, 9)],
        "ln_lich": [[item("lich_crown", 1, 1)], [item("coin", 10, 20)],
                    [item("arcane_crystal", 1, 2)]],
        "ln_golem": [[item("golem_core", 1, 1)], [item("coin", 8, 15)],
                     [item("ember_essence", 1, 3)]],
        "ln_vampire": [[item("vampire_fang", 1, 1)], [item("coin", 1, 3)],
                       chance("vampire_dust", 3)],
        "ln_werewolf": [[item("werewolf_pelt", 1, 1)], [item("coin", 1, 2)]],
        "ln_wraith": [[item("wraith_veil", 1, 1)], [item("coin", 1, 3)]],
        "ln_minotaur": [[item("minotaur_horn", 1, 1)], [item("coin", 2, 4)],
                        chance("monster_bone", 4)],
        "ln_demon": [[item("demon_horn", 1, 2)], [item("demon_ichor", 1, 2)],
                     [item("coin", 2, 5)]],
        "ln_fey": [[item("moonstone", 1, 2)], chance("arcane_dust", 5)],
        "ln_demon_lord": [[item("demon_horn", 2, 4)], [item("demon_ichor", 2, 4)],
                          [item("coin", 20, 40)]],
    }
    for name, pools in tables.items():
        w(os.path.join(BP, "loot_tables", "entities", f"{name}.json"),
          {"pools": [{"rolls": 1, "entries": entries} for entries in pools]})


# --- spawn rules ------------------------------------------------------------
def spawn_rules():
    def rules(eid, conditions, population="monster"):
        w(os.path.join(BP, "spawn_rules", f"{eid}.json"), {
            "format_version": "1.8.0",
            "minecraft:spawn_rules": {
                "description": {"identifier": f"{NS}:{eid}",
                                "population_control": population},
                "conditions": conditions,
            },
        })

    overworld = {"test": "has_biome_tag", "operator": "==", "value": "overworld"}

    def dark_surface(weight, cap=3):
        return {
            "minecraft:spawns_on_surface": {},
            "minecraft:brightness_filter": {"min": 0, "max": 7, "adjust_for_weather": False},
            "minecraft:difficulty_filter": {"min": "easy", "max": "hard"},
            "minecraft:weight": {"default": weight},
            "minecraft:herd": {"min_size": 1, "max_size": 1},
            "minecraft:density_limit": {"surface": cap},
            "minecraft:biome_filter": overworld,
        }

    def dark_underground(weight, cap=3):
        return {
            "minecraft:spawns_underground": {},
            "minecraft:brightness_filter": {"min": 0, "max": 7, "adjust_for_weather": False},
            "minecraft:difficulty_filter": {"min": "easy", "max": "hard"},
            "minecraft:weight": {"default": weight},
            "minecraft:herd": {"min_size": 1, "max_size": 1},
            "minecraft:density_limit": {"underground": cap},
            "minecraft:biome_filter": overworld,
        }

    def village(weight, cap=3, distance=40):
        return {
            "minecraft:spawns_on_surface": {},
            "minecraft:spawn_player_in_village_filter": {"distance": distance},
            "minecraft:difficulty_filter": {"min": "easy", "max": "hard"},
            "minecraft:weight": {"default": weight},
            "minecraft:herd": {"min_size": 1, "max_size": 1},
            "minecraft:density_limit": {"surface": cap},
            "minecraft:biome_filter": overworld,
        }

    def bright_surface(weight, cap=2):
        return {
            "minecraft:spawns_on_surface": {},
            "minecraft:brightness_filter": {"min": 8, "max": 15, "adjust_for_weather": False},
            "minecraft:difficulty_filter": {"min": "easy", "max": "hard"},
            "minecraft:weight": {"default": weight},
            "minecraft:herd": {"min_size": 1, "max_size": 2},
            "minecraft:density_limit": {"surface": cap},
            "minecraft:biome_filter": overworld,
        }

    rules("shadow_hunter", [dark_surface(6, 3)])
    rules("werewolf", [dark_surface(4, 2)])
    rules("vampire", [dark_surface(3, 2)])
    rules("wraith", [dark_underground(3, 2)])
    rules("minotaur", [dark_underground(2, 1)])
    rules("demon", [dark_underground(2, 1)])
    rules("fey", [bright_surface(4, 2)])
    rules("mimic", [dark_underground(3, 2)])
    rules("skeleton_knight", [dark_underground(4, 3)])
    rules("guard", [village(8, 4, 32)], population="animal")
    rules("trader", [village(4, 2, 48)], population="animal")
    rules("smith", [village(3, 2, 40)], population="animal")
    rules("alchemist", [village(3, 2, 40)], population="animal")
    rules("healer", [village(3, 2, 40)], population="animal")


# --- resource pack: humanoid geometry, animations ---------------------------
def humanoid_geometry():
    w(os.path.join(RP, "models", "entity", "ln_npc.geo.json"), {
        "format_version": "1.12.0",
        "minecraft:geometry": [{
            "description": {
                "identifier": "geometry.ln_npc",
                "texture_width": 64,
                "texture_height": 64,
                "visible_bounds_width": 3,
                "visible_bounds_height": 3.5,
                "visible_bounds_offset": [0, 1.5, 0],
            },
            "bones": [
                {"name": "root", "pivot": [0, 0, 0]},
                {"name": "body", "parent": "root", "pivot": [0, 24, 0], "cubes": [
                    {"origin": [-4, 12, -2], "size": [8, 12, 4], "uv": [16, 16]}]},
                {"name": "head", "parent": "body", "pivot": [0, 24, 0], "cubes": [
                    {"origin": [-4, 24, -4], "size": [8, 8, 8], "uv": [0, 0]}]},
                {"name": "hair", "parent": "head", "pivot": [0, 30, -3], "cubes": [
                    {"origin": [-4.2, 22, 4.0], "size": [8.4, 8, 1.2], "uv": [44, 0]}]},
                {"name": "eyes", "parent": "head", "pivot": [0, 28, -4], "cubes": [
                    {"origin": [-3, 26.5, -4.6], "size": [2, 1, 1], "uv": [56, 16]},
                    {"origin": [1, 26.5, -4.6], "size": [2, 1, 1], "uv": [56, 16]}]},
                {"name": "rightPauldron", "parent": "rightArm", "pivot": [-4, 21, 0], "cubes": [
                    {"origin": [-5.2, 20.6, -2.2], "size": [2, 2, 4.4], "uv": [32, 0]}]},
                {"name": "leftPauldron", "parent": "leftArm", "pivot": [4, 21, 0], "cubes": [
                    {"origin": [3.2, 20.6, -2.2], "size": [2, 2, 4.4], "uv": [32, 0]}]},
                {"name": "cloak", "parent": "body", "pivot": [0, 22, 2], "cubes": [
                    {"origin": [-4, 8, 1.6], "size": [8, 16, 1], "uv": [44, 32]}]},
                {"name": "belt", "parent": "body", "pivot": [0, 12, 0], "cubes": [
                    {"origin": [-4.2, 11, -2.2], "size": [8.4, 1.5, 4.4], "uv": [44, 48]}]},
                {"name": "eyelids", "parent": "head", "pivot": [0, 28, -4], "cubes": [
                    {"origin": [-4, 27.5, -4.7], "size": [4, 1, 1], "uv": [0, 32]},
                    {"origin": [0, 27.5, -4.7], "size": [4, 1, 1], "uv": [0, 36]}]},
                {"name": "rightArm", "parent": "body", "pivot": [-6, 22, 0], "cubes": [
                    {"origin": [-8, 12, -2], "size": [4, 12, 4], "uv": [40, 16]}]},
                {"name": "leftArm", "parent": "body", "pivot": [6, 22, 0], "cubes": [
                    {"origin": [4, 12, -2], "size": [4, 12, 4], "uv": [32, 48]}]},
                {"name": "rightLeg", "parent": "root", "pivot": [-2, 12, 0], "cubes": [
                    {"origin": [-4, 0, -2], "size": [4, 12, 4], "uv": [0, 16]}]},
                {"name": "leftLeg", "parent": "root", "pivot": [2, 12, 0], "cubes": [
                    {"origin": [0, 0, -2], "size": [4, 12, 4], "uv": [16, 48]}]},
            ],
        }],
    })


# --- box geometry with automatic UV packing ---------------------------------
class Atlas:
    def __init__(self, size=128):
        self.size = size
        self.img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)
        self.x = 0
        self.y = 0
        self.row = 0

    def alloc(self, wdt, hgt):
        if self.x + wdt > self.size:
            self.x = 0
            self.y += self.row + 1
            self.row = 0
        pos = (self.x, self.y)
        self.x += wdt + 1
        self.row = max(self.row, hgt)
        return pos


def add_box(atlas, size, origin, palette, detail=None):
    wd, hg, dp = (float(v) for v in size)
    u, v = atlas.alloc(int(2 * (wd + dp) + 0.9), int(dp + hg + 0.9))
    base, light, dark = palette
    faces = {
        "top": (u + dp, v, wd, dp),
        "bottom": (u + dp + wd, v, wd, dp),
        "right": (u, v + dp, dp, hg),
        "front": (u + dp, v + dp, wd, hg),
        "left": (u + dp + wd, v + dp, dp, hg),
        "back": (u + dp + wd + dp, v + dp, wd, hg),
    }
    for name, (fx, fy, fw, fh) in faces.items():
        tone = {"top": light, "bottom": dark, "front": base,
                "back": shade(base, 0.85), "left": shade(base, 0.9),
                "right": shade(base, 0.95)}[name]
        x0, y0 = int(fx), int(fy)
        x1, y1 = int(fx + fw - 1), int(fy + fh - 1)
        atlas.draw.rectangle([x0, y0, max(x0, x1), max(y0, y1)], fill=hx(tone))
        if detail:
            detail(atlas.draw, name, x0, y0, max(1, x1 - x0 + 1), max(1, y1 - y0 + 1), base)
    return {"origin": list(origin), "size": list(size), "uv": [u, v]}


def mimic_assets():
    atlas = Atlas(128)

    def wood(d, face, x, y, wd, hg, base):
        if face in ("front", "back", "left", "right"):
            for row in range(0, hg, 4):
                d.line([x, y + row, x + wd - 1, y + row], fill=hx(shade(base, 0.7)))
        if face == "front":
            d.rectangle([x, y + 1, x + wd - 1, y + 2], fill=hx("#8a8f98"))
            for tx in range(x + 1, x + wd - 1, 3):
                d.rectangle([tx, y + 3, tx + 1, y + 5], fill=hx("#f0ecd8"))
            d.rectangle([x + 1, y + hg - 3, x + 3, y + hg - 2], fill=hx("#c8a060"))
            d.rectangle([x + wd - 4, y + hg - 3, x + wd - 2, y + hg - 2], fill=hx("#c8a060"))
        if face == "top":
            d.rectangle([x + 2, y + 2, x + wd - 3, y + hg - 3], fill=hx(shade(base, 1.1)))

    body = add_box(atlas, (14, 10, 14), [-7, 0, -7], ("#6a4a28", "#8a6238", "#3a2814"), wood)
    lid = add_box(atlas, (14, 4, 14), [-7, 10, -7], ("#7a5630", "#9a7244", "#422e18"), wood)
    geo = {
        "format_version": "1.12.0",
        "minecraft:geometry": [{
            "description": {
                "identifier": "geometry.ln_mimic",
                "texture_width": 128,
                "texture_height": 128,
                "visible_bounds_width": 3,
                "visible_bounds_height": 2.5,
                "visible_bounds_offset": [0, 0.75, 0],
            },
            "bones": [
                {"name": "root", "pivot": [0, 0, 0]},
                {"name": "body", "parent": "root", "pivot": [0, 0, 0], "cubes": [body]},
                {"name": "lid", "parent": "body", "pivot": [0, 10, -7], "rotation": [-12, 0, 0],
                 "cubes": [lid]},
            ],
        }],
    }
    w(os.path.join(RP, "models", "entity", "ln_mimic.geo.json"), geo)
    atlas.img.save(os.path.join(RP, "textures", "entity", "ln_mimic.png"))


def golem_assets():
    atlas = Atlas(128)
    rnd = random.Random(7)
    stone = ("#5a5650", "#726c64", "#3a3733")

    def rock(d, face, x, y, wd, hg, base):
        for _ in range(max(2, (wd * hg) // 40)):
            px = rnd.randint(x, x + wd - 1)
            py = rnd.randint(y, y + hg - 1)
            d.point((px, py), fill=hx(shade(base, rnd.choice([0.8, 1.15, 0.9]))))
        if face == "front":
            for _ in range(3):
                px = rnd.randint(x + 1, x + wd - 2)
                py = rnd.randint(y + 1, y + hg - 2)
                d.line([px, py, px + 1, py + 2], fill=hx("#e07f20"))

    bones = [
        ("body", "root", [0, 14, 0], add_box(atlas, (14, 14, 8), [-7, 14, -4], stone, rock)),
        ("head", "body", [0, 28, 0], add_box(atlas, (8, 8, 8), [-4, 28, -4], stone, rock)),
        ("rightArm", "body", [-9, 26, 0],
         add_box(atlas, (4, 16, 4), [-11, 12, -2], stone, rock)),
        ("leftArm", "body", [9, 26, 0],
         add_box(atlas, (4, 16, 4), [7, 12, -2], stone, rock)),
        ("rightLeg", "root", [-4, 14, 0],
         add_box(atlas, (5, 14, 5), [-6.5, 0, -2.5], stone, rock)),
        ("leftLeg", "root", [4, 14, 0],
         add_box(atlas, (5, 14, 5), [1.5, 0, -2.5], stone, rock)),
    ]
    cubes = []
    for name, parent, pivot, cube in bones:
        cubes.append({"name": name, "parent": parent, "pivot": pivot, "cubes": [cube]})
    geo = {
        "format_version": "1.12.0",
        "minecraft:geometry": [{
            "description": {
                "identifier": "geometry.ln_golem",
                "texture_width": 128,
                "texture_height": 128,
                "visible_bounds_width": 4,
                "visible_bounds_height": 4,
                "visible_bounds_offset": [0, 1.5, 0],
            },
            "bones": [{"name": "root", "pivot": [0, 0, 0]}] + cubes,
        }],
    }
    w(os.path.join(RP, "models", "entity", "ln_golem.geo.json"), geo)
    atlas.img.save(os.path.join(RP, "textures", "entity", "ln_golem.png"))


def animations():
    w(os.path.join(RP, "animations", "ln_npc.animation.json"), {
        "format_version": "1.8.0",
        "animations": {
            "animation.ln_npc.idle": {
                "loop": True,
                "animation_length": 4.0,
                "bones": {
                    "rightArm": {"rotation": {"0": [0, 0, 2], "2": [0, 0, 5], "4": [0, 0, 2]}},
                    "leftArm": {"rotation": {"0": [0, 0, -2], "2": [0, 0, -5], "4": [0, 0, -2]}},
                    "head": {"rotation": {"0": [0, 0, 0], "2": [-2, 0, 0], "4": [0, 0, 0]}},
                },
            },
            "animation.ln_npc.walk": {
                "loop": True,
                "animation_length": 1.0,
                "bones": {
                    "rightLeg": {"rotation": {"0": [32, 0, 0], "0.5": [-32, 0, 0], "1": [32, 0, 0]}},
                    "leftLeg": {"rotation": {"0": [-32, 0, 0], "0.5": [32, 0, 0], "1": [-32, 0, 0]}},
                    "rightArm": {"rotation": {"0": [-26, 0, 0], "0.5": [26, 0, 0], "1": [-26, 0, 0]}},
                    "leftArm": {"rotation": {"0": [26, 0, 0], "0.5": [-26, 0, 0], "1": [26, 0, 0]}},
                },
            },
            "animation.ln_npc.gesture": {
                "loop": True,
                "animation_length": 7.0,
                "bones": {
                    "rightArm": {"rotation": {
                        "0": [0, 0, 2], "1.5": [-58, 0, 12], "2.2": [-48, 0, 10],
                        "3.0": [0, 0, 2], "4.5": [-40, 0, 16], "5.2": [0, 0, 2],
                        "7.0": [0, 0, 2],
                    }},
                    "leftArm": {"rotation": {
                        "0": [0, 0, -2], "1.5": [-20, 0, -8], "3.0": [0, 0, -2],
                        "4.5": [-30, 0, -12], "5.2": [0, 0, -2], "7.0": [0, 0, -2],
                    }},
                    "head": {"rotation": {
                        "0": [0, 0, 0], "1.5": [-6, 8, 0], "2.6": [2, -6, 0],
                        "4.5": [-4, 4, 0], "5.6": [0, 0, 0], "7.0": [0, 0, 0],
                    }},
                },
            },
            "animation.ln_npc.attack": {
                "loop": True,
                "animation_length": 0.6,
                "bones": {
                    "rightArm": {"rotation": [
                        "-90 * query.is_delayed_attacking + 20 * query.is_delayed_attacking * math.sin(query.anim_time * 700)",
                        0, 0]},
                    "body": {"rotation": [
                        "6 * query.is_delayed_attacking * math.sin(query.anim_time * 700)", 0, 0]},
                },
            },
            "animation.ln_boss.roar": {
                "loop": True,
                "animation_length": 5.0,
                "bones": {
                    "body": {"scale": {
                        "0": [1, 1, 1], "0.4": [1.06, 1.06, 1.06], "0.9": [1, 1, 1],
                        "3.2": [1, 1, 1], "3.6": [1.05, 1.05, 1.05], "4.2": [1, 1, 1],
                        "5.0": [1, 1, 1],
                    }},
                    "head": {"rotation": {
                        "0": [0, 0, 0], "0.4": [-16, 0, 0], "0.9": [0, 0, 0],
                        "3.2": [0, 0, 0], "3.6": [-12, 6, 0], "4.2": [0, 0, 0],
                        "5.0": [0, 0, 0],
                    }},
                    "rightArm": {"rotation": {
                        "0": [0, 0, 2], "0.4": [-30, 0, 26], "0.9": [0, 0, 2],
                        "5.0": [0, 0, 2],
                    }},
                    "leftArm": {"rotation": {
                        "0": [0, 0, -2], "0.4": [-30, 0, -26], "0.9": [0, 0, -2],
                        "5.0": [0, 0, -2],
                    }},
                },
            },
            "animation.ln_npc.hair": {
                "loop": True,
                "animation_length": 2.0,
                "bones": {
                    "hair": {"rotation": [
                        "math.sin(query.anim_time * 200) * 3 - query.modified_move_speed * 20",
                        0,
                        "math.sin(query.anim_time * 130) * 2"]},
                },
            },
            "animation.ln_npc.cloak": {
                "loop": True,
                "animation_length": 2.0,
                "bones": {
                    "cloak": {"rotation": [
                        "-8 - query.modified_move_speed * 26 + math.sin(query.anim_time * 180) * 2",
                        0, "math.sin(query.anim_time * 120) * 3"]},
                },
            },
            "animation.ln_npc.blink": {
                "loop": True,
                "animation_length": 5.0,
                "bones": {
                    "eyelids": {"position": {
                        "0": [0, 0, 0], "4.3": [0, 0, 0], "4.4": [0, -1, 0],
                        "4.5": [0, 0, 0], "4.6": [0, -1, 0], "4.7": [0, 0, 0],
                    }},
                },
            },
            "animation.ln_npc.eyes": {
                "loop": True,
                "animation_length": 6.0,
                "bones": {
                    "eyes": {"position": {
                        "0": [0, 0, 0], "1.5": [0.7, 0.1, 0], "3.0": [-0.7, 0.1, 0],
                        "4.5": [0, -0.2, 0], "6.0": [0, 0, 0],
                    }},
                },
            },
            "animation.ln_npc.look_at_target": {
                "loop": True,
                "bones": {
                    "head": {"rotation": [
                        "query.target_x_rotation", "query.target_y_rotation", 0]},
                },
            },
        },
    })
    w(os.path.join(RP, "animation_controllers", "ln_npc.ac.json"), {
        "format_version": "1.10.0",
        "animation_controllers": {
            "controller.animation.ln_npc.move": {
                "initial_state": "idle",
                "states": {
                    "idle": {
                        "animations": ["idle"],
                        "transitions": [{"walk": "query.modified_move_speed > 0.05"}],
                        "blend_transition": 0.2,
                    },
                    "walk": {
                        "animations": ["walk"],
                        "transitions": [{"idle": "query.modified_move_speed <= 0.05"}],
                        "blend_transition": 0.2,
                    },
                },
            },
        },
    })
    w(os.path.join(RP, "render_controllers", "ln_npc.render_controllers.json"), {
        "format_version": "1.10.0",
        "render_controllers": {
            "controller.render.ln_npc": {
                "geometry": "Geometry.default",
                "materials": [{"*": "Material.default"}],
                "textures": ["Texture.default"],
            },
        },
    })


def client_entities():
    humanoid = [
        "trader", "guard", "guild_master", "smith", "alchemist", "healer",
        "skeleton_knight", "shadow_hunter", "lich", "vampire", "werewolf",
        "wraith", "minotaur", "demon", "fey", "demon_lord", "builder", "captain",
        "elf_trader", "elf_guard", "dwarf_smith", "dwarf_guard", "orc_trader",
        "orc_guard", "goblin_trader", "goblin_guard", "drow_trader", "drow_guard",
    ]
    for eid in humanoid:
        w(os.path.join(RP, "entity", f"{eid}.entity.json"), {
            "format_version": "1.10.0",
            "minecraft:client_entity": {
                "description": {
                    "identifier": f"{NS}:{eid}",
                    "materials": {"default": "entity_alphatest"},
                    "textures": {"default": f"textures/entity/ln_{eid}"},
                    "geometry": {"default": "geometry.ln_npc"},
                    "animations": {
                        "idle": "animation.ln_npc.idle",
                        "walk": "animation.ln_npc.walk",
                        "look_at_target": "animation.ln_npc.look_at_target",
                        "hair": "animation.ln_npc.hair",
                        "cloak": "animation.ln_npc.cloak",
                        "gesture": "animation.ln_npc.gesture",
                        "attack": "animation.ln_npc.attack",
                        "blink": "animation.ln_npc.blink",
                        "eyes": "animation.ln_npc.eyes",
                        "move": "controller.animation.ln_npc.move",
                    },
                    "scripts": {"animate": ["look_at_target", "move", "hair", "blink", "eyes", "cloak",
                                      "gesture", "attack"]},
                    "render_controllers": ["controller.render.ln_npc"],
                    "spawn_egg": {"texture": f"{NS}_{eid}_spawn_egg", "texture_index": 0},
                },
            },
        })
    for eid, geo in (("mimic", "geometry.ln_mimic"), ("golem", "geometry.ln_golem")):
        w(os.path.join(RP, "entity", f"{eid}.entity.json"), {
            "format_version": "1.10.0",
            "minecraft:client_entity": {
                "description": {
                    "identifier": f"{NS}:{eid}",
                    "materials": {"default": "entity_alphatest"},
                    "textures": {"default": f"textures/entity/ln_{eid}"},
                    "geometry": {"default": geo},
                    "animations": {
                        "idle": "animation.ln_npc.idle",
                        "walk": "animation.ln_npc.walk",
                        "look_at_target": "animation.ln_npc.look_at_target",
                        "hair": "animation.ln_npc.hair",
                        "cloak": "animation.ln_npc.cloak",
                        "gesture": "animation.ln_npc.gesture",
                        "attack": "animation.ln_npc.attack",
                        "blink": "animation.ln_npc.blink",
                        "eyes": "animation.ln_npc.eyes",
                        "move": "controller.animation.ln_npc.move",
                    },
                    "scripts": {"animate": ["look_at_target", "move", "hair", "blink", "eyes", "cloak",
                                      "gesture", "attack"]},
                    "render_controllers": ["controller.render.ln_npc"],
                    "spawn_egg": {"texture": f"{NS}_{eid}_spawn_egg", "texture_index": 0},
                },
            },
        })


    for eid in ("demon_lord", "lich", "golem", "wyrm", "minotaur", "skeleton_knight"):
        path = os.path.join(RP, "entity", f"{eid}.entity.json")
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        desc = data["minecraft:client_entity"]["description"]
        desc["animations"]["roar"] = "animation.ln_boss.roar"
        if "roar" not in desc["scripts"]["animate"]:
            desc["scripts"]["animate"].append("roar")
        w(path, data)


# --- humanoid skins ---------------------------------------------------------
SKIN = 64

SKIN_STYLES = {
    "trader": dict(skin="#c99a6a", hair="#4a3524", top="#5a7a4a", trim="#3e5634",
                   pants="#6a5a44", boots="#3a2a1a", hood=True, eyes="#2a2a33", ears="round"),
    "guard": dict(skin="#c99a6a", hair="#6a6a72", top="#3a4a72", trim="#c8ccd8",
                  pants="#4a4a58", boots="#2a2a32", eyes="#2a2a33", ears="round"),
    "guild_master": dict(skin="#c99a6a", hair="#c8c0b0", top="#5a3a7a", trim="#e0b84a",
                         pants="#5a3a7a", boots="#2a1a3a", eyes="#2a2a33", beard=True, ears="round"),
    "smith": dict(skin="#b98a5a", hair="#2a2018", top="#6a4a2a", trim="#3a2a18",
                  pants="#4a4a52", boots="#2a2a30", eyes="#2a2a33", apron=True, beard=True, ears="round"),
    "alchemist": dict(skin="#c9a07a", hair="#8a8a8a", top="#3a5a44", trim="#d8d0a0",
                      pants="#3a5a44", boots="#2a2a30", eyes="#2a2a33", ears="round"),
    "healer": dict(skin="#d0a888", hair="#6a5040", top="#d8d8dc", trim="#b03030",
                   pants="#c8c8d0", boots="#4a4a52", eyes="#2a2a33", cross=True, ears="round"),
    "skeleton_knight": dict(skin="#cfc8b0", hair="#a8a088", top="#4a4a58", trim="#8a8a98",
                            pants="#3a3a44", boots="#2a2a32", eyes="#c03030"),
    "shadow_hunter": dict(skin="#2a2436", hair="#14101c", top="#2a2436", trim="#6a4aa0",
                          pants="#1e1a28", boots="#14101c", eyes="#c8a0f0"),
    "lich": dict(skin="#8a8a78", hair="#d8d8e0", top="#3a1e5a", trim="#c8a0f0",
                 pants="#2a1440", boots="#1e0e30", eyes="#a0f0c0", crown=True),
    "vampire": dict(skin="#d8d0e0", hair="#1a1420", top="#2a1420", trim="#8a1f2f",
                    pants="#1a1420", boots="#0e0a12", eyes="#c03040"),
    "werewolf": dict(skin="#6a5040", hair="#3a2a1e", top="#4a3a2a", trim="#7a5a3a",
                     pants="#3a2a1e", boots="#2a1e14", eyes="#e0b030"),
    "wraith": dict(skin="#8a94b0", hair="#c8d0e8", top="#3a4260", trim="#b8c4e0",
                   pants="#2a3048", boots="#1e2438", eyes="#a0e0ff"),
    "minotaur": dict(skin="#8a5a34", hair="#3f2412", top="#5a3a20", trim="#b07a4a",
                     pants="#4a3018", boots="#2a1a10", eyes="#e04030"),
    "demon": dict(skin="#a02020", hair="#400808", top="#601010", trim="#e06040",
                  pants="#400808", boots="#200404", eyes="#ffd040"),
    "fey": dict(skin="#f0c8e0", hair="#d07ab0", top="#7ad0a0", trim="#ffffff",
                pants="#a0e0c0", boots="#5a2a48", eyes="#205040"),
    "demon_lord": dict(skin="#c03030", hair="#200404", top="#400808", trim="#ffb040",
                       pants="#300606", boots="#100202", eyes="#ff8020", horned=True),
    "builder": dict(skin="#c99a6a", hair="#3a2a18", top="#8a6a3a", trim="#e0c090",
                    pants="#5a4a30", boots="#3a2a18", eyes="#2a2a33", apron=True, ears="round"),
    "captain": dict(skin="#c99a6a", hair="#8a8a92", top="#2a3a5a", trim="#e0b84a",
                    pants="#2a3050", boots="#1a1a26", eyes="#2a2a33", beard=True, ears="round"),
    "elf_trader": dict(skin="#e8d8c0", hair="#e0d090", top="#3a6a4a", trim="#d8c070",
                       pants="#2e4a36", boots="#3a2a18", eyes="#3a7a5a", ears="pointed"),
    "elf_guard": dict(skin="#e8d8c0", hair="#e0d090", top="#4a7a5a", trim="#c0c8d8",
                      pants="#2e4a36", boots="#3a2a18", eyes="#3a7a5a", ears="pointed"),
    "dwarf_smith": dict(skin="#c98a5a", hair="#8a4a1a", top="#5a3a1a", trim="#c8a060",
                        pants="#4a3a2a", boots="#2a1a10", eyes="#2a2a33", apron=True, beard=True, ears="round"),
    "dwarf_guard": dict(skin="#c98a5a", hair="#8a4a1a", top="#4a4a58", trim="#8a8a98",
                        pants="#3a3a44", boots="#2a2a32", eyes="#2a2a33", beard=True, ears="round"),
    "orc_trader": dict(skin="#5a8a4a", hair="#2a2018", top="#6a4a2a", trim="#a08a50",
                       pants="#4a3a24", boots="#2a1a10", eyes="#e0c060", tusks=True, ears="pointed"),
    "orc_guard": dict(skin="#5a8a4a", hair="#2a2018", top="#4a4a3a", trim="#8a8a70",
                      pants="#3a3a2a", boots="#2a1a10", eyes="#e0c060", tusks=True, ears="pointed"),
    "goblin_trader": dict(skin="#6a9a4a", hair="#3a2a18", top="#7a5a3a", trim="#c0a060",
                          pants="#5a4a2a", boots="#3a2a18", eyes="#f0e070", tusks=True, ears="pointed"),
    "goblin_guard": dict(skin="#6a9a4a", hair="#3a2a18", top="#4a4a3a", trim="#8a8a60",
                         pants="#3a3a28", boots="#2a1a10", eyes="#f0e070", tusks=True, ears="pointed"),
    "drow_trader": dict(skin="#4a4a5a", hair="#e0e0f0", top="#2a1a3a", trim="#a060c0",
                        pants="#1e1228", boots="#14101c", eyes="#e07080", ears="pointed"),
    "drow_guard": dict(skin="#4a4a5a", hair="#e0e0f0", top="#3a2a4a", trim="#8a4aa0",
                       pants="#1e1228", boots="#14101c", eyes="#e07080", ears="pointed"),
}


def skin(style):
    cfg = SKIN_STYLES[style]
    img = Image.new("RGBA", (SKIN, SKIN), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def box(x0, y0, x1, y1, col):
        d.rectangle([x0, y0, x1, y1], fill=hx(col))

    skin_tone, hair = cfg["skin"], cfg["hair"]
    top, trim = cfg["top"], cfg["trim"]
    pants, boots = cfg["pants"], cfg["boots"]

    box(0, 0, 31, 15, skin_tone)
    box(0, 0, 31, 7, hair)
    if cfg.get("hood"):
        box(0, 0, 31, 9, top)
        box(0, 0, 31, 3, trim)
        box(8, 8, 15, 10, top)
    if cfg.get("crown"):
        box(1, 0, 30, 4, trim)
        for x in (3, 8, 13, 18, 23, 28):
            box(x, 0, x + 1, 1, "#f0e0a0")
    # face: eyes, brows, race marks. No painted nose - it read as a huge one.
    box(9, 12, 10, 13, cfg["eyes"])
    box(13, 12, 14, 13, cfg["eyes"])
    box(9, 11, 10, 11, hair)
    box(13, 11, 14, 11, hair)
    box(10, 14, 12, 14, shade(skin_tone, 0.8))
    box(8, 9, 15, 9, shade(skin_tone, 1.06))
    box(8, 15, 15, 15, shade(skin_tone, 0.86))
    if cfg.get("beard"):
        box(8, 13, 15, 15, hair)
        box(9, 12, 14, 12, shade(hair, 0.85))
    if cfg.get("tusks"):
        box(9, 13, 9, 14, "#f0ecd8")
        box(14, 13, 14, 14, "#f0ecd8")
    if cfg.get("ears") == "pointed":
        box(0, 10, 1, 11, shade(skin_tone, 1.1))
        box(30, 10, 31, 11, shade(skin_tone, 1.1))
        box(0, 12, 0, 12, shade(skin_tone, 1.05))
        box(31, 12, 31, 12, shade(skin_tone, 1.05))
    if cfg.get("tattoo"):
        box(6, 8, 7, 12, cfg["tattoo"])
        box(24, 8, 25, 12, cfg["tattoo"])

    # extra islands: pupils, eyelids, hair tail
    box(56, 16, 63, 19, cfg["eyes"])
    box(57, 17, 58, 17, "#ffffff")
    box(0, 32, 15, 39, skin_tone)
    box(0, 34, 15, 35, shade(skin_tone, 0.9))
    box(32, 0, 43, 5, trim)
    box(33, 1, 42, 2, shade(trim, 1.25))
    box(33, 4, 42, 5, shade(trim, 0.75))
    box(44, 32, 61, 50, cfg["top"])
    box(45, 33, 60, 34, trim)
    box(45, 46, 60, 50, shade(cfg["top"], 0.8))
    box(44, 48, 61, 49, cfg["trim"])
    box(44, 0, 63, 9, hair)
    box(44, 7, 63, 9, shade(hair, 0.82))
    box(33, 33, 42, 34, shade(hair, 1.2))
    box(33, 38, 42, 40, shade(hair, 0.8))

    box(16, 16, 39, 31, top)
    box(16, 16, 39, 17, trim)
    box(16, 28, 39, 29, trim)
    box(16, 30, 39, 31, pants)
    if cfg.get("apron"):
        box(20, 20, 27, 31, "#8a6238")
    if cfg.get("horned"):
        box(2, 1, 4, 6, trim)
        box(27, 1, 29, 6, trim)
    if cfg.get("cross"):
        box(23, 20, 24, 26, "#b03030")
        box(21, 22, 26, 23, "#b03030")

    box(40, 16, 55, 31, top)
    box(40, 16, 55, 18, trim)
    box(40, 28, 55, 31, skin_tone)
    box(32, 48, 47, 63, top)
    box(32, 48, 47, 50, trim)
    box(32, 60, 47, 63, skin_tone)

    box(0, 16, 15, 31, pants)
    box(0, 27, 15, 31, boots)
    box(16, 48, 31, 63, pants)
    box(16, 59, 31, 63, boots)

    for y in range(SKIN):
        for x in range(SKIN):
            r, g, b, a = img.getpixel((x, y))
            if a and (x + y) % 7 == 0:
                img.putpixel((x, y), (max(r - 12, 0), max(g - 12, 0), max(b - 12, 0), a))
    return img


def skins():
    for style in SKIN_STYLES:
        skin(style).save(os.path.join(RP, "textures", "entity", f"ln_{style}.png"))


def main():
    manifests()
    entities()
    trades()
    loot()
    spawn_rules()
    humanoid_geometry()
    mimic_assets()
    golem_assets()
    animations()
    client_entities()
    skins()
    print(f"npcs: {len(NPCS)}  mobs: {len(MOBS)}  bosses: {len(BOSSES)}  "
          f"trade tables: {len(TRADES)}")


if __name__ == "__main__":
    main()
