// LEGENDS & NIGHTMARES - Alpha 0.7: settlements, raids, builders, patrols,
// NPC dialogue and boss phases. Loaded from main.js as a side-effect module.
import { world, system } from "@minecraft/server";
import { ActionFormData } from "@minecraft/server-ui";
import { addRep, factionOfNpc } from "./factions.js";

const NPC_IDS = [
  "ln:trader", "ln:guard", "ln:guild_master", "ln:smith", "ln:alchemist",
  "ln:healer", "ln:builder", "ln:captain"
];

const NPC_TITLES = {
  "ln:trader": "Странствующий торговец",
  "ln:guard": "Стражник",
  "ln:guild_master": "Мастер гильдии",
  "ln:smith": "Кузнец",
  "ln:alchemist": "Алхимик",
  "ln:healer": "Лекарь",
  "ln:builder": "Строитель",
  "ln:captain": "Капитан стражи"
};

const NPC_LINES = [
  "Дороги нынче неспокойные. Держите меч под рукой.",
  "Слыхал, в подземельях видели кости в доспехах.",
  "Гильдия платит за головы чудовищ. Загляните к мастеру.",
  "Ночью лучше не выходить за частокол.",
  "Кузнец говорит, мифрил опять подорожал.",
  "Говорят, лич вернулся в свои катакомбы.",
  "Хороший клинок стоит монет, но жизнь дороже.",
  "Раньше на этом месте была деревня. Теперь пепел.",
  "Слышал вой в холмах. Оборотень, не иначе.",
  "Строители латают стену, но рук не хватает."
];

const BOSS_TYPES = ["ln:lich", "ln:golem", "ln:demon_lord", "ln:wyrm"];
const BOSS_NAME = {
  "ln:lich": "Древний лич",
  "ln:golem": "Пепельный голем",
  "ln:demon_lord": "Владыка Бездны",
  "ln:wyrm": "Пепельный Вирм"
};

const BUILD_PLAN = [];
for (let i = 0; i < 12; i++) {
  const a = (i / 12) * Math.PI * 2;
  BUILD_PLAN.push({ x: Math.cos(a) * 8, y: 0, z: Math.sin(a) * 8, block: "minecraft:oak_fence" });
}
for (const c of [[8, 8], [-8, 8], [8, -8], [-8, -8]]) {
  BUILD_PLAN.push({ x: c[0], y: 1, z: c[1], block: "minecraft:lantern" });
}

const settlements = [];
const patrols = [];
const bossPhase = new Map();
let loaded = false;

function loadSettlements() {
  if (loaded) return;
  loaded = true;
  try {
    const raw = world.getDynamicProperty("ln:settlements");
    if (typeof raw === "string" && raw.length > 1) {
      for (const s of JSON.parse(raw)) settlements.push(s);
    }
  } catch (err) { }
}

function saveSettlements() {
  try {
    world.setDynamicProperty("ln:settlements", JSON.stringify(settlements.slice(0, 24)));
  } catch (err) { }
}

function nearestSettlement(loc, maxDist) {
  let best;
  let bestD = maxDist * maxDist;
  for (const s of settlements) {
    const dx = s.x - loc.x;
    const dz = s.z - loc.z;
    const d = dx * dx + dz * dz;
    if (d < bestD) { bestD = d; best = s; }
  }
  return best;
}

function tellNear(dim, loc, radius, text) {
  for (const p of world.getAllPlayers()) {
    if (p.dimension.id !== dim.id) continue;
    const dx = p.location.x - loc.x;
    const dz = p.location.z - loc.z;
    if (dx * dx + dz * dz <= radius * radius) p.sendMessage(text);
  }
}

function playerNear(dim, loc, radius) {
  for (const p of world.getAllPlayers()) {
    if (p.dimension.id !== dim.id) continue;
    const dx = p.location.x - loc.x;
    const dz = p.location.z - loc.z;
    if (dx * dx + dz * dz <= radius * radius) return p;
  }
  return undefined;
}

