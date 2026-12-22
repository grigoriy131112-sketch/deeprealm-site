"""LEGENDS & NIGHTMARES - data spec (items, recipes, trades).

All identifiers use the "ln" namespace. Names are Russian (main language)
with English fallbacks. Every item from Alpha 0.1-0.3 is preserved.
"""

NS = "ln"

# --- palettes ---------------------------------------------------------------
# name: (primary, secondary, dark, light)
PALETTES = {
    "mithril":   ("#bfd8e6", "#7fa6bd", "#3f5b70", "#eef7ff"),
    "adamantine": ("#6f4f8f", "#a97fd0", "#2e1f45", "#e0c8ff"),
    "dragon":    ("#8f2f2f", "#d05a3a", "#3f1212", "#f0b090"),
    "arcane":    ("#5f3fa0", "#a97fe0", "#2a1750", "#e8d8ff"),
    "frost":     ("#7fd8f0", "#3f9fd0", "#1a4a66", "#e0f8ff"),
    "ember":     ("#e07f20", "#f0b040", "#7a3a00", "#ffe0a0"),
    "shadow":    ("#3a2f4a", "#6a5a80", "#14101c", "#b0a0c8"),
    "holy":      ("#f0e0a0", "#fff8d0", "#a08030", "#ffffff"),
    "bone":      ("#e8e0c8", "#c0b498", "#7a6f58", "#fffaf0"),
    "griffin":   ("#c8a060", "#f0d090", "#6a4a20", "#fff0c0"),
    "basilisk":  ("#4f8f5a", "#7fc088", "#1f4a28", "#c8f0c8"),
    "vampire":   ("#8f1f2f", "#c04a5a", "#3a0a10", "#f0a0a8"),
    "rune":      ("#8f8f9f", "#c0c0d0", "#4a4a58", "#f0f0ff"),
    "wood":      ("#8f6a3a", "#b08a50", "#4a3318", "#e0c090"),
    "silver":    ("#d8d8e0", "#a8a8b8", "#5a5a68", "#ffffff"),
    "ebony":     ("#2f2f38", "#4a4a58", "#101018", "#8a8a9a"),
    "alchemy":   ("#5fa08f", "#8fd0b8", "#2a4a40", "#d0fff0"),
    "fang":      ("#f0ead0", "#d0c8a8", "#8a7a58", "#ffffff"),
    "demon":     ("#a02020", "#d04040", "#400808", "#ffb0a0"),
    "moon":      ("#b8c8f0", "#e0e8ff", "#4a5a8a", "#ffffff"),
    "sun":       ("#f0c040", "#fff0a0", "#8a6010", "#ffffff"),
    "hide":      ("#7a5a3a", "#a08058", "#3a2a18", "#d0b088"),
    "gold":      ("#f0c040", "#c09020", "#6a4a00", "#fff8c0"),
    "iron":      ("#c8c8d0", "#8f8f98", "#4a4a52", "#f8f8ff"),
    "paper":     ("#f0e8d0", "#d8ccae", "#8a7a58", "#fffaf0"),
    "cloth":     ("#d0d0d8", "#a0a0b0", "#5a5a68", "#ffffff"),
    "stone":     ("#9a9a9a", "#7a7a7a", "#4a4a4a", "#c8c8c8"),
    "bronze":    ("#c08040", "#e0a060", "#6a4010", "#ffd090"),
    "green":     ("#4a9a5a", "#7ac08a", "#205030", "#c0f0c0"),
    "red":       ("#c03030", "#e06060", "#601010", "#ffb0b0"),
    "blue":      ("#3a5ac0", "#6a8ae0", "#182860", "#b0c8ff"),
    "purple":    ("#7a3ac0", "#a06ae0", "#381860", "#d8b0ff"),
    "teal":      ("#2f8f8f", "#5fbfbf", "#104040", "#b0f0f0"),
    "orange":    ("#e08a20", "#f0b050", "#7a4400", "#ffd8a0"),
    "white":     ("#f0f0f0", "#d0d0d0", "#909090", "#ffffff"),
    "black":     ("#303038", "#4a4a55", "#101014", "#7a7a88"),
    "cyan":      ("#40c0d0", "#80e0f0", "#186070", "#d0f8ff"),
}

