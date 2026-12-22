// LEGENDS & NIGHTMARES - Alpha 1.7: магия как система.
// Мана, книга заклинаний, изучение свитков, посохи, расы, классы и способности.
import { world, system, ItemStack } from "@minecraft/server";
import { ActionFormData, ModalFormData } from "@minecraft/server-ui";
import { SPELLS, SPELL_LIST, RACES, CLASSES, STAFFS } from "./data.js";

const MANA_KEY = "ln:mana";
const RACE_KEY = "ln:race";
const CLASS_KEY = "ln:class";
const LEARNED_KEY = "ln:learned";

// --- мана -------------------------------------------------------------------
export function manaMax(player) {
  const lvl = player.getDynamicProperty("ln:level");
  const level = typeof lvl === "number" ? lvl : 1;
  return 60 + level * 4;
}

export function mana(player) {
  const v = player.getDynamicProperty(MANA_KEY);
  return typeof v === "number" ? v : manaMax(player);
}

export function addMana(player, amount) {
  const next = Math.max(0, Math.min(manaMax(player), mana(player) + amount));
  player.setDynamicProperty(MANA_KEY, next);
  return next;
}

export function manaBar(player) {
  const cur = Math.round(mana(player));
  const max = manaMax(player);
  const filled = Math.round((cur / max) * 10);
  return "§9" + "❖".repeat(filled) + "§8" + "❖".repeat(10 - filled) +
    " §f" + cur + "§8/" + max;
}

function showMana(player) {
  try { player.onScreenDisplay.setActionBar(manaBar(player)); } catch (err) { }
}

// --- изученные заклинания ---------------------------------------------------
function learned(player) {
  const raw = player.getDynamicProperty(LEARNED_KEY);
  return typeof raw === "string" && raw.length ? raw.split(",") : [];
}

function learn(player, key) {
  const list = learned(player);
  if (list.indexOf(key) >= 0) return false;
  list.push(key);
  player.setDynamicProperty(LEARNED_KEY, list.join(","));
  return true;
}

function knownSpells(player) {
  const list = learned(player);
  return SPELL_LIST.filter((s) => list.indexOf(s.key) >= 0);
}

// --- визуал и эффекты школ --------------------------------------------------
const SCHOOL_VISUAL = {
  "огонь": { particles: ["minecraft:basic_flame_particle", "ln:magic_fire"], sound: "mob.blaze.shoot" },
  "лёд": { particles: ["minecraft:snowflake_particle", "ln:magic_ice"], sound: "random.glass" },
  "молния": { particles: ["minecraft:electric_spark_particle", "ln:magic_ice"], sound: "ambient.weather.thunder" },
  "свет": { particles: ["minecraft:endrod", "ln:magic_holy"], sound: "random.orb" },
  "некромантия": { particles: ["minecraft:soul_particle", "ln:magic_arcane"], sound: "mob.wither.shoot" },
  "тьма": { particles: ["minecraft:dragon_breath_trail", "ln:magic_arcane"], sound: "mob.endermen.portal" },
  "аркана": { particles: ["minecraft:dragon_breath_trail", "ln:magic_arcane"], sound: "mob.evocation_illager.cast_spell" },
  "природа": { particles: ["minecraft:villager_happy", "ln:magic_holy"], sound: "block.grass.place" },
  "яд": { particles: ["minecraft:basic_smoke_particle", "ln:magic_arcane"], sound: "mob.spider.say" },
  "кровь": { particles: ["minecraft:critical_hit_emitter", "ln:magic_fire"], sound: "mob.wither.shoot" },
};

function puff(dim, names, pos, count) {
  for (let i = 0; i < count; i++) {
    const name = names[i % names.length];
    const dx = (Math.random() - 0.5) * 2.2;
    const dy = Math.random() * 1.8;
    const dz = (Math.random() - 0.5) * 2.2;
    try {
      dim.spawnParticle(name, { x: pos.x + dx, y: pos.y + dy, z: pos.z + dz });
    } catch (err) { }
  }
}

function frontOf(player, distance) {
  const rot = player.getRotation().y;
  const rad = (rot * Math.PI) / 180;
  return {
    x: player.location.x - Math.sin(rad) * distance,
    y: player.location.y + 1.0,
    z: player.location.z + Math.cos(rad) * distance,
  };
}

function monstersNear(dim, pos, radius) {
  try {
    return dim.getEntities({ location: pos, maxDistance: radius, families: ["ln_monster"] });
  } catch (err) {
    return [];
  }
}

