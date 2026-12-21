// LEGENDS & NIGHTMARES - Alpha 0.9: races, factions, caravans, dungeons.
import { world, system, ItemStack } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";

const RACES = {
  human: {
    name: "Люди", floor: "minecraft:stone_bricks", wall: "minecraft:oak_planks",
    roof: "minecraft:oak_planks", light: "minecraft:lantern",
    residents: ["ln:trader", "ln:guard", "ln:smith", "ln:healer", "ln:builder"],
    market: ["minecraft:barrel", "minecraft:lectern", "minecraft:cartography_table"]
  },
  elf: {
    name: "Эльфы", floor: "minecraft:birch_planks", wall: "minecraft:birch_log",
    roof: "minecraft:oak_leaves", light: "minecraft:lantern",
    residents: ["ln:elf_trader", "ln:elf_guard", "ln:healer"],
    market: ["minecraft:lectern", "minecraft:barrel", "minecraft:brewing_stand"]
  },
  dwarf: {
    name: "Гномы", floor: "minecraft:stone_bricks", wall: "minecraft:stone_bricks",
    roof: "minecraft:deepslate_tiles", light: "minecraft:lantern",
    residents: ["ln:dwarf_smith", "ln:dwarf_guard", "ln:smith"],
    market: ["minecraft:smithing_table", "minecraft:blast_furnace", "minecraft:anvil"]
  },
  orc: {
    name: "Орки", floor: "minecraft:coarse_dirt", wall: "minecraft:oak_log",
    roof: "minecraft:dark_oak_planks", light: "minecraft:campfire",
    residents: ["ln:orc_trader", "ln:orc_guard", "ln:orc_guard"],
    market: ["minecraft:barrel", "minecraft:anvil", "minecraft:crafting_table"]
  },
  goblin: {
    name: "Гоблины", floor: "minecraft:dirt", wall: "minecraft:oak_planks",
    roof: "minecraft:spruce_planks", light: "minecraft:torch",
    residents: ["ln:goblin_trader", "ln:goblin_guard", "ln:alchemist"],
    market: ["minecraft:barrel", "minecraft:crafting_table", "minecraft:cauldron"]
  },
  drow: {
    name: "Дроу", floor: "minecraft:deepslate_tiles", wall: "minecraft:deepslate_bricks",
    roof: "minecraft:deepslate_bricks", light: "minecraft:soul_lantern",
    residents: ["ln:drow_trader", "ln:drow_guard", "ln:alchemist"],
    market: ["minecraft:lectern", "minecraft:brewing_stand", "minecraft:barrel"]
  }
};

const RACE_IDS = Object.keys(RACES);

function setBlock(dim, x, y, z, block) {
  try {
    const b = dim.getBlock({ x: Math.floor(x), y: Math.floor(y), z: Math.floor(z) });
    if (b) { b.setType(block); return 1; }
  } catch (err) { }
  return 0;
}