# (id, ru, en, shape, palette)
ITEMS = [
    # --- materials -----------------------------------------------------------
    ("mithril_ingot", "Мифриловый слиток", "Mithril Ingot", "ingot", "mithril"),
    ("adamantine_ingot", "Адамантиновый слиток", "Adamantine Ingot", "ingot", "adamantine"),
    ("dragon_scale", "Драконья чешуя", "Dragon Scale", "scale", "dragon"),
    ("arcane_crystal", "Арканный кристалл", "Arcane Crystal", "gem", "arcane"),
    ("frost_crystal", "Морозный кристалл", "Frost Crystal", "gem", "frost"),
    ("ember_essence", "Тлеющая эссенция", "Ember Essence", "orb", "ember"),
    ("shadow_essence", "Теневая эссенция", "Shadow Essence", "orb", "shadow"),
    ("holy_essence", "Святая эссенция", "Holy Essence", "orb", "holy"),
    ("monster_bone", "Кость монстра", "Monster Bone", "bone", "bone"),
    ("griffin_feather", "Перо грифона", "Griffin Feather", "feather", "griffin"),
    ("basilisk_scale", "Чешуя василиска", "Basilisk Scale", "scale", "basilisk"),
    ("vampire_dust", "Прах вампира", "Vampire Dust", "dust", "vampire"),
    ("rune_shard", "Осколок руны", "Rune Shard", "shard", "rune"),
    ("enchanted_wood", "Зачарованная древесина", "Enchanted Wood", "plank", "wood"),
    ("silver_ingot", "Серебряный слиток", "Silver Ingot", "ingot", "silver"),
    ("ebony_ingot", "Эбеновый слиток", "Ebony Ingot", "ingot", "ebony"),
    ("alchemical_reagent", "Алхимический реагент", "Alchemical Reagent", "dust", "alchemy"),
    ("giant_fang", "Клык великана", "Giant Fang", "fang", "fang"),
    ("demon_ichor", "Ихор демона", "Demon Ichor", "orb", "demon"),
    ("moonstone", "Лунный камень", "Moonstone", "gem", "moon"),
    ("sunstone", "Солнечный камень", "Sunstone", "gem", "sun"),
    ("arcane_dust", "Арканная пыль", "Arcane Dust", "dust", "arcane"),
    ("wyrm_hide", "Шкура вирма", "Wyrm Hide", "hide", "hide"),
    ("ancient_coin", "Древняя монета", "Ancient Coin", "coin", "gold"),

    # --- guild / settlement / trade components -------------------------------
    ("guild_seal", "Печать гильдии", "Guild Seal", "seal", "gold"),
    ("guard_insignia", "Знак стражи", "Guard Insignia", "shield", "iron"),
    ("trade_ledger", "Торговая книга", "Trade Ledger", "book", "bronze"),
    ("caravan_token", "Жетон каравана", "Caravan Token", "coin", "bronze"),
    ("bounty_poster", "Объявление о награде", "Bounty Poster", "scroll", "paper"),
    ("guild_contract", "Контракт гильдии", "Guild Contract", "scroll", "gold"),
    ("fortress_key", "Ключ крепости", "Fortress Key", "key", "iron"),
    ("banner_cloth", "Ткань знамени", "Banner Cloth", "cloth", "red"),
    ("reinforced_plank", "Укреплённая доска", "Reinforced Plank", "plank", "wood"),
    ("stone_brick_bundle", "Набор каменных блоков", "Stone Brick Bundle", "bricks", "stone"),
    ("iron_fittings", "Железная фурнитура", "Iron Fittings", "ingot", "iron"),
    ("defense_parts", "Детали обороны", "Defense Parts", "gear", "iron"),
    ("merchant_badge", "Значок торговца", "Merchant Badge", "badge", "bronze"),
    ("alchemist_kit", "Набор алхимика", "Alchemist Kit", "bag", "alchemy"),
    ("smithing_hammer", "Кузнечный молот", "Smithing Hammer", "hammer", "iron"),
    ("hunter_trophy", "Трофей охотника", "Hunter Trophy", "trophy", "bone"),
    ("dungeon_map", "Карта подземелья", "Dungeon Map", "map", "paper"),
    ("settlement_charter", "Устав поселения", "Settlement Charter", "scroll", "paper"),
    ("village_permit", "Разрешение на деревню", "Village Permit", "scroll", "green"),
    ("guild_rank_badge", "Знак ранга гильдии", "Guild Rank Badge", "badge", "gold"),
    ("guard_shield_core", "Сердце щита стражи", "Guard Shield Core", "shield", "silver"),
    ("watchtower_lantern", "Фонарь дозорной башни", "Watchtower Lantern", "lantern", "orange"),
    ("siege_rope", "Осадный канат", "Siege Rope", "rope", "wood"),
    ("barricade_kit", "Набор баррикады", "Barricade Kit", "bricks", "wood"),
    ("supply_manifest", "Накладная на припасы", "Supply Manifest", "book", "paper"),
    ("merchant_scale", "Торговые весы", "Merchant Scale", "scale_tool", "bronze"),
    ("guild_trophy", "Трофей гильдии", "Guild Trophy", "trophy", "gold"),
    ("healers_satchel", "Сумка лекаря", "Healer Satchel", "bag", "green"),
    ("ranger_trap_parts", "Детали капкана", "Ranger Trap Parts", "trap", "iron"),
    ("watch_bell", "Сторожевой колокол", "Watch Bell", "bell", "gold"),
    ("town_banner", "Знамя города", "Town Banner", "banner", "blue"),
    ("stone_foundation", "Каменный фундамент", "Stone Foundation", "bricks", "stone"),
    ("wooden_gate_parts", "Детали деревянных ворот", "Wooden Gate Parts", "plank", "wood"),
    ("guild_archive_page", "Страница архива гильдии", "Guild Archive Page", "scroll", "purple"),
    ("trade_route_chart", "Карта торгового пути", "Trade Route Chart", "map", "blue"),
    ("warden_badge", "Знак смотрителя", "Warden Badge", "badge", "silver"),

    # --- Alpha 0.4: currency -------------------------------------------------
    ("coin", "Монета", "Coin", "coin", "gold"),
]

# Alpha 0.4 spawn eggs (icon = egg shape, not craftable from the same list)
SPAWN_EGGS = [
    ("trader_spawn_egg", "Яйцо призыва: странствующий торговец", "Spawn Egg: Wandering Trader", ("#6a4a2a", "#f0d090")),
    ("guard_spawn_egg", "Яйцо призыва: стражник", "Spawn Egg: Guard", ("#3a4a6a", "#c8d0e0")),
    ("guild_master_spawn_egg", "Яйцо призыва: мастер гильдии", "Spawn Egg: Guild Master", ("#5a3a6a", "#f0c040")),
]

# --- recipes ----------------------------------------------------------------
# shaped: (pattern, key) ; shapeless: list of items (each may be repeated)
# keys may be "minecraft:xxx" or "ln:xxx"; bare names get the ln: prefix.
V = "minecraft:"