function discoverSettlements() {
  loadSettlements();
  for (const player of world.getAllPlayers()) {
    try {
      const villagers = player.dimension.getEntities({
        location: player.location, maxDistance: 48, type: "minecraft:villager_v2"
      });
      if (villagers.length < 3) continue;
      let sx = 0, sy = 0, sz = 0;
      for (const v of villagers) { sx += v.location.x; sy += v.location.y; sz += v.location.z; }
      const center = { x: sx / villagers.length, y: sy / villagers.length, z: sz / villagers.length };
      const known = nearestSettlement(center, 40);
      if (known) {
        known.p = Math.min(100, (known.p || 0) + 1);
        known.pop = villagers.length;
      } else if (settlements.length < 12) {
        const fresh = { x: center.x, y: center.y, z: center.z, p: 5, pop: villagers.length, raid: 0, site: 0, conv: 0 };
        settlements.push(fresh);
        saveSettlements();
        tellNear(player.dimension, center, 64, "§6Новое поселение взято под опеку гильдии.");
        try { convertSettlement(fresh, player); } catch (err) { }
      }
    } catch (err) { }
  }
}

function maintainGuards() {
  for (const player of world.getAllPlayers()) {
    const s = nearestSettlement(player.location, 80);
    if (!s) continue;
    try {
      const guards = player.dimension.getEntities({
        location: { x: s.x, y: s.y, z: s.z }, maxDistance: 28, type: "ln:guard"
      });
      if (guards.length >= 3) continue;
      const angle = Math.random() * Math.PI * 2;
      player.dimension.spawnEntity("ln:guard", {
        x: s.x + Math.cos(angle) * 8, y: s.y + 1, z: s.z + Math.sin(angle) * 8
      });
    } catch (err) { }
  }
}

function startRaid() {
  const now = system.currentTick;
  for (const s of settlements) {
    if (now - (s.raid || 0) < 6000) continue;
    const watcher = playerNear({ id: "minecraft:overworld" }, s, 60);
    if (!watcher) continue;
    s.raid = now;
    const count = Math.min(6, 2 + Math.floor((s.p || 0) / 20));
    const pool = (s.p || 0) > 40
      ? ["ln:skeleton_knight", "ln:werewolf", "ln:demon"]
      : ["ln:skeleton_knight", "ln:shadow_hunter"];
    let spawned = 0;
    for (let i = 0; i < count; i++) {
      try {
        const angle = Math.random() * Math.PI * 2;
        const dist = 22 + Math.random() * 8;
        watcher.dimension.spawnEntity(pool[i % pool.length], {
          x: s.x + Math.cos(angle) * dist, y: s.y + 1, z: s.z + Math.sin(angle) * dist
        });
        spawned += 1;
      } catch (err) { }
    }
    if (spawned > 0) {
      tellNear(watcher.dimension, s, 70,
        `§4Рейд! §rНа поселение идут чудовища (${spawned}). Защитите жителей.`);
      watcher.playSound("mob.raid.horn");
      saveSettlements();
    }
  }
}

function startBuild(s) {
  if (s.site) return;
  s.site = 1;
  saveSettlements();
  const watcher = playerNear({ id: "minecraft:overworld" }, s, 64);
  if (watcher) {
    watcher.sendMessage("§6Строители начали укреплять поселение: частокол и фонари.");
  }
}

function runBuilder(s) {
  const watcher = playerNear({ id: "minecraft:overworld" }, s, 64);
  if (!watcher) return;
  if ((s.p || 0) < 10) return;
  const step = BUILD_PLAN[s.site - 1];
  if (!step) { s.site = 0; saveSettlements(); return; }
  const dim = watcher.dimension;
  const pos = {
    x: Math.floor(s.x + step.x), y: Math.floor(s.y + step.y), z: Math.floor(s.z + step.z)
  };
  try {
    const block = dim.getBlock(pos);
    if (block && block.typeId === "minecraft:air") {
      block.setType(step.block);
      dim.spawnParticle("minecraft:basic_crit_particle",
        { x: pos.x + 0.5, y: pos.y + 1, z: pos.z + 0.5 });
    }
  } catch (err) { }
  s.site += 1;
  if (s.site > BUILD_PLAN.length) s.site = 0;
  saveSettlements();
}

