"""LEGENDS & NIGHTMARES - Alpha 0.4: NPC, trading, loot, manifests."""
import json
import os

from PIL import Image, ImageDraw

from spec import NS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BP = os.path.join(ROOT, "ln_addon", "BP")
RP = os.path.join(ROOT, "ln_addon", "RP")

VERSION = [0, 4, 0]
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


# --- manifests --------------------------------------------------------------
def manifests():
    w(os.path.join(BP, "manifest.json"), {
        "format_version": 2,
        "header": {
            "name": "LEGENDS & NIGHTMARES — Ядро RPG (Behavior)",
            "description": "Alpha 0.4: NPC, торговля, экономика, поселения и оборона (компоненты)",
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
            "name": "LEGENDS & NIGHTMARES — Ресурсы (Resource)",
            "description": "Alpha 0.4: иконки предметов, модели и скины NPC",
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


# --- entities ---------------------------------------------------------------
def base_components(family, health, speed, loot, trade_table=None, extra=None):
    comps = {
        "minecraft:type_family": {"family": ["ln_npc", family, "mob"]},
        "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0},
        "minecraft:health": {"value": health, "max": health},
        "minecraft:collision_box": {"width": 0.6, "height": 1.95},
        "minecraft:movement": {"value": speed},
        "minecraft:navigation.walk": {
            "avoid_water": True,
            "avoid_damage_blocks": True,
        },
        "minecraft:movement.basic": {},
        "minecraft:jump.static": {},
        "minecraft:can_climb": {},
        "minecraft:physics": {},
        "minecraft:persistent": {},
        "minecraft:nameable": {},
        "minecraft:loot": {"table": loot},
        "minecraft:conditional_bandwidth_optimization": {},
        "minecraft:behavior.float": {"priority": 0},
    }
    if trade_table:
        comps["minecraft:trade_table"] = trade_table
    if extra:
        comps.update(extra)
    return comps


def entities():
    trader = {
        "format_version": "1.21.0",
        "minecraft:entity": {
            "description": {
                "identifier": f"{NS}:trader",
                "is_spawnable": True,
                "is_summonable": True,
                "is_experimental": False,
            },
            "components": base_components(
                "ln_trader", 20, 0.25,
                "loot_tables/entities/ln_trader.json",
                {"table": "trading/ln_trader_trades.json", "display_name": "Торговец"},
                {
                    "minecraft:behavior.panic": {"priority": 1, "speed_multiplier": 1.3},
                    "minecraft:behavior.avoid_mob_type": {
                        "priority": 1,
                        "entity_types": [
                            {"filters": {"any_of": [
                                {"test": "is_family", "subject": "other", "value": "monster"},
                                {"test": "is_family", "subject": "other", "value": "zombie"},
                                {"test": "is_family", "subject": "other", "value": "skeleton"},
                            ]}, "max_dist": 8, "walk_speed_multiplier": 1.2,
                                "sprint_speed_multiplier": 1.6},
                        ],
                    },
                    "minecraft:behavior.look_at_player": {
                        "priority": 5, "look_distance": 8, "probability": 0.05},
                    "minecraft:behavior.random_stroll": {
                        "priority": 6, "speed_multiplier": 0.7},
                    "minecraft:behavior.random_look_around": {"priority": 7},
                }),
            "events": {},
        },
    }
    guard = {
        "format_version": "1.21.0",
        "minecraft:entity": {
            "description": {
                "identifier": f"{NS}:guard",
                "is_spawnable": True,
                "is_summonable": True,
                "is_experimental": False,
            },
            "components": base_components(
                "ln_guard", 40, 0.3,
                "loot_tables/entities/ln_guard.json",
                {"table": "trading/ln_guard_trades.json", "display_name": "Стражник"},
                {
                    "minecraft:attack": {"damage": 5},
                    "minecraft:behavior.nearest_attackable_target": {
                        "priority": 1,
                        "must_see": True,
                        "reselect_targets": True,
                        "within_radius": 16,
                        "entity_types": [
                            {"filters": {"any_of": [
                                {"test": "is_family", "subject": "other", "value": "monster"},
                                {"test": "is_family", "subject": "other", "value": "zombie"},
                                {"test": "is_family", "subject": "other", "value": "skeleton"},
                                {"test": "is_family", "subject": "other", "value": "spider"},
                                {"test": "is_family", "subject": "other", "value": "illager"},
                            ]}, "max_dist": 16},
                        ],
                    },
                    "minecraft:behavior.melee_attack": {
                        "priority": 2, "speed_multiplier": 1.1, "track_target": True},
                    "minecraft:behavior.hurt_by_target": {"priority": 3},
                    "minecraft:behavior.look_at_player": {
                        "priority": 6, "look_distance": 8, "probability": 0.02},
                    "minecraft:behavior.random_stroll": {
                        "priority": 7, "speed_multiplier": 0.6},
                    "minecraft:behavior.random_look_around": {"priority": 8},
                }),
            "events": {},
        },
    }
    guild_master = {
        "format_version": "1.21.0",
        "minecraft:entity": {
            "description": {
                "identifier": f"{NS}:guild_master",
                "is_spawnable": True,
                "is_summonable": True,
                "is_experimental": False,
            },
            "components": base_components(
                "ln_guild_master", 30, 0.22,
                "loot_tables/entities/ln_guild_master.json",
                {"table": "trading/ln_guild_master_trades.json", "display_name": "Гильдия"},
                {
                    "minecraft:behavior.look_at_player": {
                        "priority": 4, "look_distance": 10, "probability": 0.1},
                    "minecraft:behavior.random_look_around": {"priority": 5},
                }),
            "events": {},
        },
    }
    for eid, data in (("trader", trader), ("guard", guard), ("guild_master", guild_master)):
        w(os.path.join(BP, "entities", f"{eid}.json"), data)


# --- trades -----------------------------------------------------------------
def trade(wants, gives, max_uses=12, exp=1):
    return {
        "wants": [{"item": f"{NS}:{i}", "quantity": q} for i, q in wants],
        "gives": [{"item": f"{NS}:{i}", "quantity": q} for i, q in gives],
        "max_uses": max_uses,
        "trader_exp": exp,
    }


def trades():
    trader_tiers = [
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
        ]}]},
    ]
    guard_tiers = [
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
        ]}]},
    ]
    guild_tiers = [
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
        ]}]},
    ]
    w(os.path.join(BP, "trading", "ln_trader_trades.json"), {"tiers": trader_tiers})
    w(os.path.join(BP, "trading", "ln_guard_trades.json"), {"tiers": guard_tiers})
    w(os.path.join(BP, "trading", "ln_guild_master_trades.json"), {"tiers": guild_tiers})