RECIPES = [
    # materials
    ("silver_ingot", "shapeless", [V + "iron_ingot", V + "iron_ingot", V + "quartz"], 2),
    ("ebony_ingot", "shapeless", [V + "iron_ingot", V + "iron_ingot", V + "coal", V + "coal"], 2),
    ("mithril_ingot", "shapeless", ["silver_ingot", V + "diamond", V + "amethyst_shard"], 1),
    ("adamantine_ingot", "shapeless", [V + "netherite_scrap", V + "netherite_scrap", "mithril_ingot", "ember_essence"], 1),
    ("arcane_dust", "shapeless", [V + "amethyst_shard", V + "lapis_lazuli"], 2),
    ("arcane_crystal", "shapeless", ["arcane_dust", "arcane_dust", "arcane_dust", "arcane_dust", V + "diamond", V + "glowstone_dust"], 1),
    ("frost_crystal", "shapeless", [V + "blue_ice", V + "amethyst_shard", V + "amethyst_shard", "arcane_dust"], 1),
    ("ember_essence", "shapeless", [V + "blaze_powder", V + "blaze_powder", V + "magma_cream", V + "coal"], 2),
    ("shadow_essence", "shapeless", [V + "ink_sac", V + "ink_sac", V + "ender_pearl", "arcane_dust"], 1),
    ("holy_essence", "shapeless", [V + "glowstone_dust", V + "glowstone_dust", V + "quartz", V + "honeycomb"], 1),
    ("monster_bone", "shapeless", [V + "bone", V + "bone", V + "rotten_flesh"], 2),
    ("griffin_feather", "shapeless", [V + "feather", V + "feather", V + "feather", V + "feather", V + "emerald"], 1),
    ("basilisk_scale", "shapeless", [V + "prismarine_shard", V + "prismarine_shard", V + "prismarine_shard", V + "slime_ball", V + "green_dye"], 1),
    ("dragon_scale", "shapeless", [V + "netherite_scrap", V + "phantom_membrane", V + "dragon_breath"], 1),
    ("vampire_dust", "shapeless", [V + "redstone", V + "redstone", V + "gunpowder", V + "spider_eye"], 2),
    ("rune_shard", "shapeless", [V + "flint", V + "flint", V + "lapis_lazuli", "arcane_dust"], 1),
    ("enchanted_wood", "shapeless", [V + "oak_planks", V + "oak_planks", "arcane_dust"], 2),
    ("alchemical_reagent", "shapeless", [V + "sugar", V + "brown_mushroom", V + "glowstone_dust"], 2),
    ("giant_fang", "shapeless", [V + "bone", V + "bone", V + "bone", V + "flint", V + "flint"], 1),
    ("demon_ichor", "shapeless", [V + "magma_cream", V + "magma_cream", V + "ghast_tear", V + "gunpowder"], 1),
    ("moonstone", "shapeless", [V + "quartz", V + "quartz", V + "amethyst_shard", V + "lapis_lazuli"], 1),
    ("sunstone", "shapeless", [V + "quartz", V + "quartz", V + "amethyst_shard", V + "glowstone_dust"], 1),
    ("wyrm_hide", "shapeless", [V + "leather", V + "leather", V + "leather", V + "phantom_membrane"], 2),
    ("ancient_coin", "shapeless", ["coin", "coin", "coin", "coin", "coin", "coin", "coin", "coin", "coin"], 1),
    ("coin", "shapeless", [V + "gold_ingot"], 8),

    # guild / settlement / trade
    ("guild_seal", "shapeless", [V + "gold_ingot", V + "paper", V + "paper", V + "red_dye"], 1),
    ("guard_insignia", "shapeless", [V + "iron_ingot", V + "iron_ingot", V + "white_wool", V + "string"], 1),
    ("trade_ledger", "shapeless", [V + "book", V + "paper", V + "paper", V + "leather"], 1),
    ("caravan_token", "shapeless", [V + "iron_ingot", V + "emerald", V + "string"], 2),
    ("bounty_poster", "shapeless", [V + "paper", V + "paper", V + "paper", V + "ink_sac"], 2),
    ("guild_contract", "shapeless", [V + "paper", V + "paper", V + "ink_sac", "guild_seal"], 1),
    ("fortress_key", "shaped", ([" I ", "IGI", " I "], {"I": V + "iron_ingot", "G": V + "gold_ingot"}), 1),
    ("banner_cloth", "shapeless", [V + "white_wool", V + "white_wool", V + "string"], 2),
    ("reinforced_plank", "shapeless", [V + "oak_planks", V + "oak_planks", V + "oak_planks", V + "iron_ingot"], 3),
    ("stone_brick_bundle", "shapeless", [V + "cobblestone", V + "cobblestone", V + "cobblestone", V + "cobblestone", V + "clay_ball"], 4),
    ("iron_fittings", "shapeless", [V + "iron_ingot", V + "iron_ingot", V + "stick"], 2),
    ("defense_parts", "shapeless", [V + "iron_ingot", V + "iron_ingot", "reinforced_plank", "reinforced_plank", V + "string"], 1),
    ("merchant_badge", "shapeless", [V + "gold_ingot", V + "emerald", V + "paper"], 1),
    ("alchemist_kit", "shapeless", [V + "glass_bottle", V + "glass_bottle", "alchemical_reagent", "alchemical_reagent", V + "leather"], 1),
    ("smithing_hammer", "shaped", (["III", " S ", " S "], {"I": V + "iron_ingot", "S": V + "stick"}), 1),
    ("hunter_trophy", "shapeless", ["monster_bone", "monster_bone", V + "leather", V + "string"], 1),
    ("dungeon_map", "shapeless", [V + "paper", V + "paper", V + "paper", V + "ink_sac", V + "compass"], 1),
    ("settlement_charter", "shapeless", [V + "paper", V + "paper", V + "ink_sac", "guild_seal"], 1),
    ("village_permit", "shapeless", [V + "paper", V + "ink_sac", V + "emerald", "guild_seal"], 1),
    ("guild_rank_badge", "shapeless", [V + "gold_ingot", V + "gold_ingot", "guild_seal", V + "emerald"], 1),
    ("guard_shield_core", "shaped", (["III", "IPI", "III"], {"I": V + "iron_ingot", "P": "reinforced_plank"}), 1),
    ("watchtower_lantern", "shapeless", [V + "glowstone_dust", V + "glowstone_dust", V + "glowstone_dust", V + "glowstone_dust", V + "iron_ingot"], 1),
    ("siege_rope", "shapeless", [V + "string", V + "string", V + "string", V + "string", V + "string", V + "string"], 2),
    ("barricade_kit", "shapeless", ["reinforced_plank", "reinforced_plank", "reinforced_plank", "iron_fittings", "iron_fittings"], 1),
    ("supply_manifest", "shapeless", [V + "paper", V + "paper", V + "ink_sac", V + "leather"], 2),
    ("merchant_scale", "shaped", (["IGI", " S ", " S "], {"I": V + "iron_ingot", "G": V + "gold_ingot", "S": V + "stick"}), 1),
    ("guild_trophy", "shapeless", [V + "gold_ingot", V + "gold_ingot", "guild_seal", "hunter_trophy"], 1),
    ("healers_satchel", "shapeless", [V + "leather", V + "leather", V + "leather", V + "string", V + "string", "alchemical_reagent"], 1),
    ("ranger_trap_parts", "shaped", (["I I", " S ", "S S"], {"I": V + "iron_ingot", "S": V + "stick"}), 1),
    ("watch_bell", "shaped", ([" G ", "GIG", " S "], {"G": V + "gold_ingot", "I": V + "iron_ingot", "S": V + "stick"}), 1),
    ("town_banner", "shapeless", ["banner_cloth", "banner_cloth", V + "stick", V + "stick", V + "blue_dye"], 1),
    ("stone_foundation", "shapeless", [V + "cobblestone", V + "cobblestone", V + "cobblestone", V + "cobblestone", "stone_brick_bundle", "stone_brick_bundle"], 2),
    ("wooden_gate_parts", "shapeless", ["reinforced_plank", "reinforced_plank", "reinforced_plank", "iron_fittings", "iron_fittings", V + "stick"], 1),
    ("guild_archive_page", "shapeless", [V + "paper", V + "paper", V + "paper", V + "ink_sac", "arcane_dust"], 2),
    ("trade_route_chart", "shapeless", [V + "paper", V + "paper", V + "paper", V + "ink_sac", V + "compass", "trade_ledger"], 1),
    ("warden_badge", "shapeless", [V + "iron_ingot", V + "iron_ingot", "guard_insignia", V + "gold_ingot"], 1),

    # Alpha 0.4: recruitment eggs (survival access to NPCs)
    ("trader_spawn_egg", "shapeless", ["merchant_badge", V + "paper", "coin", "coin", "coin", "coin", "coin", "coin", "coin"], 1),
    ("guard_spawn_egg", "shapeless", ["guard_insignia", V + "iron_ingot", "coin", "coin", "coin", "coin", "coin", "coin", "coin"], 1),
    ("guild_master_spawn_egg", "shapeless", ["guild_rank_badge", "guild_contract", "coin", "coin", "coin", "coin", "coin", "coin", "coin"], 1),

    # salvage (dismantling back into plain materials)
    ("reinforced_plank_salvage", "shapeless", ["reinforced_plank"], 2, V + "oak_planks"),
    ("iron_fittings_salvage", "shapeless", ["iron_fittings"], 4, V + "iron_nugget"),
    ("stone_foundation_salvage", "shapeless", ["stone_foundation"], 2, V + "cobblestone"),
    ("barricade_kit_salvage", "shapeless", ["barricade_kit"], 2, "reinforced_plank"),
    ("banner_cloth_salvage", "shapeless", ["banner_cloth"], 1, V + "white_wool"),
    ("ancient_coin_salvage", "shapeless", ["ancient_coin"], 9, "coin"),
    ("arcane_crystal_salvage", "shapeless", ["arcane_crystal"], 4, "arcane_dust"),
    ("guild_seal_salvage", "shapeless", ["guild_seal"], 1, V + "gold_ingot"),
    ("guard_insignia_salvage", "shapeless", ["guard_insignia"], 1, V + "iron_ingot"),
    ("caravan_token_salvage", "shapeless", ["caravan_token"], 1, V + "iron_ingot"),
    ("watch_bell_salvage", "shapeless", ["watch_bell"], 1, V + "gold_ingot"),
    ("watchtower_lantern_salvage", "shapeless", ["watchtower_lantern"], 2, V + "glowstone_dust"),
    ("merchant_scale_salvage", "shapeless", ["merchant_scale"], 1, V + "iron_ingot"),
    ("wooden_gate_parts_salvage", "shapeless", ["wooden_gate_parts"], 2, "reinforced_plank"),
    ("defense_parts_salvage", "shapeless", ["defense_parts"], 1, "reinforced_plank"),
    ("siege_rope_salvage", "shapeless", ["siege_rope"], 4, V + "string"),
    ("stone_brick_bundle_salvage", "shapeless", ["stone_brick_bundle"], 4, V + "cobblestone"),
    ("alchemist_kit_salvage", "shapeless", ["alchemist_kit"], 2, V + "glass_bottle"),
    ("healers_satchel_salvage", "shapeless", ["healers_satchel"], 2, V + "leather"),
    ("ranger_trap_parts_salvage", "shapeless", ["ranger_trap_parts"], 1, V + "iron_ingot"),
    ("dungeon_map_salvage", "shapeless", ["dungeon_map"], 3, V + "paper"),
    ("trade_ledger_salvage", "shapeless", ["trade_ledger"], 1, V + "book"),
]