function igniteGround(dim, pos, radius, blockId) {
  for (let i = 0; i < 8; i++) {
    const dx = Math.round((Math.random() - 0.5) * radius * 2);
    const dz = Math.round((Math.random() - 0.5) * radius * 2);
    try {
      const block = dim.getBlock({ x: Math.floor(pos.x) + dx, y: Math.floor(pos.y), z: Math.floor(pos.z) + dz });
      if (block && block.isAir) block.setType(blockId);
    } catch (err) { }
  }
}

// --- ядро каста -------------------------------------------------------------
export function castById(player, key, free) {
  const spell = SPELL_LIST.find((s) => s.key === key);
  if (!spell) return false;
  const cost = 5 + spell.level * 5;
  if (!free && mana(player) < cost) {
    player.sendMessage("§9Не хватает маны: нужно " + cost + ", есть " + Math.round(mana(player)));
    return false;
  }
  if (!free) addMana(player, -cost);

  const dim = player.dimension;
  const target = frontOf(player, 4);
  const visual = SCHOOL_VISUAL[spell.school] || SCHOOL_VISUAL["аркана"];
  const power = 4 + spell.level * 2;

  try { player.playSound(visual.sound); } catch (err) { }
  puff(dim, visual.particles, target, 8 + spell.level * 3);
  puff(dim, visual.particles, player.location, 6);

  if (spell.kind === "damage") {
    for (const mob of monstersNear(dim, target, 3 + spell.level)) {
      try {
        mob.applyDamage(power, { cause: "magic" });
      } catch (err) {
        try { mob.applyDamage(power); } catch (e) { }
      }
      if (spell.school === "огонь") {
        try { mob.setOnFire(3 + spell.level, true); } catch (err) { }
      }
      if (spell.school === "лёд") {
        try { mob.addEffect("slowness", 60 + spell.level * 20, { amplifier: 2 }); } catch (err) { }
      }
      if (spell.school === "некромантия" || spell.school === "тьма") {
        try { mob.addEffect("wither", 60 + spell.level * 20, { amplifier: 1 }); } catch (err) { }
      }
      if (spell.school === "яд") {
        try { mob.addEffect("poison", 80 + spell.level * 20, { amplifier: 1 }); } catch (err) { }
      }
    }
    if (spell.school === "огонь" && spell.level >= 3) {
      try {
        dim.createExplosion(target, Math.min(3, 0.8 + spell.level * 0.2),
          { breaksBlocks: false, causesFire: spell.level >= 5, allowUnderwater: true });
      } catch (err) { }
      igniteGround(dim, target, 2, "minecraft:fire");
    }
    if (spell.school === "молния" && spell.level >= 3) {
      try { dim.spawnEntity("minecraft:lightning_bolt", target); } catch (err) { }
    }
    if (spell.school === "лёд" && spell.level >= 2) {
      igniteGround(dim, target, 2, "minecraft:frosted_ice");
    }
  } else if (spell.kind === "heal") {
    try {
      player.addEffect("regeneration", 80 + spell.level * 30,
        { amplifier: Math.min(3, 1 + Math.floor(spell.level / 3)) });
    } catch (err) { }
    puff(dim, ["minecraft:heart_particle"], player.location, 10);
  } else if (spell.kind === "buff") {
    try {
      player.addEffect("absorption", 300 + spell.level * 80,
        { amplifier: Math.min(2, Math.floor(spell.level / 3)) });
      player.addEffect("speed", 300 + spell.level * 80, { amplifier: 0 });
    } catch (err) { }
  } else if (spell.kind === "control") {
    for (const mob of monstersNear(dim, target, 4 + spell.level)) {
      try {
        mob.addEffect("slowness", 100 + spell.level * 40, { amplifier: 3 });
        mob.addEffect("weakness", 100 + spell.level * 40, { amplifier: 1 });
      } catch (err) { }
    }
  } else {
    try { player.addEffect("night_vision", 600 + spell.level * 120, { amplifier: 0 }); } catch (err) { }
    if (spell.school === "природа") {
      igniteGround(dim, player.location, 3, "minecraft:grass_block");
    }
  }

  showMana(player);
  player.sendMessage("§d" + spell.name + " §7(" + spell.school + ", " + spell.level + " круг, §9" +
    cost + " маны§7)");
  return true;
}

// --- свитки: учимся, потом кастуем -----------------------------------------
export function useScroll(player, itemId) {
  const entry = SPELLS[itemId];
  if (!entry) return false;
  if (learn(player, entry.key)) {
    player.sendMessage("§aИзучено заклинание: §f" + entry.name + " §7— открывайте §fКнигу заклинаний§7 (Кодекс).");
    try { player.playSound("random.levelup"); } catch (err) { }
    return true;
  }
  castById(player, entry.key, false);
  return true;
}