function dispatchPatrol() {
  if (settlements.length < 2) return;
  const from = settlements[0];
  const to = settlements[1];
  const starter = world.getAllPlayers()[0];
  if (!starter) return;
  const dim = starter.dimension;
  const dx = to.x - from.x;
  const dz = to.z - from.z;
  const len = Math.sqrt(dx * dx + dz * dz);
  if (len < 24 || len > 400) return;
  const stepX = dx / len;
  const stepZ = dz / len;
  let sent = 0;
  for (let i = 0; i < 2; i++) {
    try {
      const e = dim.spawnEntity("ln:guard", {
        x: from.x + stepX * 4 + i, y: from.y + 1, z: from.z + stepZ * 4 + i
      });
      patrols.push({ entity: e, target: to, stepX, stepZ, left: Math.floor(len) });
      sent += 1;
    } catch (err) { }
  }
  if (sent > 0) {
    tellNear(dim, from, 70, "§6Патруль вышел из поселения на помощь соседям.");
  }
}

function marchPatrols() {
  for (let i = patrols.length - 1; i >= 0; i--) {
    const p = patrols[i];
    try {
      if (p.left <= 0) {
        p.target.p = Math.min(100, (p.target.p || 0) + 5);
        saveSettlements();
        patrols.splice(i, 1);
        continue;
      }
      const loc = p.entity.location;
      p.entity.teleport({ x: loc.x + p.stepX, y: loc.y, z: loc.z + p.stepZ });
      p.left -= 1;
    } catch (err) {
      patrols.splice(i, 1);
    }
  }
}

function bossPhases() {
  const players = world.getAllPlayers();
  if (!players.length) return;
  for (const player of players) {
    let bosses = [];
    try {
      bosses = player.dimension.getEntities({
        location: player.location, maxDistance: 64, families: ["ln_boss"]
      });
    } catch (err) { continue; }
    for (const b of bosses) {
      if (BOSS_TYPES.indexOf(b.typeId) < 0) continue;
      {
        try {
          const hp = b.getComponent("minecraft:health");
          if (!hp || !hp.effectiveMax) continue;
          const ratio = hp.currentValue / hp.effectiveMax;
          const phase = bossPhase.get(b.id) || 1;
          if (ratio <= 0.33 && phase < 3) {
            bossPhase.set(b.id, 3);
            b.triggerEvent("ln:phase3");
            try { b.addEffect("speed", 400, { amplifier: 0 }); } catch (err) { }
            for (let i = 0; i < 14; i++) {
              const a = (Math.PI * 2 * i) / 14;
              try {
                player.dimension.spawnParticle("ln:magic_fire", {
                  x: b.location.x + Math.cos(a) * 1.4,
                  y: b.location.y + 1.2,
                  z: b.location.z + Math.sin(a) * 1.4,
                });
              } catch (err) { }
            }
            tellNear(player.dimension, b.location, 40,
              `§4${BOSS_NAME[type]} впадает в бешенство!`);
            player.playSound("mob.enderdragon.growl");
          } else if (ratio <= 0.66 && phase < 2) {
            bossPhase.set(b.id, 2);
            b.triggerEvent("ln:phase2");
            for (let i = 0; i < 14; i++) {
              const a = (Math.PI * 2 * i) / 14;
              try {
                player.dimension.spawnParticle("ln:magic_fire", {
                  x: b.location.x + Math.cos(a) * 1.4,
                  y: b.location.y + 1.2,
                  z: b.location.z + Math.sin(a) * 1.4,
                });
              } catch (err) { }
            }
            tellNear(player.dimension, b.location, 40,
              `§c${BOSS_NAME[type]} переходит во вторую фазу.`);
            player.playSound("mob.warden.roar");
          }
        } catch (err) { }
      }
    }
  }
}