# --- loot -------------------------------------------------------------------
def loot():
    def pool(entries):
        return {"rolls": 1, "entries": entries}

    def item(name, lo, hi, weight=1):
        return {"type": "item", "name": f"{NS}:{name}", "weight": weight,
                "functions": [{"function": "set_count", "count": {"min": lo, "max": hi}}]}

    w(os.path.join(BP, "loot_tables", "entities", "ln_trader.json"), {"pools": [
        pool([item("coin", 1, 3)]),
        pool([{"type": "item", "name": f"{NS}:merchant_badge", "weight": 2},
              {"type": "empty", "weight": 8}]),
    ]})
    w(os.path.join(BP, "loot_tables", "entities", "ln_guard.json"), {"pools": [
        pool([item("coin", 1, 2)]),
        pool([{"type": "item", "name": f"{NS}:guard_insignia", "weight": 3},
              {"type": "empty", "weight": 7}]),
        pool([{"type": "item", "name": f"{NS}:iron_fittings", "weight": 4},
              {"type": "empty", "weight": 6}]),
    ]})
    w(os.path.join(BP, "loot_tables", "entities", "ln_guild_master.json"), {"pools": [
        pool([item("coin", 2, 5)]),
        pool([{"type": "item", "name": f"{NS}:guild_seal", "weight": 3},
              {"type": "empty", "weight": 7}]),
        pool([{"type": "item", "name": f"{NS}:guild_archive_page", "weight": 2},
              {"type": "empty", "weight": 8}]),
    ]})