# ===========================================================================
# Alpha 0.5 - экипировка, профессии, существа и боссы
# ===========================================================================

PALETTES.update({
    "leather": ("#8a5a34", "#b07a4a", "#4a2c14", "#e0b888"),
    "steel": ("#b8c0c8", "#8a929c", "#4a525c", "#f0f4f8"),
    "lich": ("#4a2a6a", "#7a4aa0", "#1e0e30", "#c8a0f0"),
    "bone_dark": ("#cfc8b0", "#9a927c", "#5a5444", "#f0ecd8"),
})

ITEMS += [
    # --- трофеи существ и боссов -------------------------------------------
    ("shadow_fragment", "Осколок тени", "Shadow Fragment", "shard", "shadow"),
    ("knight_bone", "Кость рыцаря", "Knight Bone", "bone", "bone_dark"),
    ("mimic_tooth", "Зуб мимика", "Mimic Tooth", "fang", "bone"),
    ("golem_core", "Ядро голема", "Golem Core", "core", "ember"),
    ("lich_crown", "Корона лича", "Lich Crown", "crown", "lich"),

    # --- оружие -------------------------------------------------------------
    ("mithril_sword", "Мифриловый меч", "Mithril Sword", "sword", "mithril"),
    ("ebony_sword", "Эбеновый меч", "Ebony Sword", "sword", "ebony"),
    ("adamantine_sword", "Адамантиновый меч", "Adamantine Sword", "sword", "adamantine"),
    ("rune_dagger", "Рунный кинжал", "Rune Dagger", "dagger", "rune"),
    ("war_hammer", "Боевой молот", "War Hammer", "warhammer", "steel"),
    ("arcane_staff", "Арканный посох", "Arcane Staff", "staff", "arcane"),

    # --- броня: разведчик (лёгкая) -----------------------------------------
    ("scout_helmet", "Шлем разведчика", "Scout Helmet", "helmet", "leather"),
    ("scout_chest", "Куртка разведчика", "Scout Jacket", "chestplate", "leather"),
    ("scout_legs", "Штаны разведчика", "Scout Legs", "leggings", "leather"),
    ("scout_boots", "Сапоги разведчика", "Scout Boots", "boots", "leather"),

    # --- броня: адамантин (тяжёлая) ----------------------------------------
    ("adamantine_helmet", "Адамантиновый шлем", "Adamantine Helmet", "helmet", "adamantine"),
    ("adamantine_chest", "Адамантиновая кираса", "Adamantine Chestplate", "chestplate", "adamantine"),
    ("adamantine_legs", "Адамантиновые поножи", "Adamantine Legs", "leggings", "adamantine"),
    ("adamantine_boots", "Адамантиновые сапоги", "Adamantine Boots", "boots", "adamantine"),

    # --- броня: аркана (магическая) ----------------------------------------
    ("arcane_hood", "Арканный капюшон", "Arcane Hood", "helmet", "arcane"),
    ("arcane_robe", "Арканная мантия", "Arcane Robe", "chestplate", "arcane"),
    ("arcane_legs", "Арканные поножи", "Arcane Legs", "leggings", "arcane"),
    ("arcane_boots", "Арканные сапоги", "Arcane Boots", "boots", "arcane"),
]