function dialogue(player, entity) {
  const title = NPC_TITLES[entity.typeId] || "Житель";
  const line = NPC_LINES[Math.floor(Math.random() * NPC_LINES.length)];
  let honor = 0;
  try {
    const v = player.getDynamicProperty("ln:honor");
    if (typeof v === "number") honor = v;
  } catch (err) { }
  const faction = factionOfNpc(entity.typeId);
  if (faction) addRep(player, faction, 1);
  const greet = honor >= 20
    ? "§6Вас здесь знают и уважают."
    : honor > 0 ? "§7Вас уже приметили." : "§7Вы здесь новичок.";

  new ActionFormData()
    .title(title)
    .body(`${greet}\n\n§f«${line}»`)
    .button("О поселении")
    .button("Слух о землях")
    .button("Закрыть")
    .show(player)
    .then((res) => {
      if (res.canceled) return;
      if (res.selection === 0) {
        const s = nearestSettlement(entity.location, 80);
        const text = s
          ? `§6Поселение§r\nПроцветание: ${s.p || 0}/100\nЖителей рядом: ${s.pop || "?"}\n` +
            `Стройка: ${s.site ? "идёт" : "не начата"}\nРейд: ${s.raid ? "был" : "не было"}`
          : "§7Поблизости нет поселений под опекой гильдии.";
        new ActionFormData().title(title).body(text).button("Понятно").show(player);
        return;
      }
      if (res.selection === 1) {
        const rumor = NPC_LINES[Math.floor(Math.random() * NPC_LINES.length)];
        new ActionFormData().title("Слухи").body(`§f«${rumor}»`).button("Спасибо").show(player);
      }
    });
}

world.afterEvents.playerInteractWithEntity.subscribe((ev) => {
  const player = ev.player;
  const target = ev.target;
  if (!player || !target) return;
  if (NPC_IDS.indexOf(target.typeId) < 0) return;
  system.run(() => {
    try { dialogue(player, target); } catch (err) { }
  });
});

let tick = 0;
let cleanCursor = 0;

system.runInterval(() => {
  if (!world.getAllPlayers().length) return;
  tick += 1;

  if (tick % 2 === 0) {
    try { marchPatrols(); } catch (err) { }
    if (Math.random() < 0.02) { try { dispatchPatrol(); } catch (err) { } }
  }
  if (tick % 4 === 0) {
    for (const s of settlements) {
      try {
        if (s.site) runBuilder(s);
        else if ((s.p || 0) >= 10 && Math.random() < 0.3) startBuild(s);
      } catch (err) { }
    }
  }
  if (tick % 8 === 0) {
    try { discoverSettlements(); } catch (err) { }
    try { bossPhases(); } catch (err) { }
  }
  if (tick % 12 === 0) {
    try { maintainGuards(); } catch (err) { }
    try { startRaid(); } catch (err) { }
  }
  if (tick % 20 === 0 && settlements.length) {
    const s = settlements[cleanCursor % settlements.length];
    cleanCursor += 1;
    try { if (s.conv) keepSettlementClean(s); } catch (err) { }
  }
}, 50);

// ===== Alpha 0.8: замена жителей, рынки, новые поселения =====

const RESIDENTS = ["ln:trader", "ln:guard", "ln:builder", "ln:smith", "ln:alchemist", "ln:healer"];
const MARKET = [
  { x: -3, y: 0, z: 0, block: "minecraft:barrel" },
  { x: -3, y: 0, z: 1, block: "minecraft:barrel" },
  { x: 3, y: 0, z: 0, block: "minecraft:cartography_table" },
  { x: 3, y: 0, z: 1, block: "minecraft:lectern" },
  { x: 0, y: 0, z: -3, block: "minecraft:smithing_table" },
  { x: 1, y: 0, z: -3, block: "minecraft:brewing_stand" },
  { x: -3, y: 1, z: 0, block: "minecraft:lantern" },
  { x: 3, y: 1, z: 0, block: "minecraft:lantern" },
  { x: 0, y: 1, z: -3, block: "minecraft:lantern" }
];

function removeVanillaVillagers(dim, center, radius) {
  let removed = 0;
  try {
    const list = dim.getEntities({
      location: { x: center.x, y: center.y, z: center.z }, maxDistance: radius,
      type: "minecraft:villager_v2"
    });
    for (const v of list) {
      try { v.remove(); removed += 1; }
      catch (err) { try { v.kill(); removed += 1; } catch (e2) { } }
    }
  } catch (err) { }
  return removed;
}

function buildMarket(dim, s) {
  let placed = 0;
  for (const part of MARKET) {
    try {
      const block = dim.getBlock({ x: Math.floor(s.x + part.x), y: Math.floor(s.y + part.y), z: Math.floor(s.z + part.z) });
      if (block) { block.setType(part.block); placed += 1; }
    } catch (err) { }
  }
  return placed;
}