# --- resource pack ----------------------------------------------------------
def geometry():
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
    for eid in ("trader", "guard", "guild_master"):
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
                        "move": "controller.animation.ln_npc.move",
                    },
                    "scripts": {"animate": ["look_at_target", "move"]},
                    "render_controllers": ["controller.render.ln_npc"],
                    "spawn_egg": {"texture": f"{NS}_{eid}_spawn_egg", "texture_index": 0},
                },
            },
        })


# --- skins ------------------------------------------------------------------
SKIN = 64


def skin(style):
    img = Image.new("RGBA", (SKIN, SKIN), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def box(x0, y0, x1, y1, col):
        d.rectangle([x0, y0, x1, y1], fill=hx(col))

    if style == "trader":
        skin_tone, hair, top, trim, pants, boots = (
            "#c99a6a", "#4a3524", "#5a7a4a", "#3e5634", "#6a5a44", "#3a2a1a")
        hood = True
    elif style == "guard":
        skin_tone, hair, top, trim, pants, boots = (
            "#c99a6a", "#6a6a72", "#3a4a72", "#c8ccd8", "#4a4a58", "#2a2a32")
        hood = False
    else:
        skin_tone, hair, top, trim, pants, boots = (
            "#c99a6a", "#c8c0b0", "#5a3a7a", "#e0b84a", "#5a3a7a", "#2a1a3a")
        hood = False

    # head block (0,0)-(32,16): skin + hair
    box(0, 0, 31, 15, skin_tone)
    if hood:
        box(0, 0, 31, 9, top)
        box(0, 0, 31, 3, trim)
    else:
        box(0, 0, 31, 7, hair)
        box(8, 0, 15, 2, hair)
    # face front (8,8)-(15,15)
    if hood:
        box(8, 8, 15, 10, top)
    # eyes
    box(9, 12, 10, 13, "#2a2a33")
    box(13, 12, 14, 13, "#2a2a33")
    box(9, 11, 10, 11, hair)
    box(13, 11, 14, 11, hair)
    # mouth
    box(11, 14, 12, 14, "#8a5a4a")

    # body block (16,16)-(39,31)
    box(16, 16, 39, 31, top)
    box(16, 16, 39, 17, trim)
    box(16, 28, 39, 29, trim)
    box(16, 30, 39, 31, pants)
    # front chest detail (20,20)-(27,31)
    box(22, 20, 25, 24, trim)

    # right arm block (40,16)-(55,31)
    box(40, 16, 55, 31, top)
    box(40, 16, 55, 18, trim)
    box(40, 28, 55, 31, skin_tone)
    # left arm block (32,48)-(47,63)
    box(32, 48, 47, 63, top)
    box(32, 48, 47, 50, trim)
    box(32, 60, 47, 63, skin_tone)

    # right leg block (0,16)-(15,31)
    box(0, 16, 15, 31, pants)
    box(0, 27, 15, 31, boots)
    # left leg block (16,48)-(31,63)
    box(16, 48, 31, 63, pants)
    box(16, 59, 31, 63, boots)

    # belt on body sides/back already covered; add simple shading
    for y in range(0, SKIN):
        for x in range(0, SKIN):
            r, g, b, a = img.getpixel((x, y))
            if a and (x + y) % 7 == 0:
                img.putpixel((x, y), (max(r - 12, 0), max(g - 12, 0), max(b - 12, 0), a))
    return img


def skins():
    for style in ("trader", "guard", "guild_master"):
        skin(style).save(os.path.join(RP, "textures", "entity", f"ln_{style}.png"))


def main():
    manifests()
    entities()
    trades()
    loot()
    geometry()
    animations()
    skins()
    print("npcs: trader, guard, guild_master")


if __name__ == "__main__":
    main()
