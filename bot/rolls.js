// Extra dice for the full-dice mode.
//
// The combat dice in dice.js are untouched: /roll1, /roll2 and /rollall keep
// using the d21 set. This module only adds the other rolls: a d20 check, a
// saving throw, initiative, attack, block, dodge, crit damage, and free-form
// dice such as 2d6+3.
// Everything is plain data and pure functions, so it can be tested without
// Telegram and bundled into the Cloudflare Worker without Node APIs.

import { STAT_BY_KEY, bonus, resolveStat } from './stats.js';

export const D20 = 20;
export const MAX_DICE = 20;
export const MAX_SIDES = 1000;

// The three classic defence styles. The player names one in /defend; the GM
// decides whether it is allowed in the fiction.
export const DEFEND_STYLES = {
  block: { ru: 'Блок', statKey: 'strength', icon: '🛡️', successText: '✅ Блок удался.', failText: '❌ Блок не удался.' },
  dodge: { ru: 'Уклонение', statKey: 'agility', icon: '💨', successText: '✅ Уклонение удалось.', failText: '❌ Уклонение не удалось.' },
  ward: { ru: 'Барьер', statKey: 'intellect', icon: '🔮', successText: '✅ Барьер удался.', failText: '❌ Барьер не удался.' }
};

const DEFEND_ALIASES = {
  block: 'block',
  'блок': 'block',
  dodge: 'dodge',
  'уклонение': 'dodge',
  'уворот': 'dodge',
  ward: 'ward',
  'барьер': 'ward'
};

// A random integer in [1, sides]. `rng` is injectable so tests can pin a roll.
export function rollDie(sides, rng = Math.random) {
  const n = Math.floor(Number(sides));
  if (!Number.isInteger(n) || n < 2) return 1;
  return Math.floor(rng() * n) + 1;
}

// "d20", "2d6+3", "4d6-1", "d100" -> { count, sides, modifier }.
export function parseDiceExpr(text) {
  const raw = String(text || '').trim().toLowerCase().replace(/\s+/g, '');
  if (!raw) return { error: 'Напиши кубик: d20, 2d6+3, d100.' };
  const m = raw.match(/^(\d*)d(\d+)([+-]\d+)?$/);
  if (!m) return { error: 'Не понял кубик. Примеры: d20, 2d6+3, d100.' };
  const count = m[1] ? Number(m[1]) : 1;
  const sides = Number(m[2]);
  const modifier = m[3] ? Number(m[3]) : 0;
  if (!Number.isInteger(count) || count < 1 || count > MAX_DICE) {
    return { error: `Кубиков должно быть от 1 до ${MAX_DICE}.` };
  }
  if (!Number.isInteger(sides) || sides < 2 || sides > MAX_SIDES) {
    return { error: `Граней должно быть от 2 до ${MAX_SIDES}.` };
  }
  if (!Number.isInteger(modifier) || Math.abs(modifier) > 1000) {
    return { error: 'Модификатор слишком большой.' };
  }
  return { count, sides, modifier };
}

// "2d6 + 3" for the message header.
export function diceLabel(parsed) {
  const base = `${parsed.count === 1 ? 'd' : parsed.count + 'd'}${parsed.sides}`;
  if (!parsed.modifier) return base;
  return `${base} ${parsed.modifier > 0 ? '+' : '-'} ${Math.abs(parsed.modifier)}`;
}

export function rollDiceExpr(parsed, rng = Math.random) {
  const rolls = Array.from({ length: parsed.count }, () => rollDie(parsed.sides, rng));
  const total = rolls.reduce((sum, value) => sum + value, 0) + parsed.modifier;
  return { rolls, total };
}

// The free-roll and damage message. A single die without a modifier shows just
// its result; anything larger shows the arithmetic so the player can check it.
export function formatDiceResult(label, parsed, result) {
  const lines = [`${label}: ${diceLabel(parsed)}`, ''];
  for (const value of result.rolls) lines.push(`d${parsed.sides}: ${value}`);
  if (parsed.count > 1 || parsed.modifier) {
    const parts = [result.rolls.join(' + ')];
    if (parsed.modifier > 0) parts.push(`+ ${parsed.modifier}`);
    if (parsed.modifier < 0) parts.push(`- ${Math.abs(parsed.modifier)}`);
    lines.push(`${parts.join(' ')} = ${result.total}`);
  }
  lines.push('', `Итог: ${result.total}`);
  return lines.join('\n');
}

// The new commands, including a slot glued to the command: /check2, /save1,
// /defend2, /init2, /attack2. The combat /roll1 and /roll2 stay in parse.js.
export function parseExtraCommand(text) {
  const m = String(text || '').match(
    /^\/(attack|hit|атака|crit|крит|check|save|defend|защита|init|проверка|спас|спасбросок|инициатива)([12])?(?:@\w+)?(?:\s+([\s\S]*))?$/i
  );
  if (!m) return null;
  const raw = m[1].toLowerCase();
  const base = {
    check: 'check',
    проверка: 'check',
    save: 'save',
    спас: 'save',
    спасбросок: 'save',
    defend: 'defend',
    защита: 'defend',
    init: 'init',
    инициатива: 'init',
    attack: 'attack',
    hit: 'attack',
    атака: 'attack',
    crit: 'crit',
    крит: 'crit'
  }[raw];
  return { base, slot: m[2] ? Number(m[2]) : null, args: (m[3] || '').trim() };
}

