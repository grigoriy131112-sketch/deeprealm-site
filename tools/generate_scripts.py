"""LEGENDS & NIGHTMARES - Alpha 0.6 script core.

Generates a separate behavior pack (ln_addon/Scripts) with a JavaScript module
that adds character progression, classes, spell scrolls, contracts, reputation
and the optional horror mode. Kept apart from the data packs so that a module
version mismatch cannot disable items, NPCs or the bestiary.
"""
import json
import os
import shutil

import srd_full
import spec

HERE = os.path.dirname(os.path.abspath(__file__))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "ln_addon", "BP")
BP = os.path.join(ROOT, "ln_addon", "BP")

VERSION = [1, 7, 0]
SERVER_UUID = "7c1f3a40-6b2e-4c8e-9a51-2f4d0c7b1301"
SERVER_MODULE = "7c1f3a40-6b2e-4c8e-9a51-2f4d0c7b1302"
# module versions supported by modern engines; bump if the game rejects them
API_VERSION = "1.11.0"
UI_VERSION = "1.2.0"

def merge_into_bp():
    """Scripts live inside the behavior pack, so the addon ships two packs."""
    path = os.path.join(BP, "manifest.json")
    with open(path, encoding="utf-8") as f:
        manifest = json.load(f)
    modules = [m for m in manifest.get("modules", []) if m.get("type") != "script"]
    modules.append({
        "type": "script",
        "language": "javascript",
        "uuid": SERVER_MODULE,
        "version": VERSION,
        "entry": "scripts/main.js",
    })
    manifest["modules"] = modules
    deps = [d for d in manifest.get("dependencies", [])
            if not str(d.get("module_name", "")).startswith("@minecraft")]
    deps.append({"module_name": "@minecraft/server", "version": API_VERSION})
    deps.append({"module_name": "@minecraft/server-ui", "version": UI_VERSION})
    manifest["dependencies"] = deps
    with open(path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
        f.write("\n")

RACES = [
    ("human", "Люди", "+2 здоровья, универсалы", 0, []),
    ("elf", "Эльфы", "Ночное зрение, +скорость", 0, [("night_vision", 0), ("speed", 0)]),
    ("dwarf", "Гномы", "Ночное зрение, сопротивление", 1, [("night_vision", 0), ("resistance", 0)]),
    ("halfling", "Полурослики", "+скорость, удача", 0, [("speed", 1)]),
    ("dragonborn", "Драконорождённые", "Огнестойкость, сила", 0, [("fire_resistance", 0), ("strength", 0)]),
    ("gnome", "Гномы-иллюзионисты", "Ночное зрение, регенерация", 0, [("night_vision", 0), ("regeneration", 0)]),
    ("half_elf", "Полуэльфы", "Ночное зрение, скорость", 0, [("night_vision", 0), ("speed", 0)]),
    ("half_orc", "Полуорки", "Сила, стойкость", 1, [("strength", 0)]),
    ("tiefling", "Тифлинги", "Огнестойкость, ночное зрение", 0, [("fire_resistance", 0), ("night_vision", 0)]),
    ("aasimar", "Аасимары", "Регенерация, +2 здоровья", 1, [("regeneration", 0)]),
    ("goliath", "Голиафы", "Сила, +4 здоровья", 2, [("strength", 1)]),
    ("firbolg", "Фирболги", "Сила, ночное зрение", 1, [("strength", 0), ("night_vision", 0)]),
    ("genasi_fire", "Джиннази огня", "Огнестойкость", 0, [("fire_resistance", 0)]),
    ("genasi_water", "Джиннази воды", "Дыхание под водой", 0, [("water_breathing", 0)]),
    ("genasi_earth", "Джиннази земли", "Сопротивление", 1, [("resistance", 1)]),
    ("genasi_air", "Джиннази воздуха", "Скорость, прыгучесть", 0, [("speed", 1), ("jump_boost", 1)]),
    ("gith", "Гит", "Прыгучесть, ночное зрение", 0, [("jump_boost", 0), ("night_vision", 0)]),
    ("kenku", "Кенку", "Скорость, ночное зрение", 0, [("speed", 0), ("night_vision", 0)]),
    ("tabaxi", "Табакси", "Скорость", 0, [("speed", 1)]),
    ("triton", "Тритоны", "Дыхание под водой, сопротивление", 0, [("water_breathing", 0), ("resistance", 0)]),
    ("tortle", "Тортлы", "Сопротивление, +2 здоровья", 1, [("resistance", 1)]),
    ("aarakocra", "Ааракокра", "Медленное падение, скорость", 0, [("slow_falling", 0), ("speed", 0)]),
    ("bugbear", "Багбиры", "Сила, скрытность", 1, [("strength", 0)]),
    ("goblin", "Гоблины", "Скорость, ночное зрение", 0, [("speed", 1), ("night_vision", 0)]),
    ("hobgoblin", "Хобгоблины", "Сила, сопротивление", 0, [("strength", 0), ("resistance", 0)]),
    ("kobold", "Кобольды", "Скорость", 0, [("speed", 1)]),
    ("lizardfolk", "Ящеролюды", "Сопротивление, дыхание под водой", 0, [("resistance", 0), ("water_breathing", 0)]),
    ("orc", "Орки", "Сила", 1, [("strength", 1)]),
    ("satyr", "Сатиры", "Прыгучесть, скорость", 0, [("jump_boost", 1), ("speed", 0)]),
    ("changeling", "Перевёртыши", "Ночное зрение, скорость", 0, [("night_vision", 0), ("speed", 0)]),
    ("warforged", "Кованые", "Сопротивление, +4 здоровья", 2, [("resistance", 1)]),
    ("shifter", "Шифтеры", "Сила, скорость", 0, [("strength", 0), ("speed", 0)]),
    ("minotaur", "Минатавры", "Сила, +2 здоровья", 1, [("strength", 1)]),
    ("centaur", "Кентавры", "Скорость 2", 0, [("speed", 2)]),
    ("yuan_ti", "Юань-ти", "Сопротивление, ночное зрение", 0, [("resistance", 0), ("night_vision", 0)]),
]

CLASSES = [
    ("warrior", "Воин", "Стойкость и сила", [
        ("Второе дыхание", 15, "свет", "heal", 0),
        ("Натиск", 20, "аркана", "speed", 0),
        ("Стойка", 25, "свет", "resist", 0)]),
    ("barbarian", "Варвар", "Ярость и живучесть", [
        ("Ярость", 20, "огонь", "strength", 0),
        ("Неутомимость", 15, "природа", "heal", 0),
        ("Рёв", 25, "тьма", "weakness", 0)]),
    ("paladin", "Паладин", "Свет и защита", [
        ("Кара", 25, "свет", "damage", 14),
        ("Щит веры", 20, "свет", "resist", 0),
        ("Возложение рук", 30, "свет", "heal", 0)]),
    ("mage", "Маг", "Аркана", [
        ("Щит", 20, "аркана", "resist", 0),
        ("Ускорение", 20, "аркана", "speed", 0),
        ("Взрыв", 30, "аркана", "damage", 16)]),
    ("rogue", "Разбойник", "Скрытность", [
        ("Скрытность", 20, "тьма", "invisible", 0),
        ("Рывок", 15, "аркана", "speed", 0),
        ("Удар в спину", 25, "тьма", "damage", 18)]),
    ("necromancer", "Некромант", "Смерть", [
        ("Проклятие", 25, "некромантия", "weakness", 0),
        ("Тёмное зрение", 10, "некромантия", "night", 0),
        ("Похищение жизни", 30, "некромантия", "damage", 12)]),
    ("druid", "Друид", "Природа", [
        ("Облик зверя", 20, "природа", "speed", 0),
        ("Рост", 20, "природа", "heal", 0),
        ("Гнев природы", 30, "природа", "damage", 12)]),
    ("cleric", "Жрец", "Молитвы", [
        ("Молитва", 20, "свет", "heal", 0),
        ("Свет", 15, "свет", "night", 0),
        ("Благословение", 25, "свет", "resist", 0)]),
    ("bard", "Бард", "Вдохновение", [
        ("Вдохновение", 20, "аркана", "resist", 0),
        ("Насмешка", 20, "тьма", "weakness", 0),
        ("Песня силы", 25, "аркана", "strength", 0)]),
    ("monk", "Монах", "Тело", [
        ("Порыв", 15, "природа", "speed", 0),
        ("Медитация", 20, "свет", "heal", 0),
        ("Удар", 25, "аркана", "damage", 12)]),
    ("ranger", "Следопыт", "Охота", [
        ("Метка", 15, "природа", "damage", 8),
        ("Скрытность", 20, "природа", "invisible", 0),
        ("Залп", 30, "природа", "damage", 16)]),
    ("sorcerer", "Чародей", "Стихии", [
        ("Всплеск", 25, "огонь", "damage", 14),
        ("Поток", 15, "аркана", "speed", 0),
        ("Оболочка", 25, "аркана", "resist", 0)]),
    ("warlock", "Колдун", "Пакт", [
        ("Проклятие", 25, "тьма", "weakness", 0),
        ("Взор", 10, "тьма", "night", 0),
        ("Похищение", 30, "тьма", "damage", 14)]),
    ("artificer", "Изобретатель", "Механизмы", [
        ("Ремонт", 20, "аркана", "heal", 0),
        ("Искра", 25, "молния", "damage", 12),
        ("Броня", 20, "аркана", "resist", 0)]),
]

STAFF_SPELLS = {
    "quarterstaff": "shillelagh", "staff_fire": "fireball2", "staff_of_frost": "cone_of_cold",
    "staff_lightning": "lightning_bolt2", "staff_holy": "guiding_bolt",
    "staff_shadow": "witch_bolt", "staff_arcane": "magic_missile2",
    "wand_fireballs2": "fireball2", "wand_lightning2": "lightning_bolt2",
    "wand_magic_missiles2": "magic_missile2", "wand_fear": "fear", "wand_web": "web",
    "wand_paralysis": "hold_person", "wand_secrets": "detect_magic",
    "wand_wonder": "polymorph", "wand_binding": "entangle",
    "rod_absorption": "shield_spell", "rod_rulership": "command",
    "rod_lordly_might": "strength", "rod_security": "alarm",
    "rod_alertness": "detect_magic", "rod_enemy_detection": "detect_magic",
    "rod_immovable": "hold_monster", "immovable_rod2": "hold_monster",
    "archmage_staff": "meteor_swarm", "staff_power": "chain_lightning",
    "staff_healing": "cure_wounds", 
}


def data_js():
    spells = {}
    spell_list = []
    for sid, ru, school, level, kind in srd_full.SPELLS:
        item_id = spec.SPELL_ITEM_IDS.get(sid)
        if not item_id:
            continue
        name = ru[0].upper() + ru[1:]
        spells[f"ln:{item_id}"] = {"key": sid, "name": name, "level": level,
                                   "school": school, "kind": kind}
        spell_list.append({"key": sid, "name": name, "level": level,
                           "school": school, "kind": kind})
    races = [{"id": r[0], "name": r[1], "bonus": r[2], "health": r[3],
              "effects": [[e, a] for e, a in r[4]]} for r in RACES]
    classes = [{"id": c[0], "name": c[1], "hint": c[2],
                "abilities": [{"name": a[0], "cost": a[1], "school": a[2],
                               "effect": a[3], "power": a[4]} for a in c[3]]}
               for c in CLASSES]
    items = {i[0] for i in spec.ITEMS}
    staffs = {f"ln:{k}": v for k, v in STAFF_SPELLS.items() if k in items}
    body = [
        "// Сгенерировано tools/generate_scripts.py - не править вручную.",
        "export const SPELLS = " + json.dumps(spells, ensure_ascii=False) + ";",
        "export const SPELL_LIST = " + json.dumps(spell_list, ensure_ascii=False) + ";",
        "export const RACES = " + json.dumps(races, ensure_ascii=False) + ";",
        "export const CLASSES = " + json.dumps(classes, ensure_ascii=False) + ";",
        "export const STAFFS = " + json.dumps(staffs, ensure_ascii=False) + ";",
    ]
    with open(os.path.join(SCRIPTS, "scripts", "data.js"), "w", encoding="utf-8") as f:
        f.write("\n".join(body) + "\n")
    return len(spells), len(races), len(classes), len(staffs)


MAIN_JS = r'''
// LEGENDS & NIGHTMARES - Alpha 0.6 script core
import { world, system, ItemStack } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import "./settlement.js";
import { openBook, useScroll, useStaff, ensureRace, magicTick } from "./magic.js";
import { charterMenu, dungeonRun, factionsText, addRep, factionOfNpc, caravanTick } from "./factions.js";

const MOB_XP = {
  "ln:skeleton_knight": 25, "ln:shadow_hunter": 20, "ln:mimic": 35,
  "ln:vampire": 30, "ln:werewolf": 35, "ln:wraith": 25, "ln:minotaur": 45,
  "ln:demon": 45, "ln:fey": 15, "ln:griffin": 50, "ln:basilisk": 55,
  "ln:lich": 150, "ln:golem": 250, "ln:demon_lord": 300, "ln:wyrm": 400
};

const CLASSES = [
  { id: "warrior", name: "Воин", hint: "Сила и стойкость", effect: "strength" },
  { id: "mage", name: "Маг", hint: "Сила свитков и регенерация", effect: "regeneration" },
  { id: "rogue", name: "Разбойник", hint: "Скорость и прыгучесть", effect: "speed" },
  { id: "paladin", name: "Паладин", hint: "Сопротивление урону", effect: "resistance" },
  { id: "necromancer", name: "Некромант", hint: "Ночное зрение и тьма", effect: "night_vision" },
  { id: "druid", name: "Друид", hint: "Регенерация в пути", effect: "regeneration" }
];

const CLASS_NAME = {};
for (const c of CLASSES) CLASS_NAME[c.id] = c.name;

function num(player, key, fallback) {
  const v = player.getDynamicProperty(key);
  return typeof v === "number" ? v : fallback;
}

function setNum(player, key, value) {
  player.setDynamicProperty(key, Math.round(value));
}

function needFor(level) {
  return 80 + level * 40;
}

function bar(player) {
  const level = num(player, "ln:level", 1);
  const xp = num(player, "ln:xp", 0);
  const need = needFor(level);
  const cls = player.getDynamicProperty("ln:class") || "нет";
  player.onScreenDisplay.setActionBar(
    `§6Lv ${level}§r §7${xp}/${need} XP§r  §b${CLASS_NAME[cls] || "Путь не выбран"}§r`
  );
}

function addXp(player, amount) {
  let level = num(player, "ln:level", 1);
  let xp = num(player, "ln:xp", 0) + amount;
  let need = needFor(level);
  let leveled = 0;
  while (xp >= need && level < 100) {
    xp -= need;
    level += 1;
    leveled += 1;
    need = needFor(level);
  }
  setNum(player, "ln:level", level);
  setNum(player, "ln:xp", xp);
  if (leveled > 0) {
    player.onScreenDisplay.setTitle(`§6Уровень ${level}`, {
      subtitle: "§7Сила растёт", fadeInDuration: 5, stayDuration: 40, fadeOutDuration: 10
    });
    player.playSound("random.levelup");
    player.addEffect("absorption", 200, { amplifier: 0, showParticles: true });
  }
  bar(player);
}

function classEffect(player) {
  const cls = player.getDynamicProperty("ln:class");
  if (!cls) return;
  const def = CLASSES.find((c) => c.id === cls);
  if (!def) return;
  const level = num(player, "ln:level", 1);
  const amp = level >= 50 ? 1 : 0;
  try {
    player.addEffect(def.effect, 140, { amplifier: amp, showParticles: false });
  } catch (err) {
    // effect id missing on this engine version - ignore
  }
}

function closePlayer(player) {
  return num(player, "ln:level", 1);
}

function menu(player) {
  const level = num(player, "ln:level", 1);
  const xp = num(player, "ln:xp", 0);
  const cls = player.getDynamicProperty("ln:class") || "";
  const honor = num(player, "ln:honor", 0);
  const quest = player.getDynamicProperty("ln:quest") || "";
  const horror = num(player, "ln:horror", 0) === 1;

  let questText = "нет";
  if (quest) {
    const parts = quest.split(":");
    questText = `убить ${parts[1]} существ (${parts[2]}/${parts[1]})`;
  }

  const form = new ActionFormData()
    .title("Кодекс приключенца")
    .body(
      `§6Уровень:§r ${level}   §7XP:§r ${xp}/${needFor(level)}\n` +
      `§6Путь:§r ${CLASS_NAME[cls] || "не выбран"}\n` +
      `§6Репутация:§r ${honor}\n` +
      `§6Контракт:§r ${questText}\n` +
      `§6Режим кошмара:§r ${horror ? "включён" : "выключен"}`
    )
    .button("Выбрать путь", "textures/items/ln_codex")
    .button("Взять контракт гильдии", "textures/items/ln_guild_contract")
    .button("Фракции и народы")
    .button("Расы мира")
    .button(horror ? "Выключить режим кошмара" : "Включить режим кошмара",
      "textures/items/ln_horror_talisman")
    .button("Закрыть");

  return form.show(player).then((res) => {
    if (res.canceled) return;
    if (res.selection === 0) chooseClass(player);
    if (res.selection === 1) startQuest(player);
    if (res.selection === 2) {
      new ActionFormData().title("Народы").body(factionsText(player)).button("Понятно").show(player);
    }
    if (res.selection === 3) {
      new ActionFormData().title("Расы мира").body(RACES_TEXT).button("Понятно").show(player);
    }
    if (res.selection === 4) toggleHorror(player);
  });
}

function chooseClass(player) {
  const form = new ActionFormData().title("Выбор пути");
  for (const c of CLASSES) form.button(`${c.name} — ${c.hint}`);
  form.button("Отмена");
  form.show(player).then((res) => {
    if (res.canceled || res.selection >= CLASSES.length) return;
    const c = CLASSES[res.selection];
    player.setDynamicProperty("ln:class", c.id);
    player.sendMessage(`§6Путь выбран: ${c.name}. §7${c.hint}`);
    player.playSound("random.orb");
    classEffect(player);
  });
}

function startQuest(player) {
  const active = player.getDynamicProperty("ln:quest");
  if (active) {
    player.sendMessage("§cКонтракт уже взят: сначала закройте его.");
    return;
  }
  const level = num(player, "ln:level", 1);
  const need = 5 + Math.min(15, Math.floor(level / 5) * 2);
  player.setDynamicProperty("ln:quest", `kills:${need}:0`);
  player.sendMessage(`§6Контракт гильдии:§r истребите ${need} чудовищ. Награда: монеты и опыт.`);
}

function toggleHorror(player) {
  const on = num(player, "ln:horror", 0) === 1;
  setNum(player, "ln:horror", on ? 0 : 1);
  player.sendMessage(on
    ? "§7Режим кошмара выключен. Мир снова спокоен."
    : "§5Режим кошмара включён. Не оставайтесь в темноте.");
  if (!on) player.playSound("ambient.cave");
}

function castScroll(player, id) {
  const origin = player.location;
  const targets = player.dimension.getEntities({
    location: origin, maxDistance: 8, excludeTypes: ["minecraft:player"]
  });
  let hit = 0;
  for (const e of targets) {
    try {
      if (!e.matches({ families: ["monster"] }) && !e.typeId.startsWith("ln:")) continue;
    } catch (err) {
      if (!e.typeId.startsWith("ln:")) continue;
    }
    if (id === "ln:scroll_fire") {
      e.applyDamage(7);
      try { e.setOnFire(5, true); } catch (err) { /* older engines */ }
    } else if (id === "ln:scroll_frost") {
      e.applyDamage(4);
      try { e.addEffect("slowness", 100, { amplifier: 1 }); } catch (err) { /* ignore */ }
    }
    hit += 1;
  }
  if (id === "ln:scroll_heal") {
    player.addEffect("regeneration", 120, { amplifier: 1 });
    player.addEffect("absorption", 200, { amplifier: 0 });
  }
  if (id === "ln:scroll_fire") player.playSound("mob.blaze.shoot");
  if (id === "ln:scroll_frost") player.playSound("random.glass");
  if (id === "ln:scroll_heal") player.playSound("random.orb");
  if (id !== "ln:scroll_heal" && hit === 0) {
    player.sendMessage("§7Заклинание ушло в пустоту.");
  }
  addXp(player, 2);
}

/*__SPELL_TABLE__*/

const SCHOOL_PARTICLE = {
  "огонь": "ln:magic_fire", "лёд": "ln:magic_ice", "молния": "ln:magic_ice",
  "свет": "ln:magic_holy", "некромантия": "ln:magic_arcane", "тьма": "ln:magic_arcane",
  "аркана": "ln:magic_arcane", "природа": "ln:magic_holy", "яд": "ln:magic_arcane",
};

function castBurst(player, school, level) {
  const dim = player.dimension;
  const p = player.location;
  const particle = SCHOOL_PARTICLE[school] || "ln:magic_arcane";
  const count = 6 + level * 2;
  for (let i = 0; i < count; i++) {
    const a = (Math.PI * 2 * i) / count;
    try {
      dim.spawnParticle(particle, {
        x: p.x + Math.cos(a) * 0.9, y: p.y + 1.0, z: p.z + Math.sin(a) * 0.9,
      });
    } catch (err) { }
  }
  try { dim.spawnParticle(particle, { x: p.x, y: p.y + 1.2, z: p.z }); } catch (err) { }
}

const SCHOOL_SOUND = {
  "огонь": "mob.blaze.shoot", "лёд": "random.glass", "молния": "ambient.weather.thunder",
  "свет": "random.orb", "некромантия": "mob.wither.shoot", "тьма": "mob.endermen.portal",
  "аркана": "mob.evocation_illager.cast_spell", "природа": "block.grass.place",
  "яд": "mob.spider.say", "кровь": "mob.wither.shoot",
};

function spellManifestation(player, school, level, kind) {
  const dim = player.dimension;
  const loc = player.location;
  const front = {
    x: loc.x - Math.sin((player.getRotation().y * Math.PI) / 180) * 3,
    y: loc.y + 1.0,
    z: loc.z + Math.cos((player.getRotation().y * Math.PI) / 180) * 3,
  };
  try { player.playSound(SCHOOL_SOUND[school] || "random.orb"); } catch (err) { }

  if (school === "молния" && level >= 3) {
    for (let i = 0; i < Math.min(3, level - 1); i++) {
      try {
        dim.spawnEntity("minecraft:lightning_bolt", {
          x: front.x + (Math.random() - 0.5) * 4,
          y: front.y,
          z: front.z + (Math.random() - 0.5) * 4,
        });
      } catch (err) { }
    }
  }

  if (school === "огонь" && level >= 2) {
    try {
      dim.createExplosion(front, Math.min(3, 0.6 + level * 0.25), {
        breaksBlocks: false, causesFire: level >= 4, allowUnderwater: true,
      });
    } catch (err) { }
  }

  if (kind === "damage" && (school === "некромантия" || school === "тьма")) {
    for (const e of dim.getEntities({ location: loc, maxDistance: 8 + level, families: ["ln_monster"] })) {
      try {
        e.addEffect("wither", 60 + level * 20, { amplifier: Math.min(2, Math.floor(level / 3)) });
      } catch (err) { }
    }
  }

  if (school === "природа" && kind !== "damage") {
    try { player.addEffect("regeneration", 80 + level * 30, { amplifier: 0 }); } catch (err) { }
  }

  for (let i = 0; i < 10 + level * 3; i++) {
    const a = Math.random() * Math.PI * 2;
    const r = 0.6 + Math.random() * (1.2 + level * 0.2);
    try {
      dim.spawnParticle(SCHOOL_PARTICLE[school] || "ln:magic_arcane", {
        x: front.x + Math.cos(a) * r,
        y: front.y + (Math.random() - 0.3) * 1.4,
        z: front.z + Math.sin(a) * r,
      });
    } catch (err) { }
  }
}

function castSpell(player, id) {
  const entry = SPELL_SCROLLS[id];
  if (!entry) return;
  const kind = entry[0];
  const level = entry[1];
  const school = entry[2];
  const power = 3 + level * 2;
  castBurst(player, school, level);
  spellManifestation(player, school, level, kind);
  if (kind === "damage") {
    aoe(player, power, 4 + Math.min(6, level), level >= 3);
    player.playSound("mob.blaze.shoot");
  } else if (kind === "heal") {
    player.addEffect("regeneration", 60 + level * 20, { amplifier: Math.min(3, 1 + Math.floor(level / 3)) });
    player.playSound("random.orb");
  } else if (kind === "buff") {
    player.addEffect("absorption", 400 + level * 60, { amplifier: Math.min(2, Math.floor(level / 3)) });
    player.addEffect("speed", 400 + level * 60, { amplifier: 0 });
    player.playSound("random.levelup");
  } else if (kind === "control") {
    for (const e of player.dimension.getEntities({ location: player.location, maxDistance: 10 + level, families: ["ln_monster"] })) {
      try {
        e.addEffect("slowness", 100 + level * 40, { amplifier: 2 });
        e.addEffect("weakness", 100 + level * 40, { amplifier: 1 });
      } catch (err) { }
    }
    player.playSound("mob.shulker.shoot");
  } else {
    player.addEffect("night_vision", 600 + level * 120, { amplifier: 0 });
    player.playSound("random.orb");
  }
}

const WANDS = {
  "ln:wand_magic_missile": 60, "ln:wand_fireballs": 60, "ln:wand_lightning": 60
};
const wandCooldown = new Map();

function aoe(player, damage, radius, burn) {
  let hit = 0;
  for (const e of player.dimension.getEntities({
    location: player.location, maxDistance: radius, excludeTypes: ["minecraft:player"]
  })) {
    if (!e.typeId.startsWith("ln:")) continue;
    try {
      e.applyDamage(damage);
      if (burn) e.setOnFire(5, true);
      hit += 1;
    } catch (err) { }
  }
  return hit;
}

const SRD_USE = {
  "ln:potion_healing": (p) => { p.addEffect("regeneration", 100, { amplifier: 1 }); p.playSound("random.drink"); },
  "ln:potion_greater_healing": (p) => { p.addEffect("regeneration", 180, { amplifier: 2 }); p.playSound("random.drink"); },
  "ln:potion_superior_healing": (p) => { p.addEffect("regeneration", 260, { amplifier: 2 }); p.playSound("random.drink"); },
  "ln:potion_supreme_healing": (p) => { p.addEffect("regeneration", 340, { amplifier: 3 }); p.playSound("random.drink"); },
  "ln:potion_heroism": (p) => { p.addEffect("absorption", 600, { amplifier: 2 }); p.addEffect("strength", 600, { amplifier: 0 }); },
  "ln:potion_invisibility": (p) => { p.addEffect("invisibility", 600, { amplifier: 0 }); },
  "ln:potion_fire_breath": (p) => { p.addEffect("fire_resistance", 600, { amplifier: 0 }); aoe(p, 6, 6, true); },
  "ln:potion_poison": (p) => { p.addEffect("poison", 200, { amplifier: 1 }); },
  "ln:scroll_magic_missile": (p) => { aoe(p, 6, 14, false); p.playSound("random.orb"); },
  "ln:scroll_lightning": (p) => { aoe(p, 9, 5, false); p.playSound("ambient.weather.thunder"); },
  "ln:scroll_fireball": (p) => { aoe(p, 10, 6, true); p.playSound("mob.ghast.fireball"); },
  "ln:scroll_revive": (p) => { p.removeEffect("poison"); p.removeEffect("wither"); p.addEffect("instant_health", 1, { amplifier: 2 }); },
  "ln:wand_magic_missile": (p) => { aoe(p, 5, 14, false); p.playSound("random.orb"); },
  "ln:wand_fireballs": (p) => { aoe(p, 9, 6, true); p.playSound("mob.ghast.fireball"); },
  "ln:wand_lightning": (p) => { aoe(p, 8, 5, false); p.playSound("ambient.weather.thunder"); }
};

world.afterEvents.itemUse.subscribe((ev) => {
  const player = ev.source;
  const id = ev.itemStack ? ev.itemStack.typeId : "";
  if (!player || !id.startsWith("ln:")) return;
  try {
    if (id === "ln:codex") {
      system.run(() => {
        try { openBook(player); } catch (err) { player.sendMessage("§cОшибка книги: " + err); }
      });
      return;
    }
    if (id === "ln:horror_talisman") {
      toggleHorror(player);
      return;
    }
    if (id === "ln:scroll_fire" || id === "ln:scroll_frost" || id === "ln:scroll_heal") {
      castScroll(player, id);
      system.run(() => {
        try { player.runCommand("clear @s " + id + " 1"); } catch (err) { /* ignore */ }
      });
      return;
    }
    if (id === "ln:settlement_charter") {
      system.run(() => {
        try { charterMenu(player); } catch (err) { player.sendMessage("§cОшибка устава: " + err); }
      });
      return;
    }
    if (id === "ln:dungeon_map") {
      dungeonRun(player);
      return;
    }
    if (SPELL_SCROLLS[id]) {
      const consumed = useScroll(player, id);
      if (consumed) {
        system.run(() => {
          try { player.runCommand("clear @s " + id + " 1"); } catch (err) { }
        });
      }
      return;
    }
    if (useStaff(player, id)) return;
    const srd = SRD_USE[id];
    if (srd) {
      if (WANDS[id]) {
        const last = wandCooldown.get(player.id) || 0;
        if (system.currentTick - last < WANDS[id]) {
          player.sendMessage("§7Предмет ещё не восстановился.");
          return;
        }
        wandCooldown.set(player.id, system.currentTick);
      }
      srd(player, id);
      if (!WANDS[id]) {
        system.run(() => {
          try { player.runCommand("clear @s " + id + " 1"); } catch (err) { }
        });
      }
    }
  } catch (err) {
    try { player.sendMessage("§cОшибка заклинания: " + err); } catch (e) { }
  }
});

world.afterEvents.entityDie.subscribe((ev) => {
  const dead = ev.deadEntity;
  const killer = ev.damageSource ? ev.damageSource.damagingEntity : undefined;
  if (!dead || !killer) return;
  if (killer.typeId !== "minecraft:player") return;
  const player = killer;
  try {
    const xp = MOB_XP[dead.typeId] || (dead.typeId.startsWith("ln:") ? 10 : 0);
    if (xp > 0) addXp(player, xp);
    const quest = player.getDynamicProperty("ln:quest");
    if (quest) {
      const parts = quest.split(":");
      let got = parseInt(parts[2], 10) + 1;
      const need = parseInt(parts[1], 10);
      if (got >= need) {
        player.setDynamicProperty("ln:quest", "");
        setNum(player, "ln:honor", num(player, "ln:honor", 0) + 5);
        const reward = 10 + need * 2;
        system.run(() => {
          try { player.runCommand("give @s ln:coin " + reward); } catch (err) { }
        });
        addXp(player, 40);
        player.sendMessage(`§6Контракт закрыт!§r +${reward} монет, +5 репутации.`);
        player.playSound("random.levelup");
      } else {
        player.setDynamicProperty("ln:quest", `kills:${need}:${got}`);
      }
    }
  } catch (err) { }
});

world.afterEvents.playerSpawn.subscribe((ev) => {
  if (!ev.initialSpawn) return;
  const player = ev.player;
  try {
    if (player.getDynamicProperty("ln:init") === true) return;
    player.setDynamicProperty("ln:init", true);
    setNum(player, "ln:level", 1);
    setNum(player, "ln:xp", 0);
    setNum(player, "ln:honor", 0);
    system.run(() => {
      try {
        const inv = player.getComponent("minecraft:inventory") || player.getComponent("inventory");
        if (inv && inv.container) inv.container.addItem(new ItemStack("ln:codex", 1));
        player.sendMessage("§6LEGENDS & NIGHTMARES§r: возьмите §fКодекс приключенца§r — там путь, контракты и режим кошмара.");
      } catch (err) { }
    });
  } catch (err) { }
});

system.runInterval(() => {
  if (!world.getAllPlayers().length) return;
  try { caravanTick(); } catch (err) { }
}, 200);

system.runInterval(() => {
  if (!world.getAllPlayers().length) return;
  try { magicTick(); } catch (err) { }
}, 20);

world.afterEvents.playerSpawn.subscribe((ev) => {
  if (!ev.initialSpawn) return;
  system.runTimeout(() => {
    try { ensureRace(ev.player); } catch (err) { }
  }, 60);
});

world.afterEvents.entityHitEntity.subscribe((ev) => {
  try {
    const attacker = ev.damagingEntity;
    if (!attacker || attacker.typeId !== "minecraft:player") return;
    const target = ev.hitEntity;
    if (!target || !target.isValid()) return;
    const held = attacker.getComponent("minecraft:inventory");
    const item = held && held.container ? held.container.getItem(attacker.selectedSlotIndex) : undefined;
    const id = item ? item.typeId : "";
    if (!id.startsWith("ln:")) return;
    const p = target.location;
    for (let i = 0; i < 6; i++) {
      const a = Math.random() * Math.PI * 2;
      try {
        attacker.dimension.spawnParticle("ln:spark", {
          x: p.x + Math.cos(a) * 0.4, y: p.y + 0.9 + Math.random() * 0.5,
          z: p.z + Math.sin(a) * 0.4,
        });
      } catch (err) { }
    }
    try {
      attacker.playSound(id.includes("hammer") || id.includes("maul") || id.includes("axe")
        ? "random.anvil_use" : "entity.player.attack.sweep");
    } catch (err) { }
  } catch (err) { }
});

world.afterEvents.entityDie.subscribe((ev) => {
  try {
    const dead = ev.deadEntity;
    if (!dead || !dead.typeId) return;
    const fam = dead.getComponent("minecraft:type_family");
    if (!fam || fam.hasType("ln_boss") !== true) return;
    const p = dead.location;
    for (let i = 0; i < 40; i++) {
      const a = Math.random() * Math.PI * 2;
      const r = 0.5 + Math.random() * 2.5;
      try {
        dead.dimension.spawnParticle(i % 2 ? "ln:magic_holy" : "ln:magic_fire", {
          x: p.x + Math.cos(a) * r, y: p.y + 0.4 + Math.random() * 2.4,
          z: p.z + Math.sin(a) * r,
        });
      } catch (err) { }
    }
    for (const pl of world.getAllPlayers()) {
      if (pl.dimension.id !== dead.dimension.id) continue;
      if (Math.hypot(pl.location.x - p.x, pl.location.z - p.z) < 40) {
        try { pl.playSound("random.levelup"); } catch (err) { }
        try { pl.sendMessage("§6Босс повержен: §f" + dead.typeId.replace("ln:", "")); } catch (err) { }
      }
    }
  } catch (err) { }
});

// passive class effects + horror ambience
system.runInterval(() => {
  for (const player of world.getAllPlayers()) {
    try {
      classEffect(player);
      if (num(player, "ln:horror", 0) === 1) {
        const night = world.getTimeOfDay ? world.getTimeOfDay() : 14000;
        if (night >= 13000 && night <= 23000) {
          const dim = player.dimension;
          const near = dim.getEntities({ location: player.location, maxDistance: 24, families: ["ln_monster"] });
          const watchers = near.filter((e) => e.typeId === "ln:shadow_hunter").length;
          if (watchers < 3 && Math.random() < 0.35) {
            const angle = Math.random() * Math.PI * 2;
            const dist = 8 + Math.random() * 8;
            const pos = {
              x: player.location.x + Math.cos(angle) * dist,
              y: player.location.y,
              z: player.location.z + Math.sin(angle) * dist
            };
            try { dim.spawnEntity("ln:shadow_hunter", pos); } catch (err) { }
            player.playSound("ambient.cave");
          }
        } else if (Math.random() < 0.1) {
          player.playSound("random.orb");
        }
      }
    } catch (err) { }
  }
}, 100);
'''


def main():
    os.makedirs(os.path.join(SCRIPTS, "scripts"), exist_ok=True)
    merge_into_bp()
    spells = {}
    for sid, ru, school, level, kind in srd_full.SPELLS:
        item_id = spec.SPELL_ITEM_IDS.get(sid)
        if item_id:
            spells[f"ln:{item_id}"] = [kind, level, school]
    table = "const SPELL_SCROLLS = " + json.dumps(spells, ensure_ascii=False) + ";"
    races = "\n".join(
        f"§6{r[1]}§r — {r[2]}; {r[3]}" for r in srd_full.RACES)
    races_js = "const RACES_TEXT = " + json.dumps("Расы и их дары\n\n" + races, ensure_ascii=False) + ";"
    js = MAIN_JS.lstrip().replace("/*__SPELL_TABLE__*/", table + "\n" + races_js)
    counts = data_js()
    print("data: spells=%d races=%d classes=%d staffs=%d" % counts)
    with open(os.path.join(SCRIPTS, "scripts", "main.js"), "w", encoding="utf-8") as f:
        f.write(js)
    for name in ("settlement.js", "factions.js", "magic.js"):
        extra = os.path.join(HERE, "js", name)
        if os.path.exists(extra):
            shutil.copy(extra, os.path.join(SCRIPTS, "scripts", name))
    print("scripts: main.js", len(MAIN_JS.splitlines()), "lines")


if __name__ == "__main__":
    main()