function buildSettlement(dim, origin, race) {
  const cfg = RACES[race];
  let placed = 0;
  const ox = Math.floor(origin.x), oy = Math.floor(origin.y), oz = Math.floor(origin.z);

  for (let x = -5; x <= 5; x++) {
    for (let z = -5; z <= 5; z++) {
      placed += setBlock(dim, ox + x, oy - 1, oz + z, cfg.floor);
      for (let y = 0; y <= 2; y++) {
        const edge = Math.abs(x) === 5 || Math.abs(z) === 5;
        if (!edge) continue;
        if (z === -5 && Math.abs(x) <= 1) continue;
        placed += setBlock(dim, ox + x, oy + y, oz + z, cfg.wall);
      }
    }
  }

  for (let x = -2; x <= 2; x++) {
    for (let z = -2; z <= 2; z++) {
      const edge = Math.abs(x) === 2 || Math.abs(z) === 2;
      placed += setBlock(dim, ox + x, oy - 1, oz + z, cfg.floor);
      if (edge) {
        placed += setBlock(dim, ox + x, oy, oz + z, cfg.wall);
        placed += setBlock(dim, ox + x, oy + 1, oz + z, cfg.wall);
      }
      placed += setBlock(dim, ox + x, oy + 3, oz + z, cfg.roof);
    }
  }

  for (const c of [[-5, -5], [5, -5], [-5, 5], [5, 5]]) {
    placed += setBlock(dim, ox + c[0], oy + 1, oz + c[1], cfg.light);
  }
  placed += setBlock(dim, ox, oy + 2, oz, cfg.light);

  // gate bell, path, watchtower and decor
  placed += setBlock(dim, ox, oy + 2, oz - 5, "minecraft:bell");
  for (let i = -5; i <= 5; i++) {
    placed += setBlock(dim, ox + i, oy - 1, oz, "minecraft:gravel");
    placed += setBlock(dim, ox, oy - 1, oz + i, "minecraft:gravel");
  }
  for (let y = 1; y <= 3; y++) {
    for (let x = -1; x <= 1; x++) {
      for (let z = -1; z <= 1; z++) {
        const wall = Math.abs(x) === 1 || Math.abs(z) === 1;
        placed += setBlock(dim, ox + 4 + x, oy + y, oz + 4 + z, wall ? cfg.wall : "minecraft:air");
      }
    }
  }
  placed += setBlock(dim, ox + 4, oy + 4, oz + 4, cfg.roof);
  placed += setBlock(dim, ox + 4, oy + 5, oz + 4, cfg.light);
  for (const c of [[-5, -5], [5, -5], [5, 5]]) {
    placed += setBlock(dim, ox + c[0], oy, oz + c[1], "minecraft:flower_pot");
  }
  placed += setBlock(dim, ox - 4, oy, oz + 4, "minecraft:campfire");

  const stalls = [[-3, 0], [3, 0], [0, 3]];
  stalls.forEach((pos, i) => {
    placed += setBlock(dim, ox + pos[0], oy - 1, oz + pos[1], cfg.market[i % cfg.market.length]);
  });
  return placed;
}

function populateRace(dim, origin, race) {
  const cfg = RACES[race];
  let made = 0;
  cfg.residents.forEach((id, i) => {
    try {
      const a = (i / cfg.residents.length) * Math.PI * 2;
      dim.spawnEntity(id, {
        x: origin.x + Math.cos(a) * 3, y: origin.y + 1, z: origin.z + Math.sin(a) * 3
      });
      made += 1;
    } catch (err) { }
  });
  return made;
}

function registerSettlement(origin, race) {
  try {
    const raw = world.getDynamicProperty("ln:settlements");
    const list = typeof raw === "string" && raw.length > 1 ? JSON.parse(raw) : [];
    list.push({ x: origin.x, y: origin.y, z: origin.z, p: 20, conv: 1, site: 0, raid: 0, race });
    world.setDynamicProperty("ln:settlements", JSON.stringify(list.slice(0, 24)));
  } catch (err) { }
}

export function charterMenu(player) {
  const form = new ActionFormData()
    .title("Устав поселения")
    .body("Выберите народ, который построит поселение:");
  for (const id of RACE_IDS) form.button(RACES[id].name);
  form.button("Отмена");
  form.show(player).then((res) => {
    if (res.canceled || res.selection >= RACE_IDS.length) return;
    const race = RACE_IDS[res.selection];
    system.run(() => {
      try {
        const dim = player.dimension;
        const origin = { x: Math.floor(player.location.x), y: Math.floor(player.location.y), z: Math.floor(player.location.z) };
        const placed = buildSettlement(dim, origin, race);
        const made = populateRace(dim, origin, race);
        registerSettlement(origin, race);
        player.sendMessage(`§6Поселение народа «${RACES[race].name}» основано:§r блоков ${placed}, жителей ${made}.`);
        player.playSound("random.levelup");
        try { player.runCommand("clear @s ln:settlement_charter 1"); } catch (err) { }
      } catch (err) {
        player.sendMessage("§cНе удалось построить поселение: " + err);
      }
    });
  });
}