SPAWN_EGGS += [
    ("smith_spawn_egg", "Яйцо призыва: кузнец", "Spawn Egg: Smith", ("#4a3020", "#e0a060")),
    ("alchemist_spawn_egg", "Яйцо призыва: алхимик", "Spawn Egg: Alchemist", ("#204030", "#8fd0b8")),
    ("healer_spawn_egg", "Яйцо призыва: лекарь", "Spawn Egg: Healer", ("#404048", "#f0f0f0")),
    ("skeleton_knight_spawn_egg", "Яйцо призыва: скелет-рыцарь", "Spawn Egg: Skeleton Knight", ("#3a3a44", "#cfc8b0")),
    ("shadow_hunter_spawn_egg", "Яйцо призыва: теневой охотник", "Spawn Egg: Shadow Hunter", ("#14101c", "#8a5ac0")),
    ("mimic_spawn_egg", "Яйцо призыва: мимик", "Spawn Egg: Mimic", ("#3a2a18", "#c8a060")),
    ("lich_spawn_egg", "Яйцо призыва: древний лич", "Spawn Egg: Ancient Lich", ("#1e0e30", "#c8a0f0")),
    ("golem_spawn_egg", "Яйцо призыва: пепельный голем", "Spawn Egg: Ash Golem", ("#2a2622", "#e07f20")),
]

# компоненты экипировки: id -> dict
EXTRA_COMPONENTS = {
    "mithril_sword": {
        "minecraft:damage": 8, "minecraft:max_stack_size": 1,
        "minecraft:durability": {"max_durability": 1200},
        "minecraft:hand_equipped": True,
        "minecraft:enchantable": {"slot": "sword", "value": 18},
    },
    "ebony_sword": {
        "minecraft:damage": 7, "minecraft:max_stack_size": 1,
        "minecraft:durability": {"max_durability": 900},
        "minecraft:hand_equipped": True,
        "minecraft:enchantable": {"slot": "sword", "value": 14},
    },
    "adamantine_sword": {
        "minecraft:damage": 11, "minecraft:max_stack_size": 1,
        "minecraft:durability": {"max_durability": 2000},
        "minecraft:hand_equipped": True,
        "minecraft:enchantable": {"slot": "sword", "value": 22},
    },
    "rune_dagger": {
        "minecraft:damage": 5, "minecraft:max_stack_size": 1,
        "minecraft:durability": {"max_durability": 600},
        "minecraft:hand_equipped": True,
        "minecraft:enchantable": {"slot": "sword", "value": 25},
    },
    "war_hammer": {
        "minecraft:damage": 10, "minecraft:max_stack_size": 1,
        "minecraft:durability": {"max_durability": 1400},
        "minecraft:hand_equipped": True,
        "minecraft:enchantable": {"slot": "sword", "value": 12},
    },
    "arcane_staff": {
        "minecraft:damage": 4, "minecraft:max_stack_size": 1,
        "minecraft:durability": {"max_durability": 500},
        "minecraft:hand_equipped": True,
        "minecraft:glint": True,
        "minecraft:enchantable": {"slot": "sword", "value": 20},
    },
}

_ARMOR = {
    "scout": ("leather", (2, 4, 3, 1), (180, 240, 220, 160)),
    "adamantine": ("adamantine", (4, 9, 6, 4), (900, 1200, 1000, 800)),
    "arcane": ("arcane", (3, 6, 5, 2), (500, 700, 600, 450)),
}
_SLOTS = ("head", "chest", "legs", "feet")
_ENCH = ("armor_head", "armor_torso", "armor_legs", "armor_feet")

for _set, (_pal, _prot, _dur) in _ARMOR.items():
    for _i, _piece in enumerate(("helmet", "chest", "legs", "boots")):
        _id = f"{_set}_{_piece}"
        EXTRA_COMPONENTS[_id] = {
            "minecraft:max_stack_size": 1,
            "minecraft:durability": {"max_durability": _dur[_i]},
            "minecraft:wearable": {
                "slot": f"slot.armor.{_SLOTS[_i]}",
                "protection": _prot[_i],
            },
            "minecraft:enchantable": {"slot": _ENCH[_i], "value": 10 + 2 * _i},
        }
        if _set == "arcane":
            EXTRA_COMPONENTS[_id]["minecraft:glint"] = True

RECIPES += [
    # оружие
    ("mithril_sword", "shaped", (["M", "M", "S"], {"M": "mithril_ingot", "S": V + "stick"}), 1),
    ("ebony_sword", "shaped", (["E", "E", "S"], {"E": "ebony_ingot", "S": V + "stick"}), 1),
    ("adamantine_sword", "shapeless",
     ["adamantine_ingot", "adamantine_ingot", "ebony_ingot", "golem_core"], 1),
    ("rune_dagger", "shapeless", ["rune_shard", "rune_shard", "ebony_ingot", "shadow_fragment"], 1),
    ("war_hammer", "shapeless",
     [V + "iron_ingot", V + "iron_ingot", "knight_bone", "reinforced_plank", V + "stick"], 1),
    ("arcane_staff", "shapeless",
     ["enchanted_wood", "enchanted_wood", "arcane_crystal", "arcane_crystal", "lich_crown"], 1),

    # броня: разведчик
    ("scout_helmet", "shaped", (["HHH", "H H"], {"H": "wyrm_hide"}), 1),
    ("scout_chest", "shaped", (["H H", "HHH", "HHH"], {"H": "wyrm_hide"}), 1),
    ("scout_legs", "shaped", (["HHH", "H H", "H H"], {"H": "wyrm_hide"}), 1),
    ("scout_boots", "shaped", (["H H", "H H"], {"H": "wyrm_hide"}), 1),

    # броня: адамантин
    ("adamantine_helmet", "shaped", (["AAA", "A A"], {"A": "adamantine_ingot"}), 1),
    ("adamantine_chest", "shaped", (["A A", "AAA", "AAA"], {"A": "adamantine_ingot"}), 1),
    ("adamantine_legs", "shaped", (["AAA", "A A", "A A"], {"A": "adamantine_ingot"}), 1),
    ("adamantine_boots", "shaped", (["A A", "A A"], {"A": "adamantine_ingot"}), 1),

    # броня: аркана
    ("arcane_hood", "shapeless", ["arcane_crystal", "arcane_crystal", "enchanted_wood", "enchanted_wood"], 1),
    ("arcane_robe", "shapeless",
     ["arcane_crystal", "arcane_crystal", "arcane_crystal", "enchanted_wood", "enchanted_wood", "enchanted_wood"], 1),
    ("arcane_legs", "shapeless",
     ["arcane_crystal", "arcane_crystal", "arcane_crystal", "enchanted_wood", "enchanted_wood"], 1),
    ("arcane_boots", "shapeless", ["arcane_crystal", "arcane_crystal", "enchanted_wood"], 1),

    # наборы найма новых NPC
    ("smith_spawn_egg", "shapeless",
     ["smithing_hammer", V + "iron_ingot", "coin", "coin", "coin", "coin", "coin", "coin", "coin"], 1),
    ("alchemist_spawn_egg", "shapeless",
     ["alchemist_kit", "alchemical_reagent", "coin", "coin", "coin", "coin", "coin", "coin", "coin"], 1),
    ("healer_spawn_egg", "shapeless",
     ["healers_satchel", "holy_essence", "coin", "coin", "coin", "coin", "coin", "coin", "coin"], 1),

    # яйца существ и боссов
    ("skeleton_knight_spawn_egg", "shapeless",
     ["monster_bone", "monster_bone", V + "iron_ingot", V + "iron_ingot",
      "coin", "coin", "coin", "coin", "coin"], 1),
    ("shadow_hunter_spawn_egg", "shapeless",
     ["shadow_essence", "shadow_essence", "arcane_dust", "coin", "coin", "coin", "coin", "coin"], 1),
    ("mimic_spawn_egg", "shapeless",
     ["supply_manifest", "iron_fittings", "coin", "coin", "coin", "coin", "coin"], 1),
    ("lich_spawn_egg", "shapeless",
     ["arcane_crystal", "arcane_crystal", "rune_shard", "rune_shard",
      "coin", "coin", "coin", "coin", "coin"], 1),
    ("golem_spawn_egg", "shapeless",
     ["stone_foundation", "stone_foundation", "ember_essence", "ember_essence",
      "coin", "coin", "coin", "coin", "coin"], 1),
]