function populate(dim, s, count) {
  let made = 0;
  for (let i = 0; i < count; i++) {
    try {
      const a = (i / count) * Math.PI * 2;
      const id = RESIDENTS[i % RESIDENTS.length];
      dim.spawnEntity(id, { x: s.x + Math.cos(a) * 5, y: s.y + 1, z: s.z + Math.sin(a) * 5 });
      made += 1;
    } catch (err) { }
  }
  return made;
}

function convertSettlement(s, player) {
  if (s.conv) return;
  s.conv = 1;
  const dim = player.dimension;
  const removed = removeVanillaVillagers(dim, s, 34);
  const market = buildMarket(dim, s);
  const made = populate(dim, s, 6);
  try {
    dim.spawnEntity("ln:captain", { x: s.x + 4, y: s.y + 1, z: s.z + 4 });
    dim.spawnEntity("ln:guild_master", { x: s.x - 4, y: s.y + 1, z: s.z - 4 });
  } catch (err) { }
  saveSettlements();
  player.sendMessage(`§6Поселение перешло под руку гильдии:§r жителей заменено ${removed}, ` +
    `новых поселенцев ${made}, торговых мест ${market}.`);
  player.playSound("random.levelup");
}

function keepSettlementClean(s) {
  const watcher = playerNear({ id: "minecraft:overworld" }, s, 48);
  if (!watcher) return;
  const dim = watcher.dimension;
  if (Math.random() < 0.5) removeVanillaVillagers(dim, s, 28);
  try {
    const npcs = dim.getEntities({
      location: { x: s.x, y: s.y, z: s.z }, maxDistance: 30,
      families: ["ln_npc"]
    });
    if (npcs.length < 4) populate(dim, s, 4 - npcs.length);
  } catch (err) { }
}

const OUTPOST_WALL = [];
for (let i = -4; i <= 4; i++) {
  OUTPOST_WALL.push({ x: i, y: 0, z: -4, block: "minecraft:oak_fence" });
  OUTPOST_WALL.push({ x: i, y: 0, z: 4, block: "minecraft:oak_fence" });
  if (i !== 0) {
    OUTPOST_WALL.push({ x: -4, y: 0, z: i, block: "minecraft:oak_fence" });
    OUTPOST_WALL.push({ x: 4, y: 0, z: i, block: "minecraft:oak_fence" });
  }
  OUTPOST_WALL.push({ x: i, y: 1, z: -4, block: i % 3 === 0 ? "minecraft:lantern" : "minecraft:air" });
}
for (let i = -2; i <= 2; i++) {
  for (let j = -2; j <= 2; j++) {
    OUTPOST_WALL.push({ x: i, y: 0, z: j, block: "minecraft:stone_bricks" });
    if (Math.abs(i) === 2 || Math.abs(j) === 2) {
      OUTPOST_WALL.push({ x: i, y: 1, z: j, block: "minecraft:oak_planks" });
      OUTPOST_WALL.push({ x: i, y: 2, z: j, block: "minecraft:oak_planks" });
    }
  }
}
OUTPOST_WALL.push({ x: 0, y: 3, z: 0, block: "minecraft:lantern" });

export function foundOutpost(player) {
  const loc = player.location;
  const dim = player.dimension;
  const s = { x: Math.floor(loc.x), y: Math.floor(loc.y), z: Math.floor(loc.z), p: 20, conv: 1, site: 0, raid: 0 };
  let placed = 0;
  for (const part of OUTPOST_WALL) {
    try {
      const block = dim.getBlock({ x: s.x + part.x, y: s.y + part.y, z: s.z + part.z });
      if (block) { if (part.block === "minecraft:air") continue; block.setType(part.block); placed += 1; }
    } catch (err) { }
  }
  settlements.push(s);
  saveSettlements();
  const made = populate(dim, s, 4);
  try { dim.spawnEntity("ln:captain", { x: s.x + 2, y: s.y + 1, z: s.z + 2 }); } catch (err) { }
  player.sendMessage(`§6Основано поселение LEGENDS & NIGHTMARES:§r блоков ${placed}, поселенцев ${made}.`);
  player.playSound("random.levelup");
}

// ===== Alpha 1.1: осады с разрушением стен и атмосферные частицы =====

const SIEGE_WOOD = ["minecraft:oak_fence", "minecraft:oak_planks", "minecraft:spruce_planks",
  "minecraft:birch_planks", "minecraft:dark_oak_planks", "minecraft:oak_log",
  "minecraft:birch_log", "minecraft:wooden_gate_parts", "minecraft:lantern"];