// --- посохи -----------------------------------------------------------------
export function useStaff(player, itemId) {
  const spellKey = STAFFS[itemId];
  if (!spellKey) return false;
  const now = system.currentTick;
  const last = player.getDynamicProperty("ln:staff_cd");
  if (typeof last === "number" && now - last < 30) {
    player.sendMessage("§7Посох ещё остывает.");
    return true;
  }
  if (castById(player, spellKey, false)) {
    player.setDynamicProperty("ln:staff_cd", now);
  }
  return true;
}

// --- расы -------------------------------------------------------------------
function applyRace(player, raceId) {
  const race = RACES.find((r) => r.id === raceId);
  if (!race) return;
  player.setDynamicProperty(RACE_KEY, raceId);
  player.setDynamicProperty(MANA_KEY, manaMax(player));
  for (const [effect, amp, ticks] of race.effects) {
    try { player.addEffect(effect, ticks || 200000, { amplifier: amp }); } catch (err) { }
  }
  try { player.runCommand("effect @s health_boost 1000000 " + race.health + " true"); } catch (err) { }
  try { player.sendMessage("§6Ваш народ: §f" + race.name + "\n§7" + race.bonus); } catch (err) { }
}

export function ensureRace(player) {
  const cur = player.getDynamicProperty(RACE_KEY);
  if (typeof cur === "string" && cur.length) {
    applyRace(player, cur);
    return;
  }
  const form = new ActionFormData()
    .title("Выбор народа")
    .body("Народ даёт постоянные дары: здоровье, зрение, сопротивление. Выбрать можно один раз.");
  for (const race of RACES) form.button(race.name, undefined);
  form.show(player).then((res) => {
    if (res.canceled || res.selection === undefined) return;
    const race = RACES[res.selection];
    if (race) applyRace(player, race.id);
  }).catch(() => { });
}

export function raceMenu(player) {
  const cur = player.getDynamicProperty(RACE_KEY);
  const race = RACES.find((r) => r.id === cur);
  const body = race
    ? "§6" + race.name + "§r\n" + race.bonus
    : "Народ ещё не выбран.";
  const form = new ActionFormData().title("Расы D&D").body(body);
  for (const r of RACES) form.button(r.name);
  form.button("Выбрать заново");
  form.show(player).then((res) => {
    if (res.canceled || res.selection === undefined) return;
    if (res.selection === RACES.length) {
      player.setDynamicProperty(RACE_KEY, "");
      ensureRace(player);
      return;
    }
    const chosen = RACES[res.selection];
    if (chosen) applyRace(player, chosen.id);
  }).catch(() => { });
}

// --- классы и способности ---------------------------------------------------
export function chooseClass(player) {
  const form = new ActionFormData().title("Выбор класса")
    .body("Класс даёт три способности. Способности открываются в Книге заклинаний.");
  for (const cls of CLASSES) form.button(cls.name + "\n§8" + cls.hint);
  form.show(player).then((res) => {
    if (res.canceled || res.selection === undefined) return;
    const cls = CLASSES[res.selection];
    if (!cls) return;
    player.setDynamicProperty(CLASS_KEY, cls.id);
    try { player.playSound("random.levelup"); } catch (err) { }
    player.sendMessage("§6Класс: §f" + cls.name + "\n§7" + cls.hint);
  }).catch(() => { });
}

function abilityCooldownLeft(player, idx) {
  const key = "ln:cd" + idx;
  const last = player.getDynamicProperty(key);
  if (typeof last !== "number") return 0;
  const left = 20 * 30 - (system.currentTick - last);
  return left > 0 ? Math.ceil(left / 20) : 0;
}