# --- Alpha 0.6: бестиарий, свитки, легендарное оружие ----------------------
PALETTES.update({
    "minotaur": ("#8a5a34", "#b07a4a", "#3f2412", "#d8a878"),
    "wyrm": ("#5a2a24", "#8a4034", "#2a100c", "#c87060"),
    "wraith": ("#8a94b0", "#b8c4e0", "#3a4260", "#e0e8ff"),
    "fey": ("#d07ab0", "#f0a8d8", "#5a2a48", "#ffe0f4"),
})

ITEMS += [
    # трофеи бестиария
    ("griffin_talon", "Коготь грифона", "Griffin Talon", "fang", "griffin"),
    ("basilisk_eye", "Око василиска", "Basilisk Eye", "gem", "basilisk"),
    ("vampire_fang", "Клык вампира", "Vampire Fang", "fang", "vampire"),
    ("werewolf_pelt", "Шкура оборотня", "Werewolf Pelt", "hide", "hide"),
    ("wraith_veil", "Покров призрака", "Wraith Veil", "cloth", "wraith"),
    ("demon_horn", "Рог демона", "Demon Horn", "fang", "demon"),
    ("wyrm_heart", "Сердце вирма", "Wyrm Heart", "orb", "ember"),
    ("minotaur_horn", "Рог минотавра", "Minotaur Horn", "fang", "minotaur"),
    # свитки заклинаний (работают через скриптовое ядро)
    ("scroll_fire", "Свиток огненного копья", "Scroll of Fire Lance", "scroll", "ember"),
    ("scroll_frost", "Свиток ледяных осколков", "Scroll of Ice Shards", "scroll", "frost"),
    ("scroll_heal", "Свиток исцеления", "Scroll of Healing", "scroll", "holy"),
    # легендарное оружие
    ("demon_blade", "Клинок Бездны", "Abyss Blade", "sword", "demon"),
    ("wyrm_glaive", "Глефа Вирма", "Wyrm Glaive", "warhammer", "wyrm"),
    # инструменты скриптового ядра
    ("codex", "Кодекс приключенца", "Adventurer's Codex", "book", "arcane"),
    ("horror_talisman", "Талисман кошмара", "Nightmare Talisman", "orb", "shadow"),
]

SPAWN_EGGS += [
    ("griffin_spawn_egg", "Яйцо призыва: грифон", "Spawn Egg: Griffin", ("#6a4a20", "#f0d090")),
    ("basilisk_spawn_egg", "Яйцо призыва: василиск", "Spawn Egg: Basilisk", ("#1f4a28", "#7fc088")),
    ("vampire_spawn_egg", "Яйцо призыва: вампир", "Spawn Egg: Vampire", ("#3a0a10", "#c04a5a")),
    ("werewolf_spawn_egg", "Яйцо призыва: оборотень", "Spawn Egg: Werewolf", ("#2a2018", "#8a6a4a")),
    ("wraith_spawn_egg", "Яйцо призыва: призрак", "Spawn Egg: Wraith", ("#3a4260", "#b8c4e0")),
    ("minotaur_spawn_egg", "Яйцо призыва: минотавр", "Spawn Egg: Minotaur", ("#3f2412", "#b07a4a")),
    ("demon_spawn_egg", "Яйцо призыва: демон", "Spawn Egg: Demon", ("#400808", "#d04040")),
    ("fey_spawn_egg", "Яйцо призыва: фея", "Spawn Egg: Fey", ("#5a2a48", "#f0a8d8")),
    ("demon_lord_spawn_egg", "Яйцо призыва: Владыка Бездны", "Spawn Egg: Abyss Lord", ("#200404", "#ff6050")),
    ("wyrm_spawn_egg", "Яйцо призыва: Пепельный Вирм", "Spawn Egg: Ash Wyrm", ("#2a100c", "#c87060")),
]

EXTRA_COMPONENTS.update({
    "demon_blade": {
        "minecraft:damage": 13, "minecraft:max_stack_size": 1,
        "minecraft:durability": {"max_durability": 2200},
        "minecraft:hand_equipped": True, "minecraft:glint": True,
        "minecraft:enchantable": {"slot": "sword", "value": 20},
    },
    "wyrm_glaive": {
        "minecraft:damage": 12, "minecraft:max_stack_size": 1,
        "minecraft:durability": {"max_durability": 1800},
        "minecraft:hand_equipped": True,
        "minecraft:enchantable": {"slot": "sword", "value": 16},
    },
    "codex": {"minecraft:max_stack_size": 1, "minecraft:glint": True},
    "horror_talisman": {"minecraft:max_stack_size": 1},
})
for _sid in ("scroll_fire", "scroll_frost", "scroll_heal"):
    EXTRA_COMPONENTS[_sid] = {"minecraft:max_stack_size": 16}