function siegeTick() {
  const now = system.currentTick;
  for (const s of settlements) {
    if (now - (s.siege || 0) < 9000) continue;
    const watcher = playerNear({ id: "minecraft:overworld" }, s, 60);
    if (!watcher) continue;
    let mobs = 0;
    const dim = watcher.dimension;
    const wave = 4 + Math.min(6, Math.floor((s.p || 0) / 15));
    for (let i = 0; i < wave; i++) {
      try {
        const a = (i / wave) * Math.PI * 2;
        const id = (s.p || 0) > 50 ? "ln:orc_guard" : (i % 3 === 0 ? "ln:werewolf" : "ln:skeleton_knight");
        dim.spawnEntity(id, {
          x: s.x + Math.cos(a) * 18, y: s.y + 1, z: s.z + Math.sin(a) * 18
        });
        mobs += 1;
      } catch (err) { }
    }
    s.siege = now;
    s.siegeMonsters = mobs;
    saveSettlements();
    tellNear(dim, s, 70, `§4ОСАДА! §rПоселение атакуют (${mobs}). Стены не выдержат долго.`);
    watcher.playSound("mob.raid.horn");
  }
}

function siegeActive() {
  const now = system.currentTick;
  for (const s of settlements) {
    if (s.siege && now - s.siege < 3600) return true;
  }
  return false;
}

function breachWalls() {
  if (!siegeActive()) return;
  for (const player of world.getAllPlayers()) {
    const dim = player.dimension;
    let mobs = [];
    try {
      mobs = dim.getEntities({
        location: player.location, maxDistance: 40, families: ["ln_monster"]
      });
    } catch (err) { continue; }
    if (mobs.length > 10) mobs = mobs.slice(0, 10);
    for (const m of mobs) {
      if (Math.random() > 0.25) continue;
      const loc = m.location;
      const bx = Math.floor(loc.x) + (Math.floor(Math.random() * 3) - 1);
      const by = Math.floor(loc.y) + (Math.floor(Math.random() * 2) - 1);
      const bz = Math.floor(loc.z) + (Math.floor(Math.random() * 3) - 1);
      try {
        const block = dim.getBlock({ x: bx, y: by, z: bz });
        if (!block) continue;
        if (SIEGE_WOOD.indexOf(block.typeId) < 0) continue;
        dim.spawnParticle("ln:spark", { x: bx + 0.5, y: by + 0.5, z: bz + 0.5 });
        try { dim.playSound("dig.wood", { x: bx, y: by, z: bz }); } catch (err) { }
        block.setType("minecraft:air");
      } catch (err) { }
    }
  }
}

function atmosphere() {
  for (const player of world.getAllPlayers()) {
    try {
      const dim = player.dimension;
      const loc = player.location;
      const night = world.getTimeOfDay ? world.getTimeOfDay() : 0;
      if (dim.id === "minecraft:nether") {
        dim.spawnParticle("ln:ash", { x: loc.x, y: loc.y + 2, z: loc.z });
        continue;
      }
      const misty = (night >= 22000 || night <= 2000) || (night >= 11500 && night <= 13500);
      if (misty) {
        for (let i = 0; i < 2; i++) {
          const dx = (Math.random() - 0.5) * 10;
          const dz = (Math.random() - 0.5) * 10;
          dim.spawnParticle("ln:mist", { x: loc.x + dx, y: loc.y + 0.4, z: loc.z + dz });
        }
      }
      if (night >= 13000 && night <= 23000) {
        dim.spawnParticle("ln:firefly", { x: loc.x, y: loc.y + 1.4, z: loc.z });
      } else if (Math.random() < 0.35) {
        dim.spawnParticle("ln:dust", { x: loc.x, y: loc.y + 1, z: loc.z });
      }
    } catch (err) { }
  }
}

system.runInterval(() => {
  if (!world.getAllPlayers().length) return;
  try { siegeTick(); } catch (err) { }
}, 600);

system.runInterval(() => {
  if (!world.getAllPlayers().length) return;
  try { breachWalls(); } catch (err) { }
}, 80);

system.runInterval(() => {
  if (!world.getAllPlayers().length) return;
  try { atmosphere(); } catch (err) { }
}, 140);