// "<stat> <dc> [adv|dis]" for /check and /save. A leading 1 or 2 is an optional
// slot: "/check 2 Ловкость 15" means the second character.
export function parseStatArgs(text, { requireDc = true } = {}) {
  const parts = String(text || '').trim().split(/\s+/).filter(Boolean);
  let slot = null;
  if (parts.length && /^[12]$/.test(parts[0])) slot = Number(parts.shift());

  let mode = 'normal';
  const last = (parts[parts.length - 1] || '').toLowerCase();
  if (['adv', 'преим', 'преимущество'].includes(last)) {
    mode = 'adv';
    parts.pop();
  } else if (['dis', 'помеха'].includes(last)) {
    mode = 'dis';
    parts.pop();
  }

  if (!parts.length) return { error: 'Напиши характеристику и сложность. Пример: /check Ловкость 15.' };
  const statKey = resolveStat(parts.shift());
  if (!statKey) return { error: 'Не знаю такую характеристику. Пример: /check Ловкость 15.' };

  let dc = null;
  const dcRaw = parts.shift();
  if (dcRaw != null) {
    if (!/^\d+$/.test(dcRaw)) return { error: 'Сложность должна быть числом. Пример: /check Ловкость 15.' };
    dc = Number(dcRaw);
    if (dc < 1 || dc > 100) return { error: 'Сложность должна быть от 1 до 100.' };
  } else if (requireDc) {
    return { error: 'Напиши сложность. Пример: /check Ловкость 15.' };
  }
  if (parts.length) return { error: 'Лишние слова. Пример: /check Ловкость 15.' };
  return { slot, statKey, dc, mode };
}

// "[slot] [dc]" for /defend. The DC is optional: without it the bot still
// rolls and shows the total, and the GM decides what it means.
export function parseDcArgs(text) {
  const parts = String(text || '').trim().split(/\s+/).filter(Boolean);
  let slot = null;
  if (parts.length && /^[12]$/.test(parts[0])) slot = Number(parts.shift());
  if (!parts.length) return { slot, dc: null };
  if (parts.length > 1 || !/^\d+$/.test(parts[0])) {
    return { error: 'Сложность должна быть одним числом. Пример: /defend block 15.' };
  }
  const dc = Number(parts[0]);
  if (dc < 1 || dc > 100) return { error: 'Сложность должна быть от 1 до 100.' };
  return { slot, dc };
}

// "<style> [dc]" for /defend. The GM decides whether the style fits the attack;
// the bot only checks that the word is one of the three known styles.
export function parseDefendArgs(text) {
  const parts = String(text || '').trim().split(/\s+/).filter(Boolean);
  if (!parts.length) {
    return { error: 'Напиши стиль и защиту. Пример: /defend block 15.' };
  }
  const style = DEFEND_ALIASES[parts.shift().toLowerCase()];
  if (!style) {
    return { error: 'Не знаю стиль. Пример: /defend block 15.' };
  }
  const rest = parseDcArgs(parts.join(' '));
  if (rest.error) return { error: rest.error };
  return { slot: rest.slot, style, dc: rest.dc };
}

// "[dc]" for /attack. No stat and no damage: the bot only checks the hit.
// Without a DC it still rolls a d20 and lets the GM decide.
export function parseAttackArgs(text) {
  const parts = String(text || '').trim().split(/\s+/).filter(Boolean);
  if (!parts.length) return { dc: null };
  if (parts.length > 1 || !/^\d+$/.test(parts[0])) {
    return { error: 'Напиши защиту одним числом. Пример: /attack 15.' };
  }
  const dc = Number(parts[0]);
  if (dc < 1 || dc > 100) return { error: 'Защита должна быть от 1 до 100.' };
  return { dc };
}

// d20 + half a characteristic, with optional advantage or disadvantage.
export function rollCheck({ statValue, dc, mode = 'normal', rng = Math.random }) {
  const plus = bonus(statValue);
  const dice = mode === 'adv' || mode === 'dis'
    ? [rollDie(D20, rng), rollDie(D20, rng)]
    : [rollDie(D20, rng)];
  const natural = mode === 'adv'
    ? Math.max(...dice)
    : mode === 'dis'
      ? Math.min(...dice)
      : dice[0];
  const total = natural + plus;
  const hasDc = dc != null;
  const crit = natural === D20;
  const fumble = natural === 1;
  const success = !hasDc ? null : crit ? true : fumble ? false : total >= dc;
  return { dice, natural, plus, total, crit, fumble, success, dc, margin: hasDc ? total - dc : null };
}