RECIPES += [
    # свитки
    ("scroll_fire", "shapeless",
     [V + "paper", V + "paper", "ember_essence", "arcane_dust"], 1),
    ("scroll_frost", "shapeless",
     [V + "paper", V + "paper", "frost_crystal", "arcane_dust"], 1),
    ("scroll_heal", "shapeless",
     [V + "paper", V + "paper", "holy_essence", "arcane_dust"], 1),
    # легендарное оружие
    ("demon_blade", "shapeless",
     ["demon_horn", "demon_horn", "adamantine_ingot", "ebony_ingot", "demon_ichor"], 1),
    ("wyrm_glaive", "shapeless",
     ["wyrm_heart", "adamantine_ingot", "adamantine_ingot", "ebony_ingot"], 1),
    # кодекс и талисман
    ("codex", "shapeless",
     [V + "book", V + "paper", "arcane_dust", "arcane_dust", "guild_archive_page"], 1),
    ("horror_talisman", "shapeless",
     ["shadow_essence", "shadow_essence", "monster_bone", "rune_shard"], 1),
    # яйца бестиария
    ("griffin_spawn_egg", "shapeless",
     ["griffin_feather", "griffin_feather", "monster_bone", "coin", "coin", "coin", "coin"], 1),
    ("basilisk_spawn_egg", "shapeless",
     ["basilisk_scale", "basilisk_scale", "monster_bone", "coin", "coin", "coin", "coin"], 1),
    ("vampire_spawn_egg", "shapeless",
     ["vampire_dust", "vampire_dust", "monster_bone", "coin", "coin", "coin", "coin"], 1),
    ("werewolf_spawn_egg", "shapeless",
     ["wyrm_hide", "monster_bone", "monster_bone", "coin", "coin", "coin", "coin"], 1),
    ("wraith_spawn_egg", "shapeless",
     ["shadow_essence", "shadow_fragment", "monster_bone", "coin", "coin", "coin"], 1),
    ("minotaur_spawn_egg", "shapeless",
     ["monster_bone", "monster_bone", "monster_bone", V + "leather",
      "coin", "coin", "coin"], 1),
    ("demon_spawn_egg", "shapeless",
     ["demon_ichor", "demon_ichor", "ember_essence", "coin", "coin", "coin", "coin"], 1),
    ("fey_spawn_egg", "shapeless",
     ["arcane_dust", "moonstone", V + "poppy", "coin", "coin"], 1),
    ("demon_lord_spawn_egg", "shapeless",
     ["demon_horn", "demon_ichor", "ember_essence", "ember_essence",
      "coin", "coin", "coin", "coin", "coin"], 1),
    ("wyrm_spawn_egg", "shapeless",
     ["dragon_scale", "dragon_scale", "ember_essence", "ember_essence",
      "coin", "coin", "coin", "coin", "coin"], 1),
]

# --- Alpha 0.7: строитель и капитан стражи ---------------------------------
SPAWN_EGGS += [
    ("builder_spawn_egg", "Яйцо призыва: строитель", "Spawn Egg: Builder", ("#5a4a30", "#e0c090")),
    ("captain_spawn_egg", "Яйцо призыва: капитан стражи", "Spawn Egg: Guard Captain", ("#1a1a26", "#e0b84a")),
]

RECIPES += [
    ("builder_spawn_egg", "shapeless",
     ["reinforced_plank", "reinforced_plank", "stone_brick_bundle",
      "coin", "coin", "coin", "coin"], 1),
    ("captain_spawn_egg", "shapeless",
     ["guard_insignia", "iron_fittings", "coin", "coin", "coin", "coin", "coin", "coin", "coin"], 1),
]

# --- Alpha 0.8: контент SRD 5.1 (CC BY 4.0) --------------------------------
from srd import CREATURES as SRD_CREATURES, ITEMS as SRD_ITEMS  # noqa: E402
from srd import PALETTES as SRD_PALETTES  # noqa: E402

_MATERIAL_BY_PALETTE = {
    "silver": "silver_ingot", "mithril": "mithril_ingot", "adamantine": "adamantine_ingot",
    "iron": V + "iron_ingot", "steel": V + "iron_ingot", "bronze": "silver_ingot",
    "gold": V + "gold_ingot", "wood": "enchanted_wood", "ebony": "ebony_ingot",
    "leather": V + "leather", "ember": "ember_essence", "frost": "frost_crystal",
    "holy": "holy_essence", "shadow": "shadow_essence", "arcane": "arcane_crystal",
    "purple": "arcane_crystal", "cyan": "frost_crystal", "white": "moonstone",
    "green": "alchemical_reagent", "red": "alchemical_reagent", "orange": "ember_essence",
    "sun": "sunstone", "dragon": "dragon_scale",
}

_WEAPON_RECIPE = ["ebony_ingot", "enchanted_wood", "rune_shard"]

for _iid, _ru, _en, _shape, _pal, _kind in SRD_ITEMS:
    ITEMS.append((_iid, _ru, _en, _shape, _pal))
    if _kind.startswith("weapon:"):
        _dmg = int(_kind.split(":")[1])
        EXTRA_COMPONENTS[_iid] = {
            "minecraft:damage": _dmg, "minecraft:max_stack_size": 1,
            "minecraft:durability": {"max_durability": 600 + _dmg * 90},
            "minecraft:hand_equipped": True,
            "minecraft:enchantable": {"slot": "sword", "value": 8 + _dmg},
        }
        RECIPES.append((_iid, "shapeless",
                        [_MATERIAL_BY_PALETTE.get(_pal, "silver_ingot")] + _WEAPON_RECIPE, 1))
    elif _kind.startswith("armor:"):
        _, _slot, _prot = _kind.split(":")
        EXTRA_COMPONENTS[_iid] = {
            "minecraft:max_stack_size": 1,
            "minecraft:wearable": {"slot": f"slot.armor.{_slot}", "protection": int(_prot)},
            "minecraft:durability": {"max_durability": 900},
            "minecraft:enchantable": {"slot": "armor_torso", "value": 10},
        }
        RECIPES.append((_iid, "shapeless",
                        [_MATERIAL_BY_PALETTE.get(_pal, "silver_ingot"),
                         "adamantine_ingot", "rune_shard", "iron_fittings"], 1))
    elif _kind == "offhand":
        EXTRA_COMPONENTS[_iid] = {
            "minecraft:max_stack_size": 1, "minecraft:glint": True,
            "minecraft:wearable": {"slot": "slot.weapon.offhand"},
        }
        RECIPES.append((_iid, "shapeless",
                        [_MATERIAL_BY_PALETTE.get(_pal, "silver_ingot"), V + "gold_ingot",
                         "arcane_crystal", "rune_shard"], 1))
    else:
        EXTRA_COMPONENTS[_iid] = {"minecraft:max_stack_size": 1}
        RECIPES.append((_iid, "shapeless",
                        [_MATERIAL_BY_PALETTE.get(_pal, "silver_ingot"),
                         V + "glass_bottle" if _shape == "potion" else V + "paper",
                         "arcane_dust"], 1))

_EGG_COLORS = {}


def _egg_colors(palette):
    base, mid, dark, light = SRD_PALETTES.get(palette) or PALETTES[palette]
    return (dark, light)


