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

const SPELL_SCROLLS = {"ln:scroll_blade_ward": ["buff", 0, "аркана"], "ln:scroll_booming_blade": ["damage", 0, "молния"], "ln:scroll_control_flames": ["utility", 0, "огонь"], "ln:scroll_create_bonfire": ["damage", 0, "огонь"], "ln:scroll_dancing_lights": ["utility", 0, "аркана"], "ln:scroll_friends": ["utility", 0, "аркана"], "ln:scroll_frostbite": ["damage", 0, "лёд"], "ln:scroll_green_flame_blade": ["damage", 0, "огонь"], "ln:scroll_mending": ["utility", 0, "аркана"], "ln:scroll_produce_flame": ["utility", 0, "огонь"], "ln:scroll_shillelagh": ["buff", 0, "природа"], "ln:scroll_spare_the_dying": ["heal", 0, "свет"], "ln:scroll_sword_burst": ["damage", 0, "аркана"], "ln:scroll_thaumaturgy": ["utility", 0, "аркана"], "ln:scroll_thorn_whip": ["damage", 0, "природа"], "ln:scroll_thunderclap": ["damage", 0, "молния"], "ln:scroll_toll_the_dead": ["damage", 0, "некромантия"], "ln:scroll_true_strike": ["buff", 0, "аркана"], "ln:scroll_vicious_mockery": ["damage", 0, "тьма"], "ln:scroll_word_of_radiance": ["damage", 0, "свет"], "ln:scroll_absorb_elements": ["buff", 1, "природа"], "ln:scroll_animal_friendship": ["control", 1, "природа"], "ln:scroll_armor_of_agathys": ["buff", 1, "лёд"], "ln:scroll_arms_of_hadar": ["damage", 1, "тьма"], "ln:scroll_bane": ["control", 1, "тьма"], "ln:scroll_chromatic_orb": ["damage", 1, "аркана"], "ln:scroll_command": ["control", 1, "свет"], "ln:scroll_compelled_duel": ["control", 1, "свет"], "ln:scroll_create_destroy_water": ["utility", 1, "природа"], "ln:scroll_detect_evil_good": ["utility", 1, "свет"], "ln:scroll_detect_poison": ["utility", 1, "природа"], "ln:scroll_disguise_self": ["utility", 1, "аркана"], "ln:scroll_dissonant_whispers": ["damage", 1, "тьма"], "ln:scroll_ensnaring_strike": ["control", 1, "природа"], "ln:scroll_faerie_fire": ["buff", 1, "свет"], "ln:scroll_fog_cloud": ["control", 1, "природа"], "ln:scroll_goodberry": ["heal", 1, "природа"], "ln:scroll_hex": ["damage", 1, "тьма"], "ln:scroll_hunters_mark": ["buff", 1, "природа"], "ln:scroll_illusory_script": ["utility", 1, "аркана"], "ln:scroll_protection_evil_good": ["buff", 1, "свет"], "ln:scroll_purify_food_drink": ["utility", 1, "природа"], "ln:scroll_sanctuary": ["buff", 1, "свет"], "ln:scroll_searing_smite": ["damage", 1, "огонь"], "ln:scroll_shield_of_faith": ["buff", 1, "свет"], "ln:scroll_silent_image": ["utility", 1, "аркана"], "ln:scroll_tashas_hideous_laughter": ["control", 1, "аркана"], "ln:scroll_wrathful_smite": ["damage", 1, "свет"], "ln:scroll_zephyr_strike": ["damage", 1, "природа"], "ln:scroll_alter_self": ["buff", 2, "аркана"], "ln:scroll_arcane_lock": ["utility", 2, "аркана"], "ln:scroll_augury": ["utility", 2, "свет"], "ln:scroll_barkskin": ["buff", 2, "природа"], "ln:scroll_branding_smite": ["damage", 2, "свет"], "ln:scroll_calm_emotions": ["control", 2, "свет"], "ln:scroll_cloud_of_daggers": ["damage", 2, "аркана"], "ln:scroll_continual_flame": ["utility", 2, "огонь"], "ln:scroll_darkness": ["control", 2, "тьма"], "ln:scroll_detect_thoughts": ["utility", 2, "аркана"], "ln:scroll_dragon_breath": ["damage", 2, "огонь"], "ln:scroll_enhance_ability": ["buff", 2, "аркана"], "ln:scroll_enlarge_reduce": ["buff", 2, "аркана"], "ln:scroll_enthrall": ["control", 2, "аркана"], "ln:scroll_find_steed": ["utility", 2, "природа"], "ln:scroll_find_traps": ["utility", 2, "природа"], "ln:scroll_flame_blade": ["damage", 2, "огонь"], "ln:scroll_gentle_repose": ["utility", 2, "некромантия"], "ln:scroll_gust_of_wind": ["control", 2, "природа"], "ln:scroll_heat_metal": ["damage", 2, "огонь"], "ln:scroll_lesser_restoration": ["heal", 2, "свет"], "ln:scroll_locate_animals_plants": ["utility", 2, "природа"], "ln:scroll_magic_mouth": ["utility", 2, "аркана"], "ln:scroll_magic_weapon": ["buff", 2, "аркана"], "ln:scroll_misty_step": ["utility", 2, "аркана"], "ln:scroll_pass_without_trace": ["utility", 2, "природа"], "ln:scroll_phantasmal_force": ["damage", 2, "аркана"], "ln:scroll_protection_from_poison": ["buff", 2, "природа"], "ln:scroll_ray_of_enfeeblement": ["control", 2, "некромантия"], "ln:scroll_rope_trick": ["utility", 2, "аркана"], "ln:scroll_silence": ["control", 2, "аркана"], "ln:scroll_suggestion": ["control", 2, "аркана"], "ln:scroll_warding_bond": ["buff", 2, "свет"], "ln:scroll_zone_of_truth": ["control", 2, "свет"], "ln:scroll_animate_dead": ["utility", 3, "некромантия"], "ln:scroll_bestow_curse": ["control", 3, "некромантия"], "ln:scroll_blink": ["buff", 3, "аркана"], "ln:scroll_counterspell": ["control", 3, "аркана"], "ln:scroll_glyph_of_warding": ["utility", 3, "аркана"], "ln:scroll_magic_circle": ["buff", 3, "свет"], "ln:scroll_major_image": ["utility", 3, "аркана"], "ln:scroll_nondetection": ["buff", 3, "аркана"], "ln:scroll_phantom_steed": ["utility", 3, "аркана"], "ln:scroll_plant_growth": ["control", 3, "природа"], "ln:scroll_protection_energy": ["buff", 3, "аркана"], "ln:scroll_remove_curse": ["heal", 3, "свет"], "ln:scroll_revivify": ["heal", 3, "свет"], "ln:scroll_sending": ["utility", 3, "аркана"], "ln:scroll_sleet_storm": ["damage", 3, "лёд"], "ln:scroll_tongues": ["utility", 3, "аркана"], "ln:scroll_water_walk": ["buff", 3, "природа"], "ln:scroll_wind_wall": ["control", 3, "природа"], "ln:scroll_conjure_woodland": ["utility", 4, "природа"], "ln:scroll_control_water": ["control", 4, "природа"], "ln:scroll_divination": ["utility", 4, "свет"], "ln:scroll_dominate_beast": ["control", 4, "природа"], "ln:scroll_fabricate": ["utility", 4, "аркана"], "ln:scroll_giant_insect": ["utility", 4, "природа"], "ln:scroll_guardian_of_faith": ["damage", 4, "свет"], "ln:scroll_hallucinatory_terrain": ["control", 4, "аркана"], "ln:scroll_locate_creature": ["utility", 4, "природа"], "ln:scroll_phantasmal_killer": ["damage", 4, "аркана"], "ln:scroll_private_sanctum": ["utility", 4, "аркана"], "ln:scroll_resilient_sphere": ["buff", 4, "аркана"], "ln:scroll_secret_chest": ["utility", 4, "аркана"], "ln:scroll_stone_shape": ["utility", 4, "природа"], "ln:scroll_animate_objects": ["utility", 5, "аркана"], "ln:scroll_antilife_shell": ["buff", 5, "некромантия"], "ln:scroll_awaken": ["utility", 5, "природа"], "ln:scroll_commune": ["utility", 5, "свет"], "ln:scroll_commune_with_nature": ["utility", 5, "природа"], "ln:scroll_conjure_elemental": ["utility", 5, "природа"], "ln:scroll_contact_other_plane": ["utility", 5, "аркана"], "ln:scroll_creation": ["utility", 5, "аркана"], "ln:scroll_dispel_evil_good": ["damage", 5, "свет"], "ln:scroll_dream": ["utility", 5, "аркана"], "ln:scroll_geas": ["control", 5, "аркана"], "ln:scroll_greater_restoration": ["heal", 5, "свет"], "ln:scroll_hallow": ["utility", 5, "свет"], "ln:scroll_legend_lore": ["utility", 5, "аркана"], "ln:scroll_mislead": ["utility", 5, "аркана"], "ln:scroll_modify_memory": ["control", 5, "аркана"], "ln:scroll_passwall": ["utility", 5, "аркана"], "ln:scroll_planar_binding": ["control", 5, "аркана"], "ln:scroll_raise_dead": ["heal", 5, "некромантия"], "ln:scroll_reincarnate": ["heal", 5, "природа"], "ln:scroll_seeming": ["utility", 5, "аркана"], "ln:scroll_telekinesis": ["control", 5, "аркана"], "ln:scroll_tree_stride": ["utility", 5, "природа"], "ln:scroll_arcane_gate": ["utility", 6, "аркана"], "ln:scroll_blade_barrier": ["damage", 6, "аркана"], "ln:scroll_conjure_fey": ["utility", 6, "природа"], "ln:scroll_contingency": ["buff", 6, "аркана"], "ln:scroll_create_undead": ["utility", 6, "некромантия"], "ln:scroll_eyebite": ["control", 6, "некромантия"], "ln:scroll_find_the_path": ["utility", 6, "природа"], "ln:scroll_flesh_to_stone": ["control", 6, "природа"], "ln:scroll_forbiddance": ["utility", 6, "свет"], "ln:scroll_globe_of_invulnerability": ["buff", 6, "аркана"], "ln:scroll_guards_and_wards": ["utility", 6, "аркана"], "ln:scroll_harm": ["damage", 6, "некромантия"], "ln:scroll_magic_jar": ["utility", 6, "некромантия"], "ln:scroll_mass_suggestion": ["control", 6, "аркана"], "ln:scroll_move_earth": ["control", 6, "природа"], "ln:scroll_planar_ally": ["utility", 6, "аркана"], "ln:scroll_programmed_illusion": ["utility", 6, "аркана"], "ln:scroll_wall_of_ice": ["control", 6, "лёд"], "ln:scroll_wall_of_thorns": ["damage", 6, "природа"], "ln:scroll_wind_walk": ["buff", 6, "природа"], "ln:scroll_word_of_recall": ["utility", 6, "свет"], "ln:scroll_mirage_arcane": ["utility", 7, "аркана"], "ln:scroll_project_image": ["utility", 7, "аркана"], "ln:scroll_resurrection": ["heal", 7, "свет"], "ln:scroll_reverse_gravity": ["control", 7, "аркана"], "ln:scroll_sequester": ["utility", 7, "аркана"], "ln:scroll_simulacrum": ["utility", 7, "аркана"], "ln:scroll_symbol": ["control", 7, "аркана"], "ln:scroll_whirlwind": ["damage", 7, "природа"], "ln:scroll_antimagic_field": ["control", 8, "аркана"], "ln:scroll_clone": ["utility", 8, "некромантия"], "ln:scroll_control_weather": ["utility", 8, "природа"], "ln:scroll_demiplane": ["utility", 8, "аркана"], "ln:scroll_earthquake": ["damage", 8, "природа"], "ln:scroll_feeblemind": ["control", 8, "аркана"], "ln:scroll_glibness": ["buff", 8, "аркана"], "ln:scroll_holy_aura": ["buff", 8, "свет"], "ln:scroll_maze": ["control", 8, "аркана"], "ln:scroll_mind_blank": ["buff", 8, "аркана"], "ln:scroll_power_word_stun": ["control", 8, "аркана"], "ln:scroll_telepathy": ["utility", 8, "аркана"], "ln:scroll_astral_projection": ["utility", 9, "некромантия"], "ln:scroll_gate": ["utility", 9, "аркана"], "ln:scroll_power_word_heal": ["heal", 9, "свет"], "ln:scroll_prismatic_wall": ["control", 9, "аркана"], "ln:scroll_shapechange": ["buff", 9, "природа"], "ln:scroll_true_polymorph": ["control", 9, "аркана"], "ln:scroll_true_resurrection": ["heal", 9, "свет"], "ln:scroll_weird": ["control", 9, "аркана"], "ln:scroll_fire_bolt": ["damage", 0, "огонь"], "ln:scroll_ray_of_frost": ["damage", 0, "лёд"], "ln:scroll_shocking_grasp": ["damage", 0, "молния"], "ln:scroll_acid_splash": ["damage", 0, "природа"], "ln:scroll_poison_spray": ["damage", 0, "яд"], "ln:scroll_eldritch_blast": ["damage", 0, "тьма"], "ln:scroll_sacred_flame": ["damage", 0, "свет"], "ln:scroll_chill_touch": ["damage", 0, "некромантия"], "ln:scroll_magic_missile2": ["damage", 1, "аркана"], "ln:scroll_burning_hands": ["damage", 1, "огонь"], "ln:scroll_thunderwave": ["damage", 1, "молния"], "ln:scroll_witch_bolt": ["damage", 1, "тьма"], "ln:scroll_ice_knife": ["damage", 1, "лёд"], "ln:scroll_guiding_bolt": ["damage", 1, "свет"], "ln:scroll_inflict_wounds": ["damage", 1, "некромантия"], "ln:scroll_hellish_rebuke": ["damage", 1, "огонь"], "ln:scroll_scorching_ray": ["damage", 2, "огонь"], "ln:scroll_shatter": ["damage", 2, "молния"], "ln:scroll_moonbeam": ["damage", 2, "свет"], "ln:scroll_spiritual_weapon": ["damage", 2, "свет"], "ln:scroll_flaming_sphere": ["damage", 2, "огонь"], "ln:scroll_acid_arrow": ["damage", 2, "природа"], "ln:scroll_lightning_bolt2": ["damage", 3, "молния"], "ln:scroll_fireball2": ["damage", 3, "огонь"], "ln:scroll_call_lightning": ["damage", 3, "молния"], "ln:scroll_vampiric_touch": ["damage", 3, "некромантия"], "ln:scroll_spirit_guardians": ["damage", 3, "свет"], "ln:scroll_blight": ["damage", 4, "некромантия"], "ln:scroll_ice_storm": ["damage", 4, "лёд"], "ln:scroll_wall_of_fire": ["damage", 4, "огонь"], "ln:scroll_vitriolic_sphere": ["damage", 4, "природа"], "ln:scroll_flame_strike": ["damage", 5, "огонь"], "ln:scroll_cone_of_cold": ["damage", 5, "лёд"], "ln:scroll_insect_plague": ["damage", 5, "природа"], "ln:scroll_cloudkill": ["damage", 5, "яд"], "ln:scroll_disintegrate": ["damage", 6, "аркана"], "ln:scroll_chain_lightning": ["damage", 6, "молния"], "ln:scroll_sunbeam": ["damage", 6, "свет"], "ln:scroll_circle_of_death": ["damage", 6, "некромантия"], "ln:scroll_finger_of_death": ["damage", 7, "некромантия"], "ln:scroll_fire_storm": ["damage", 7, "огонь"], "ln:scroll_prismatic_spray": ["damage", 7, "аркана"], "ln:scroll_delayed_blast": ["damage", 7, "огонь"], "ln:scroll_sunburst": ["damage", 8, "свет"], "ln:scroll_incendiary_cloud": ["damage", 8, "огонь"], "ln:scroll_meteor_swarm": ["damage", 9, "огонь"], "ln:scroll_storm_of_vengeance": ["damage", 9, "молния"], "ln:scroll_power_word_kill": ["damage", 9, "некромантия"], "ln:scroll_healing_word": ["heal", 1, "свет"], "ln:scroll_cure_wounds": ["heal", 1, "свет"], "ln:scroll_healing_spirit": ["heal", 2, "свет"], "ln:scroll_prayer_of_healing": ["heal", 2, "свет"], "ln:scroll_aura_of_vitality": ["heal", 3, "свет"], "ln:scroll_mass_healing_word": ["heal", 3, "свет"], "ln:scroll_cure_wounds4": ["heal", 4, "свет"], "ln:scroll_mass_cure_wounds": ["heal", 5, "свет"], "ln:scroll_heal_2": ["heal", 6, "свет"], "ln:scroll_regenerate": ["heal", 7, "природа"], "ln:scroll_mass_heal": ["heal", 9, "свет"], "ln:scroll_shield_spell": ["buff", 1, "аркана"], "ln:scroll_mage_armor": ["buff", 1, "аркана"], "ln:scroll_bless": ["buff", 1, "свет"], "ln:scroll_divine_favor": ["buff", 1, "свет"], "ln:scroll_heroism": ["buff", 1, "свет"], "ln:scroll_jump": ["buff", 1, "природа"], "ln:scroll_longstrider": ["buff", 1, "природа"], "ln:scroll_expeditious_retreat": ["buff", 1, "аркана"], "ln:scroll_false_life": ["buff", 1, "некромантия"], "ln:scroll_aid": ["buff", 2, "свет"], "ln:scroll_blur": ["buff", 2, "аркана"], "ln:scroll_mirror_image": ["buff", 2, "аркана"], "ln:scroll_invisibility2": ["buff", 2, "аркана"], "ln:scroll_spider_climb": ["buff", 2, "природа"], "ln:scroll_darkvision": ["buff", 2, "аркана"], "ln:scroll_haste": ["buff", 3, "аркана"], "ln:scroll_fly": ["buff", 3, "аркана"], "ln:scroll_gaseous_form": ["buff", 3, "аркана"], "ln:scroll_water_breathing": ["buff", 3, "природа"], "ln:scroll_greater_invisibility": ["buff", 4, "аркана"], "ln:scroll_stoneskin": ["buff", 4, "природа"], "ln:scroll_freedom_of_movement": ["buff", 4, "свет"], "ln:scroll_death_ward": ["buff", 4, "свет"], "ln:scroll_greater_invisibility2": ["buff", 4, "аркана"], "ln:scroll_swift_quiver": ["buff", 5, "природа"], "ln:scroll_skill_empowerment": ["buff", 5, "аркана"], "ln:scroll_heroes_feast": ["buff", 6, "свет"], "ln:scroll_true_seeing": ["buff", 6, "аркана"], "ln:scroll_divine_word": ["buff", 7, "свет"], "ln:scroll_foresight": ["buff", 9, "аркана"], "ln:scroll_sleep": ["control", 1, "аркана"], "ln:scroll_charm_person": ["control", 1, "аркана"], "ln:scroll_fear": ["control", 1, "тьма"], "ln:scroll_entangle": ["control", 1, "природа"], "ln:scroll_grease": ["control", 1, "природа"], "ln:scroll_color_spray": ["control", 1, "аркана"], "ln:scroll_hold_person": ["control", 2, "аркана"], "ln:scroll_web": ["control", 2, "природа"], "ln:scroll_blindness": ["control", 2, "некромантия"], "ln:scroll_slow": ["control", 3, "аркана"], "ln:scroll_hypnotic_pattern": ["control", 3, "аркана"], "ln:scroll_stinking_cloud": ["control", 3, "яд"], "ln:scroll_fear3": ["control", 3, "тьма"], "ln:scroll_banishment": ["control", 4, "свет"], "ln:scroll_confusion": ["control", 4, "аркана"], "ln:scroll_polymorph": ["control", 4, "природа"], "ln:scroll_hold_monster": ["control", 5, "аркана"], "ln:scroll_dominate_person": ["control", 5, "аркана"], "ln:scroll_wall_of_force": ["control", 5, "аркана"], "ln:scroll_wall_of_stone": ["control", 5, "природа"], "ln:scroll_hold_person_mass": ["control", 5, "аркана"], "ln:scroll_ottos_dance": ["control", 6, "аркана"], "ln:scroll_forcecage": ["control", 7, "аркана"], "ln:scroll_plane_shift": ["control", 7, "аркана"], "ln:scroll_dominate_monster": ["control", 8, "аркана"], "ln:scroll_imprisonment": ["control", 9, "аркана"], "ln:scroll_time_stop": ["control", 9, "аркана"], "ln:scroll_wish": ["control", 9, "аркана"], "ln:scroll_light": ["utility", 0, "свет"], "ln:scroll_mage_hand": ["utility", 0, "аркана"], "ln:scroll_prestidigitation": ["utility", 0, "аркана"], "ln:scroll_minor_illusion": ["utility", 0, "аркана"], "ln:scroll_druidcraft": ["utility", 0, "природа"], "ln:scroll_guidance": ["utility", 0, "свет"], "ln:scroll_resistance": ["utility", 0, "свет"], "ln:scroll_message": ["utility", 0, "аркана"], "ln:scroll_detect_magic": ["utility", 1, "аркана"], "ln:scroll_identify": ["utility", 1, "аркана"], "ln:scroll_alarm": ["utility", 1, "аркана"], "ln:scroll_comprehend_languages": ["utility", 1, "аркана"], "ln:scroll_feather_fall": ["utility", 1, "аркана"], "ln:scroll_unseen_servant": ["utility", 1, "аркана"], "ln:scroll_find_familiar": ["utility", 1, "аркана"], "ln:scroll_levitate": ["utility", 2, "аркана"], "ln:scroll_knock": ["utility", 2, "аркана"], "ln:scroll_locate_object": ["utility", 2, "аркана"], "ln:scroll_see_invisibility": ["utility", 2, "аркана"], "ln:scroll_speak_with_animals": ["utility", 1, "природа"], "ln:scroll_speak_with_dead": ["utility", 3, "некромантия"], "ln:scroll_clairvoyance": ["utility", 3, "аркана"], "ln:scroll_dispel_magic": ["utility", 3, "аркана"], "ln:scroll_tiny_hut": ["utility", 3, "природа"], "ln:scroll_dimension_door": ["utility", 4, "аркана"], "ln:scroll_arcane_eye": ["utility", 4, "аркана"], "ln:scroll_scrying": ["utility", 5, "аркана"], "ln:scroll_teleportation_circle": ["utility", 5, "аркана"], "ln:scroll_teleport": ["utility", 7, "аркана"], "ln:scroll_etherealness": ["utility", 7, "аркана"]};
const RACES_TEXT = "Расы и их дары\n\n§6Люди§r — +1 ко всем характеристикам; универсалы: скидка у людей, лишний контракт\n§6Эльфы§r — +2 Ловкость; ночное зрение, скорость 35, иммунитет к магическому сну\n§6Гномы§r — +2 Телосложение; тёмное зрение, стойкость к яду, знание камня\n§6Полурослики§r — +2 Ловкость; удача, бесстрашие, скрытность\n§6Драконорождённые§r — +2 Сила, +1 Харизма; дыхание дракона, сопротивление стихии\n§6Гномы-иллюзионисты§r — +2 Интеллект; малая иллюзия, ремесло\n§6Полуэльфы§r — +2 Харизма; два навыка на выбор, ночное зрение\n§6Полуорки§r — +2 Сила; неутомимость, свирепые удары\n§6Тифлинги§r — +1 Интеллект, +2 Харизма; адское сопротивление, огонь";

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