// --- factions ---------------------------------------------------------------
const FACTIONS = ["human", "elf", "dwarf", "orc", "goblin", "drow"];

export function rep(player, faction) {
  try {
    const v = player.getDynamicProperty("ln:rep_" + faction);
    return typeof v === "number" ? v : 0;
  } catch (err) { return 0; }
}

export function addRep(player, faction, delta) {
  if (FACTIONS.indexOf(faction) < 0) return;
  const value = Math.max(-100, Math.min(100, rep(player, faction) + delta));
  try { player.setDynamicProperty("ln:rep_" + faction, value); } catch (err) { }
}

export function factionsText(player) {
  const lines = ["§6Отношения с народами§r"];
  for (const f of FACTIONS) {
    const v = rep(player, f);
    const mark = v >= 50 ? "§aсоюзники" : v >= 10 ? "§aдружелюбны" : v > -10 ? "§7нейтральны" : v > -50 ? "§eнасторожены" : "§cвраждебны";
    lines.push(`${RACES[f].name}: ${v} (${mark}§r)`);
  }
  return lines.join("\n");
}

export function factionOfNpc(typeId) {
  if (typeId.startsWith("ln:elf_")) return "elf";
  if (typeId.startsWith("ln:dwarf_")) return "dwarf";
  if (typeId.startsWith("ln:orc_")) return "orc";
  if (typeId.startsWith("ln:goblin_")) return "goblin";
  if (typeId.startsWith("ln:drow_")) return "drow";
  const human = ["ln:trader", "ln:guard", "ln:smith", "ln:alchemist", "ln:healer",
    "ln:builder", "ln:captain", "ln:guild_master"];
  return human.indexOf(typeId) >= 0 ? "human" : null;
}

world.afterEvents.entityHitEntity.subscribe((ev) => {
  try {
    const attacker = ev.damagingEntity;
    const victim = ev.hitEntity;
    if (!attacker || !victim || attacker.typeId !== "minecraft:player") return;
    const faction = factionOfNpc(victim.typeId);
    if (!faction) return;
    addRep(attacker, faction, -2);
    attacker.sendMessage(`§c${RACES[faction].name} запомнят это.`);
  } catch (err) { }
});

// --- caravans ---------------------------------------------------------------
let caravanTimer = 0;

export function caravanTick() {
  caravanTimer += 1;
  if (caravanTimer < 240) return;
  caravanTimer = 0;
  try {
    const raw = world.getDynamicProperty("ln:settlements");
    const list = typeof raw === "string" && raw.length > 1 ? JSON.parse(raw) : [];
    if (list.length < 2) return;
    const a = list[0];
    const b = list[1];
    const player = world.getAllPlayers()[0];
    if (!player) return;
    const dim = player.dimension;
    const dx = b.x - a.x;
    const dz = b.z - a.z;
    const len = Math.sqrt(dx * dx + dz * dz);
    if (len < 24 || len > 300) return;
    const sx = dx / len;
    const sz = dz / len;
    const party = ["ln:trader", "ln:guard", "ln:guard"];
    for (let i = 0; i < party.length; i++) {
      const e = dim.spawnEntity(party[i], {
        x: a.x + sx * 3 + i, y: a.y + 1, z: a.z + sz * 3 + i
      });
      startMarch(e, b, sx, sz, len);
    }
    player.sendMessage("§6Караван вышел из поселения.");
  } catch (err) { }
}

const marching = [];

function startMarch(entity, target, sx, sz, len) {
  marching.push({ entity, target, sx, sz, left: Math.floor(len) });
}