for _eid, _ru, _en, _hp, _dmg, _spd, _kind, _pal, _xp, _spawn, _box in SRD_CREATURES:
    SPAWN_EGGS.append((f"{_eid}_spawn_egg", f"Яйцо призыва: {_ru.lower()}",
                       f"Spawn Egg: {_en}", _egg_colors(_pal)))
    RECIPES.append((f"{_eid}_spawn_egg", "shapeless",
                    ["monster_bone", "monster_bone", "coin", "coin", "coin", "coin"], 1))


# --- Alpha 1.3: расширенный SRD (оружие, доспехи, заклинания, чудесные предметы)
import srd_full as _full  # noqa: E402

_taken = {i[0] for i in ITEMS}


def _uid(base):
    if base not in _taken:
        _taken.add(base)
        return base
    n = 2
    while f"{base}_{n}" in _taken:
        n += 1
    _taken.add(f"{base}_{n}")
    return f"{base}_{n}"


for _id, _ru, _dmg, _pal, _shape in _full.WEAPONS:
    _iid = _uid(_id)
    ITEMS.append((_iid, _ru, _id.replace("_", " ").title(), _shape, _pal))
    EXTRA_COMPONENTS[_iid] = {
        "minecraft:damage": _dmg, "minecraft:max_stack_size": 1,
        "minecraft:durability": {"max_durability": 300 + _dmg * 60},
        "minecraft:hand_equipped": True,
        "minecraft:enchantable": {"slot": "sword", "value": 6 + _dmg},
    }
    RECIPES.append((_iid, "shapeless",
                    [_MATERIAL_BY_PALETTE.get(_pal, "silver_ingot"),
                     "enchanted_wood", "iron_fittings"], 1))

for _id, _ru, _slot, _prot, _pal in _full.ARMOR:
    _iid = _uid(_id)
    ITEMS.append((_iid, _ru, _id.replace("_", " ").title(), "chest", _pal))
    if _slot == "offhand":
        EXTRA_COMPONENTS[_iid] = {
            "minecraft:max_stack_size": 1,
            "minecraft:wearable": {"slot": "slot.weapon.offhand"},
        }
    else:
        EXTRA_COMPONENTS[_iid] = {
            "minecraft:max_stack_size": 1,
            "minecraft:wearable": {"slot": "slot.armor.chest", "protection": _prot},
            "minecraft:durability": {"max_durability": 800},
        }
    RECIPES.append((_iid, "shapeless",
                    [_MATERIAL_BY_PALETTE.get(_pal, "silver_ingot"),
                     "iron_fittings", "reinforced_plank"], 1))

_SPELL_MAT = {"огонь": "ember_essence", "лёд": "frost_crystal", "молния": "arcane_crystal",
              "некромантия": "shadow_essence", "свет": "holy_essence", "тьма": "shadow_essence",
              "аркана": "arcane_crystal", "природа": "alchemical_reagent",
              "яд": "alchemical_reagent", "кровь": "vampire_dust"}

SPELL_ITEM_IDS = {}

for _id, _ru, _school, _lvl, _kind in _full.SPELLS:
    _iid = _uid("scroll_" + _id)
    SPELL_ITEM_IDS[_id] = _iid
    ITEMS.append((_iid, f"Свиток: {_ru}", f"Scroll: {_id}", "scroll", "paper"))
    EXTRA_COMPONENTS[_iid] = {"minecraft:max_stack_size": 16}
    RECIPES.append((_iid, "shapeless",
                    [V + "paper", "arcane_dust", _SPELL_MAT.get(_school, "arcane_dust")], 1))

for _id, _ru, _shape, _pal, _kind in _full.ITEMS:
    _iid = _uid(_id)
    ITEMS.append((_iid, _ru, _id.replace("_", " ").title(), _shape, _pal))
    if _kind in ("chest", "boots", "head"):
        _slot = {"chest": "chest", "boots": "feet", "head": "head"}[_kind]
        EXTRA_COMPONENTS[_iid] = {
            "minecraft:max_stack_size": 1,
            "minecraft:wearable": {"slot": f"slot.armor.{_slot}", "protection": 4},
        }
    elif _kind == "offhand":
        EXTRA_COMPONENTS[_iid] = {
            "minecraft:max_stack_size": 1, "minecraft:glint": True,
            "minecraft:wearable": {"slot": "slot.weapon.offhand"},
        }
    elif _kind == "staff":
        EXTRA_COMPONENTS[_iid] = {
            "minecraft:max_stack_size": 1, "minecraft:hand_equipped": True,
            "minecraft:durability": {"max_durability": 500},
        }
    elif _kind == "sword":
        EXTRA_COMPONENTS[_iid] = {
            "minecraft:damage": 12, "minecraft:max_stack_size": 1,
            "minecraft:durability": {"max_durability": 900},
            "minecraft:hand_equipped": True,
        }
    else:
        EXTRA_COMPONENTS[_iid] = {"minecraft:max_stack_size": 1}
    RECIPES.append((_iid, "shapeless",
                    [_MATERIAL_BY_PALETTE.get(_pal, "silver_ingot"),
                     "arcane_dust", "rune_shard"], 1))


for _mid, _mru, _kind, _mpal, _tier in _full.MONSTERS:
    _p = _full.palette(_mpal)
    SPAWN_EGGS.append((f"{_mid}_spawn_egg", f"Яйцо призыва: {_mru.lower()}",
                       f"Spawn Egg: {_mid}", (_p[2], _p[3])))
    RECIPES.append((f"{_mid}_spawn_egg", "shapeless",
                    ["monster_bone", "monster_bone", "coin", "coin", "coin", "coin"], 1))


for _sid, _sru, _spal, _smat in [
        ("staff_fire", "посох огня", "ember", "ember_essence"),
        ("staff_of_frost", "посох льда", "frost", "frost_crystal"),
        ("staff_lightning", "посох молний", "arcane", "arcane_crystal"),
        ("staff_holy", "посох света", "holy", "holy_essence"),
        ("staff_shadow", "посох тьмы", "shadow", "shadow_essence"),
        ("staff_arcane", "посох арканы", "purple", "arcane_crystal")]:
    ITEMS.append((_sid, _sru, _sid.replace("_", " ").title(), "staff", _spal))
    EXTRA_COMPONENTS[_sid] = {
        "minecraft:max_stack_size": 1, "minecraft:hand_equipped": True,
        "minecraft:durability": {"max_durability": 600},
        "minecraft:glint": True,
    }
    RECIPES.append((_sid, "shapeless",
                    ["enchanted_wood", _smat, "arcane_dust", "rune_shard"], 1))