// The shared message for /check, /save and /defend.
export function formatStatRoll({ header, character, statKey, mode, result, successText = '✅ Успех.', failText = '❌ Провал.' }) {
  const stat = STAT_BY_KEY[statKey];
  const name = character && character.name ? character.name : 'Безымянный';
  const slot = character && character.slot ? ` #${character.slot}` : '';
  const value = character && character.stats ? Number(character.stats[statKey]) || 0 : 0;
  const lines = [header, '', `${name}${slot}`];

  if (mode === 'adv' || mode === 'dis') {
    const picked = mode === 'adv' ? 'берём лучший' : 'берём худший';
    lines.push(`d20: ${result.dice.join(' и ')} → ${picked}: ${result.natural}`);
  } else {
    lines.push(`d20: ${result.natural}`);
  }
  lines.push(`${stat.ru} ${value} → +${result.plus}`);

  if (result.dc != null) {
    lines.push(`${result.natural} + ${result.plus} = ${result.total} против ${result.dc}`, '');
    if (result.crit) lines.push('💥 Критический успех.');
    else if (result.fumble) lines.push('⚠️ Критический провал.');
    else if (result.success) lines.push(result.total === result.dc ? `${successText} Ровно хватило.` : successText);
    else lines.push(`${failText} Не хватило ${result.dc - result.total}.`);
  } else {
    lines.push(`${result.natural} + ${result.plus} = ${result.total}`);
    if (result.crit) lines.push('', '💥 Натуральная 20.');
    else if (result.fumble) lines.push('', '⚠️ Натуральная 1.');
    lines.push('', 'Сложность не указана. ГМ решает.');
  }
  return lines.join('\n');
}

// The /attack message: a d20 against defence. Damage lives on the sheet, not
// in this command; a natural 20 only asks for the separate crit d20.
export function formatAttack({ character, check }) {
  const name = character && character.name ? character.name : 'Безымянный';
  const slot = character && character.slot ? ` #${character.slot}` : '';
  const lines = ['⚔️ Атака', '', `${name}${slot}`, `d20: ${check.natural}`];

  if (check.dc != null) {
    lines.push(`${check.natural} против ${check.dc}`, '');
    if (check.fumble) {
      lines.push('⚠️ Критический промах.');
    } else if (check.crit) {
      lines.push('💥 Критическое попадание!');
      lines.push('Кинь крит-кубик: /crit.');
    } else if (check.success) {
      lines.push('✅ Попадание.');
    } else {
      lines.push(`❌ Промах. Не хватило ${check.dc - check.total}.`);
    }
  } else {
    lines.push('');
    if (check.crit) {
      lines.push('💥 Натуральная 20. Кинь крит-кубик: /crit.');
    } else if (check.fumble) {
      lines.push('⚠️ Натуральная 1.');
    }
    lines.push('Сложность не указана. ГМ решает.');
  }
  return lines.join('\n');
}

// The second d20 after a natural 20. 1-10 = half the base damage again,
// 11-15 = the base damage again, 16-20 = the base damage twice again.
export function critBand(roll) {
  const n = Number(roll);
  if (n <= 10) {
    return { from: 1, to: 10, multiplier: 0.5, label: '×0.5', hint: 'Прибавь к урону половину базового урона.' };
  }
  if (n <= 15) {
    return { from: 11, to: 15, multiplier: 1, label: '×1', hint: 'Прибавь к урону весь базовый урон.' };
  }
  return { from: 16, to: 20, multiplier: 2, label: '×2', hint: 'Прибавь к урону двойной базовый урон.' };
}

export function rollCritDie(rng = Math.random) {
  const natural = rollDie(D20, rng);
  return { natural, ...critBand(natural) };
}

export function formatCritRoll({ natural, from, to, label, hint }) {
  return [
    '💥 Крит-кубик',
    '',
    `d20: ${natural}`,
    `Полоса: ${from}–${to}`,
    `Множитель: ${label}`,
    '',
    hint,
    'Итог считает игрок или ГМ.'
  ].join('\n');
}

// One roll per character, ordered from highest to lowest for the GM.
export function rollInitiative(characters, rng = Math.random) {
  return characters.map((character) => {
    const speed = Number(character.stats && character.stats.speed) || 0;
    const plus = bonus(speed);
    const natural = rollDie(D20, rng);
    return { character, natural, plus, total: natural + plus };
  }).sort((a, b) => b.total - a.total || b.plus - a.plus);
}

export function formatInitiative(rows) {
  const lines = ['🏃 Инициатива', ''];
  if (rows.length === 1) {
    const r = rows[0];
    const speed = Number(r.character.stats && r.character.stats.speed) || 0;
    lines.push(`${r.character.name}${r.character.slot ? ` #${r.character.slot}` : ''}`);
    lines.push(`d20: ${r.natural}`);
    lines.push(`Скорость ${speed} → +${r.plus}`);
    lines.push('', `Инициатива: ${r.total}`);
  } else {
    rows.forEach((r, index) => {
      lines.push(`${index + 1}. ${r.character.name} — ${r.total} (d20 ${r.natural} + ${r.plus})`);
    });
  }
  return lines.join('\n');
}