system.runInterval(() => {
  for (let i = marching.length - 1; i >= 0; i--) {
    const m = marching[i];
    try {
      if (m.left <= 0) {
        m.target.p = Math.min(100, (m.target.p || 0) + 6);
        try {
          world.setDynamicProperty("ln:settlements",
            JSON.stringify(JSON.parse(world.getDynamicProperty("ln:settlements") || "[]")));
        } catch (err) { }
        marching.splice(i, 1);
        continue;
      }
      const loc = m.entity.location;
      m.entity.teleport({ x: loc.x + m.sx, y: loc.y, z: loc.z + m.sz });
      m.left -= 1;
    } catch (err) {
      marching.splice(i, 1);
    }
  }
}, 20);

// --- dungeons ---------------------------------------------------------------
const DUNGEON_LOOT = [
  ["ln:coin", 12], ["ln:ancient_coin", 2], ["ln:rune_shard", 3],
  ["ln:arcane_crystal", 2], ["ln:scroll_fireball", 1],
  ["ln:potion_greater_healing", 2], ["ln:mithril_ingot", 2],
  ["ln:sword_plus1", 1], ["ln:amulet_health", 1], ["ln:golem_core", 1]
];

export function dungeonRun(player) {
  system.run(() => {
    try {
      const dim = player.dimension;
      const ox = Math.floor(player.location.x);
      const oy = Math.floor(player.location.y);
      const oz = Math.floor(player.location.z) + 12;
      let placed = 0;

      for (let step = 0; step < 8; step++) {
        for (let x = -1; x <= 1; x++) {
          placed += setBlock(dim, ox + x, oy - step, oz - step, "minecraft:air");
          placed += setBlock(dim, ox + x, oy - step + 1, oz - step, "minecraft:air");
          placed += setBlock(dim, ox + x, oy - step - 1, oz - step, "minecraft:stone_bricks");
        }
      }

      const cy = oy - 9;
      const cz = oz - 9;
      for (let x = -5; x <= 5; x++) {
        for (let z = -5; z <= 5; z++) {
          placed += setBlock(dim, ox + x, cy - 1, cz + z, "minecraft:stone_bricks");
          placed += setBlock(dim, ox + x, cy + 4, cz + z, "minecraft:stone_bricks");
          const edge = Math.abs(x) === 5 || Math.abs(z) === 5;
          if (edge) {
            for (let y = 0; y <= 3; y++) {
              placed += setBlock(dim, ox + x, cy + y, cz + z, "minecraft:cracked_stone_bricks");
            }
          } else {
            for (let y = 0; y <= 3; y++) placed += setBlock(dim, ox + x, cy + y, cz + z, "minecraft:air");
          }
        }
      }

      const chests = [[-4, -4], [4, 4], [4, -4]];
      for (const c of chests) {
        placed += setBlock(dim, ox + c[0], cy, cz + c[1], "minecraft:chest");
        try {
          const block = dim.getBlock({ x: ox + c[0], y: cy, z: cz + c[1] });
          const inv = block.getComponent("minecraft:inventory");
          if (inv && inv.container) {
            for (let i = 0; i < 4; i++) {
              const pick = DUNGEON_LOOT[Math.floor(Math.random() * DUNGEON_LOOT.length)];
              inv.container.addItem(new ItemStack(pick[0], Math.max(1, Math.floor(pick[1] / 2))));
            }
          }
        } catch (err) { }
      }

      const mobs = ["ln:skeleton_knight", "ln:skeleton_knight", "ln:ghoul", "ln:ghoul",
        "ln:specter", "ln:mummy"];
      for (const id of mobs) {
        try {
          dim.spawnEntity(id, {
            x: ox + (Math.random() * 6 - 3), y: cy + 1, z: cz + (Math.random() * 6 - 3)
          });
        } catch (err) { }
      }
      try {
        dim.spawnEntity("ln:lich", { x: ox, y: cy + 1, z: cz + 3 });
      } catch (err) { }

      player.sendMessage(`§5Склеп открыт:§r блоков ${placed}. Внизу ждут лич и его слуги.`);
      player.playSound("ambient.cave");
      try { player.runCommand("clear @s ln:dungeon_map 1"); } catch (err) { }
    } catch (err) {
      player.sendMessage("§cНе удалось открыть склеп: " + err);
    }
  });
}