export function useAbility(player, idx) {
  const clsId = player.getDynamicProperty(CLASS_KEY);
  const cls = CLASSES.find((c) => c.id === clsId);
  if (!cls) {
    player.sendMessage("§cСначала выберите класс в Книге заклинаний.");
    return;
  }
  const ability = cls.abilities[idx];
  if (!ability) return;
  const left = abilityCooldownLeft(player, idx);
  if (left > 0) {
    player.sendMessage("§7Способность восстановится через " + left + " с.");
    return;
  }
  if (mana(player) < ability.cost) {
    player.sendMessage("§9Не хватает маны: нужно " + ability.cost);
    return;
  }
  addMana(player, -ability.cost);
  player.setDynamicProperty("ln:cd" + idx, system.currentTick);

  const dim = player.dimension;
  const target = frontOf(player, 3);
  const visual = SCHOOL_VISUAL[ability.school] || SCHOOL_VISUAL["аркана"];
  puff(dim, visual.particles, target, 14);
  try { player.playSound(visual.sound); } catch (err) { }

  if (ability.effect === "damage") {
    for (const mob of monstersNear(dim, target, 4)) {
      try { mob.applyDamage(ability.power); } catch (err) { }
    }
  } else if (ability.effect === "heal") {
    try { player.addEffect("regeneration", 100, { amplifier: 2 }); } catch (err) { }
  } else if (ability.effect === "resist") {
    try { player.addEffect("resistance", 200, { amplifier: 1 }); } catch (err) { }
  } else if (ability.effect === "speed") {
    try { player.addEffect("speed", 200, { amplifier: 1 }); } catch (err) { }
  } else if (ability.effect === "strength") {
    try { player.addEffect("strength", 200, { amplifier: 1 }); } catch (err) { }
  } else if (ability.effect === "invisible") {
    try { player.addEffect("invisibility", 200, { amplifier: 0 }); } catch (err) { }
  } else if (ability.effect === "weakness") {
    for (const mob of monstersNear(dim, target, 8)) {
      try { mob.addEffect("weakness", 200, { amplifier: 1 }); } catch (err) { }
    }
  } else if (ability.effect === "night") {
    try { player.addEffect("night_vision", 600, { amplifier: 0 }); } catch (err) { }
  }
  showMana(player);
  player.sendMessage("§b" + ability.name + " §7— §9" + ability.cost + " маны");
}

// --- книга заклинаний -------------------------------------------------------
export function openBook(player) {
  const spells = knownSpells(player);
  const clsId = player.getDynamicProperty(CLASS_KEY);
  const cls = CLASSES.find((c) => c.id === clsId);
  const raceId = player.getDynamicProperty(RACE_KEY);
  const race = RACES.find((r) => r.id === raceId);

  const body = [
    "§9Мана: " + manaBar(player),
    "§6Народ: §f" + (race ? race.name : "не выбран"),
    "§6Класс: §f" + (cls ? cls.name : "не выбран"),
    "§6Заклинаний изучено: §f" + spells.length + "§7 из " + SPELL_LIST.length,
  ].join("\n");

  const form = new ActionFormData().title("Книга заклинаний").body(body);
  form.button("Заклинания (" + spells.length + ")");
  form.button("Способности класса");
  form.button("Расы D&D");
  form.button("Классы D&D");
  form.button("Режим кошмара: " + (player.getDynamicProperty("ln:horror") === 1 ? "вкл" : "выкл"));
  form.button("Закрыть");
  form.show(player).then((res) => {
    if (res.canceled || res.selection === undefined) return;
    if (res.selection === 0) spellList(player, spells);
    else if (res.selection === 1) abilityList(player, cls);
    else if (res.selection === 2) raceMenu(player);
    else if (res.selection === 3) chooseClass(player);
    else if (res.selection === 4) {
      const on = player.getDynamicProperty("ln:horror") === 1;
      player.setDynamicProperty("ln:horror", on ? 0 : 1);
      player.sendMessage(on ? "§7Режим кошмара выключен." : "§4Режим кошмара включён. Не оглядывайтесь.");
    }
  }).catch(() => { });
}

function spellList(player, spells) {
  if (!spells.length) {
    player.sendMessage("§7Заклинаний нет. Используйте свиток, чтобы его выучить.");
    return;
  }
  const form = new ActionFormData().title("Заклинания")
    .body("Выберите заклинание. Стоимость — 5 + круг × 5 маны.");
  for (const s of spells) {
    form.button(s.name + "\n§8" + s.school + " · " + s.level + " круг · " + (5 + s.level * 5) + " маны");
  }
  form.show(player).then((res) => {
    if (res.canceled || res.selection === undefined) return;
    const s = spells[res.selection];
    if (s) castById(player, s.key, false);
  }).catch(() => { });
}

function abilityList(player, cls) {
  if (!cls) {
    chooseClass(player);
    return;
  }
  const form = new ActionFormData().title("Способности: " + cls.name);
  for (let i = 0; i < cls.abilities.length; i++) {
    const a = cls.abilities[i];
    const left = abilityCooldownLeft(player, i);
    form.button(a.name + "\n§8" + (left ? "откат " + left + " с" : a.cost + " маны"));
  }
  form.show(player).then((res) => {
    if (res.canceled || res.selection === undefined) return;
    useAbility(player, res.selection);
  }).catch(() => { });
}

// --- регенерация маны -------------------------------------------------------
export function magicTick() {
  for (const player of world.getAllPlayers()) {
    try {
      addMana(player, 2);
    } catch (err) { }
  }
}

export function giveBook(player) {
  try {
    const inv = player.getComponent("minecraft:inventory");
    if (inv && inv.container) inv.container.addItem(new ItemStack("ln:codex", 1));
  } catch (err) { }
}
