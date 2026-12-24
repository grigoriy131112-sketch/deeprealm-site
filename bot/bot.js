// The RP bot's behaviour, kept apart from Telegram itself so it can be tested
// without a network: `createBot` takes a `send(chatId, text, replyTo)` function
// and returns a `handleUpdate` that only decides what to say.
//
// Flow:
//   * a player registers in a private chat with /reg, sending a character's name,
//     handle and the fourteen ratings. Up to two characters per account;
//   * in the game group a player ends a post with a roll command - /roll1 or
//     /roll2 to name one character, /rollall for every character at once - and
//     the bot answers with the three dice - crit, block, dodge - each with half
//     of the matching characteristic added. A bare /roll does not roll;
//   * /del 1, /del 2 or /delall (also /del all) drops a character;
//   * /menu (and /start) opens the menu - battle rules, battle-post rules, stat
//     feats, dice and commands - whose buttons edit the message in place.

import { STATS, STAT_BY_KEY, STAT_BLOCKS, DISTRIBUTION_RULE, distributionIssues, ROLLS, bonus } from './stats.js';
import { featFor } from './rules/feats.js';
import { rollSet, formatRoll } from './dice.js';
import { parseSheet, extractConditional, wantsRoll, commandOf, rollCommand, commandArgs } from './parse.js';
import { charactersOf, characterAt, canAdd, nextSlot, addCharacter, removeCharacter, MAX_CHARACTERS } from './characters.js';
import { isMenuSection, sectionText, menuKeyboard } from './menu.js';
import {
  parseDiceExpr,
  rollDiceExpr,
  formatDiceResult,
  rollCritDamage,
  formatCritDamage,
  parseExtraCommand,
  parseStatArgs,
  parseDcArgs,
  parseAttackArgs,
  rollCheck,
  formatStatRoll,
  formatAttack,
  rollInitiative,
  formatInitiative
} from './rolls.js';
import { diceHomeText, diceKeyboard } from './dice-menu.js';

const NAME = 'Куб';
const MAX_MSG = 3800;

const REG_HELP = [
  'Напиши так (можно добавить @твой_юзер):',
  '/reg Аттар @attar',
  'Сила 8, Скорость 6, Ловкость 5, Выносливость 6, Здоровье 5, Реакция 6, Хитрость 5, Интеллект 7, Сообразительность 6, Изворотливость 4, Агрессивность 3, Доброта 6, Харизма 5, Эмпатия 4',
  '',
  'Правило характеристик: в каждом блоке (физические и интеллектуальные) — ' + DISTRIBUTION_RULE + '.'
].join('\n');

function featsFor(stats) {
  const out = [];
  for (const s of STATS) {
    const feat = featFor(s.key, stats[s.key]);
    if (feat) out.push({ stat: s, feat });
  }
  return out;
}

// The owner's rule for a stat block: at most one 10, one 9, one 8 and one 7. A
// block that breaks it is reported in words, so /reg can tell the player exactly
// which numbers to lower before the sheet is stored.
function distributionProblems(stats) {
  const out = [];
  for (const [block, keys] of Object.entries(STAT_BLOCKS)) {
    for (const issue of distributionIssues(stats, keys)) {
      out.push({ block, rating: issue.rating, names: issue.names });
    }
  }
  return out;
}

// One character as text: its slot and name, its handle, the fourteen ratings and
// the feats they open.
function characterText(character) {
  const stats = character.stats || {};
  const parts = STATS.map((s) => `${s.ru} ${stats[s.key] ?? '—'}`);
  const user = character.user ? ` (@${character.user})` : '';
  const lines = [`📜 ${character.slot}. ${character.name}${user}`, parts.join(', ')];
  const feats = featsFor(stats);
  if (feats.length) {
    lines.push('');
    lines.push('Фишки:');
    for (const { stat, feat } of feats) {
      lines.push(`• ${stat.ru} — «${feat.name}»`);
    }
  }
  return lines.join('\n');
}

// A short list of the player's characters, for /my and the "which one?" replies.
function characterList(record) {
  const chars = charactersOf(record);
  if (!chars.length) return '';
  return chars.map((c) => `• ${c.slot}. ${c.name}${c.user ? ` (@${c.user})` : ''}`).join('\n');
}

export function createBot({ store, send, editMessage, answerCallback, deleteMessage, rng = Math.random }) {
  // The menu is one message - except for the feats, which are too long and go
  // out as several. So the bot remembers the ids it posted per chat and clears
  // the whole set when the next section replaces them, or the tail of a long
  // section would hang around under the new menu.
  const menuMsgs = new Map();

  async function getMenuMsg(chatId) {
    if (menuMsgs.has(chatId)) return menuMsgs.get(chatId);
    if (typeof store.getMenuMsg === 'function') {
      const rec = await store.getMenuMsg(chatId);
      if (rec) {
        menuMsgs.set(chatId, rec);
        return rec;
      }
    }
    return null;
  }

  async function setMenuMsg(chatId, messageIds) {
    const rec = { id: String(chatId), messageIds };
    menuMsgs.set(chatId, rec);
    if (typeof store.setMenuMsg === 'function') await store.setMenuMsg(chatId, rec);
  }

  async function clearMenuMsg(chatId) {
    menuMsgs.delete(chatId);
    if (typeof store.clearMenuMsg === 'function') await store.clearMenuMsg(chatId);
  }

  // Must be awaited: a Worker that returns before sendMessage settles has its
  // in-flight request cancelled, so the player never sees the reply. threadId is
  // the forum topic the post came from, so the reply lands in that topic. The
  // keyboard, when present, is the menu.
  //
  // A long section (the feats) does not fit in one Telegram message, so it is
  // split. The keyboard rides on the first part only: a message with no keyboard
  // is still clickable, so a copy on the tail would just double the buttons.
  // Every posted id is remembered, so the whole set can be cleared later.
  async function replyParts(chatId, parts, replyTo, threadId, keyboard) {
    const ids = [];
    for (let i = 0; i < parts.length; i++) {
      const r = await send(chatId, parts[i], replyTo, threadId, i === 0 ? keyboard : undefined);
      if (r && r.messageId) ids.push(r.messageId);
    }
    if (keyboard && ids.length) await setMenuMsg(chatId, ids);
    return ids;
  }

  async function reply(chatId, text, replyTo, threadId, keyboard) {
    return replyParts(chatId, split(text), replyTo, threadId, keyboard);
  }

  async function handleReg(msg) {
    const chatId = msg.chat.id;
    const userId = msg.from && msg.from.id;
    if (msg.chat.type !== 'private') {
      return reply(chatId, 'Регистрация — только в личке со мной, чтобы статы не видел никто лишний. Напиши мне в ЛС: /reg Имя и статы.', msg.message_id, msg.message_thread_id);
    }
    const parsed = parseSheet(msg.text || '');
    if (!parsed.name) {
      return reply(chatId, REG_HELP, msg.message_id, msg.message_thread_id);
    }
    const record = await store.get(userId);
    if (!canAdd(record)) {
      return reply(chatId, [
        `У тебя уже ${MAX_CHARACTERS} персонажа — больше нельзя.`,
        '',
        characterList(record),
        '',
        'Удали одного: /del 1 или /del 2 (или /delall) — и запиши заново.'
      ].join('\n'), msg.message_id, msg.message_thread_id);
    }
    const slot = nextSlot(record);
    const updated = addCharacter(record, {
      name: parsed.name,
      stats: parsed.stats,
      user: parsed.user || (msg.from && msg.from.username) || ''
    });
    await store.set(userId, updated);
    const character = characterAt(updated, slot);
    const lines = [`✅ Записал персонажа ${slot}: ${character.name}.`, '', characterText(character)];
    const problems = distributionProblems(parsed.stats);
    if (problems.length) {
      const BLOCK_RU = { physical: 'физические', social: 'интеллектуальные' };
      lines.push('', '⚠️ Нарушено правило характеристик: ' + DISTRIBUTION_RULE + '.');
      for (const p of problems) {
        lines.push(`• ${BLOCK_RU[p.block]}: ${p.names.join(', ')} — по ${p.rating} может быть только одна.`);
      }
      lines.push('Исправь и запиши заново: /del ' + slot + ', потом /reg.');
    }
    if (parsed.unknown.length) {
      lines.push('', 'Не понял: ' + parsed.unknown.join(', ') + '.');
    }
    if (parsed.missing.length) {
      const names = parsed.missing.map((k) => STAT_BY_KEY[k].ru).join(', ');
      lines.push('', 'Не хватает: ' + names + '. Повторный /reg создаёт нового персонажа, так что ненужного сначала удали: /del ' + slot + '.');
    }
    lines.push('', `В бою заканчивай пост на /roll${slot}.`);
    if (canAdd(updated)) {
      lines.push(`Можно завести второго персонажа — пришли /reg снова. Всего можно ${MAX_CHARACTERS}.`);
    }
    return reply(chatId, lines.join('\n'), msg.message_id, msg.message_thread_id);
  }

  async function handleRoll(msg) {
    const chatId = msg.chat.id;
    const userId = msg.from && msg.from.id;
    const record = await store.get(userId);
    if (!record || !charactersOf(record).length) {
      return reply(chatId, 'Тебя ещё нет в списке. Напиши мне в ЛС /reg Имя и статы — и я начну кидать.', msg.message_id, msg.message_thread_id);
    }
    // One roll command per post: /roll1, /roll2 or /rollall. A bare /roll does
    // not roll - the player must say which character, so we answer with a hint.
    const command = rollCommand(msg.text);
    const chars = charactersOf(record);
    if (!command) {
      return reply(chatId, 'Укажи, за кого бросок: /roll1, /roll2 или /rollall.', msg.message_id, msg.message_thread_id);
    }
    const slots = command.all ? chars.map((c) => c.slot) : [command.slot];
    const blocks = [];
    let anyCrit = false;
    for (const slot of slots) {
      const character = characterAt(record, slot);
      if (!character) {
        const have = chars.map((c) => c.slot).join(' или ');
        return reply(chatId, `У тебя нет персонажа ${slot}. Доступны слоты: ${have}. Укажи номер: /roll${chars[0].slot}.`, msg.message_id, msg.message_thread_id);
      }
      const results = rollSet(character);
      if (results.find((r) => r.key === 'crit').crit) anyCrit = true;
      blocks.push(formatRoll(character, results));
    }
    const lines = [blocks.join('\n\n')];
    const conditional = extractConditional(msg.text || '');
    if (conditional) {
      lines.push('');
      lines.push(anyCrit
        ? `💥 Крит удался — применяю: ${conditional}`
        : 'Крит не удался — условие не срабатывает.');
    }
    return reply(chatId, lines.join('\n'), msg.message_id, msg.message_thread_id);
  }

  async function handleDel(msg) {
    const chatId = msg.chat.id;
    const userId = msg.from && msg.from.id;
    if (msg.chat.type !== 'private') {
      return reply(chatId, 'Удалять персонажей — только в личке со мной. Напиши мне в ЛС: /del 1, /del 2 или /delall.', msg.message_id, msg.message_thread_id);
    }
    const record = await store.get(userId);
    const chars = charactersOf(record);
    if (!chars.length) {
      return reply(chatId, 'У тебя нет персонажей, удалять нечего.', msg.message_id, msg.message_thread_id);
    }
    // "/delall" (one word) is the same as "/del all": drop every character.
    const arg = commandOf(msg.text) === 'delall' ? 'all' : commandArgs(msg.text).toLowerCase();
    if (!arg) {
      return reply(chatId, ['Кого удалить? Напиши /del 1, /del 2 или /delall.', '', characterList(record)].join('\n'), msg.message_id, msg.message_thread_id);
    }
    let updated;
    if (arg === 'all' || arg === '*' || arg === 'все' || arg === 'всё') updated = removeCharacter(record, 'all');
    else if (/^\d+$/.test(arg)) updated = removeCharacter(record, Number(arg));
    else return reply(chatId, 'Не понял номер. Напиши /del 1, /del 2 или /delall.', msg.message_id, msg.message_thread_id);
    await store.set(userId, updated);
    const left = charactersOf(updated);
    const lines = [left.length ? '✅ Удалил. Осталось:' : '✅ Удалил всех персонажей.'];
    if (left.length) {
      lines.push('', characterList(updated), '', 'Чтобы записать заново — /reg Имя и статы.');
    }
    return reply(chatId, lines.join('\n'), msg.message_id, msg.message_thread_id);
  }

  // The menu lives in one message: /menu (and /start) posts it, and each button
  // edits that same message, so the chat is not flooded with copies.
  async function handleMenu(msg) {
    return reply(msg.chat.id, sectionText('home'), msg.message_id, msg.message_thread_id, menuKeyboard());
  }

  async function handleMenuCallback(query) {
    const data = String(query.data || '');
    const key = data.startsWith('menu:') ? data.slice(5) : 'home';
    const active = isMenuSection(key) ? key : null;
    const chatId = query.message && query.message.chat && query.message.chat.id;
    const headId = query.message && query.message.message_id;
    const userId = query.from && query.from.id;
    const threadId = query.message && query.message.message_thread_id;
    const record = await store.get(userId);
    const character = characterAt(record, 1) || charactersOf(record)[0] || null;

    if (answerCallback) await answerCallback(query.id);

    // A section too long for one message (the feats) is posted as several. When
    // the menu moves on, clear every part of the old one - including the tail the
    // button did not sit on - or it would hang under the new section.
    const prev = await getMenuMsg(chatId);
    const prevIds = prev && Array.isArray(prev.messageIds) ? prev.messageIds : [];
    const tail = prevIds.filter((id) => id !== headId);
    if (deleteMessage) for (const id of tail) await deleteMessage(chatId, id);

    const parts = split(sectionText(key, character));
    if (parts.length === 1 && editMessage && headId) {
      // One message: rewrite it in place, so the menu never becomes a stack.
      await editMessage(chatId, headId, parts[0], menuKeyboard(active));
      await setMenuMsg(chatId, [headId]);
      return undefined;
    }
    // More than one message: edit cannot split, so drop the head too and post
    // the section fresh, remembering every id for the next switch.
    if (deleteMessage && headId) await deleteMessage(chatId, headId);
    await clearMenuMsg(chatId);
    await replyParts(chatId, parts, undefined, threadId, menuKeyboard(active));
    return undefined;
  }

  async function handleRules(msg) {
    return reply(msg.chat.id, sectionText('rules'), msg.message_id, msg.message_thread_id, menuKeyboard('rules'));
  }

  async function handleClassicRules(msg) {
    return reply(msg.chat.id, sectionText('classicRules'), msg.message_id, msg.message_thread_id, menuKeyboard('classicRules'));
  }

  async function handleClassicFlow(msg) {
    return reply(msg.chat.id, sectionText('classicFlow'), msg.message_id, msg.message_thread_id, menuKeyboard('classicFlow'));
  }

  async function handlePost(msg) {
    return reply(msg.chat.id, sectionText('post'), msg.message_id, msg.message_thread_id, menuKeyboard('post'));
  }

  async function handleFeats(msg) {
    const record = await store.get(msg.from && msg.from.id);
    const slot = Number(commandArgs(msg.text)) || 1;
    const character = characterAt(record, slot) || charactersOf(record)[0] || null;
    return reply(msg.chat.id, sectionText('feats', character), msg.message_id, msg.message_thread_id, menuKeyboard('feats'));
  }

  async function handleMy(msg) {
    const record = await store.get(msg.from && msg.from.id);
    const chars = charactersOf(record);
    if (!chars.length) {
      return reply(msg.chat.id, 'Тебя ещё нет в списке. Напиши в ЛС /reg Имя и статы.', msg.message_id, msg.message_thread_id);
    }
    const blocks = chars.map((c) => characterText(c));
    return reply(msg.chat.id, ['📚 Твои персонажи:', '', blocks.join('\n\n')].join('\n'), msg.message_id, msg.message_thread_id);
  }

  async function handleStart(msg) {
    return reply(msg.chat.id, [
      'Я кидаю кубик для Deeprealm.',
      '',
      'В /menu две части:',
      '• «Гибрид» — старый бой: /roll1, /roll2, /rollall.',
      '• «Классика» — полный набор: /attack, /damage, /crit, /save, /block, /dodge, /init, /check.',
      '',
      'В каждой части есть «Правила» и «Команды».',
      'Начни с «Правила» — там написано, какая характеристика какая команда.',
      '',
      'В личке: /reg Имя и 14 характеристик — записать персонажа (можно двух).',
      'Ещё: /my — мои листы, /del 1|2|delall — удалить.',
      '',
      'Меню: /menu. Кубики: /dice.'
    ].join('\n'), msg.message_id, msg.message_thread_id, menuKeyboard());
  }

  // The full-dice commands use the same sheets as /roll. A slot may be glued to
  // the command (/check2) or typed before the stat (/check 2 Ловкость 15).
  async function characterFor(chatId, userId, slot, msg) {
    const record = await store.get(userId);
    if (!record || !charactersOf(record).length) {
      await reply(chatId, 'Тебя ещё нет в списке. Напиши мне в ЛС /reg Имя и статы — и я начну кидать.', msg.message_id, msg.message_thread_id);
      return null;
    }
    const character = characterAt(record, slot || 1);
    if (!character) {
      const have = charactersOf(record).map((c) => c.slot).join(' или ');
      await reply(chatId, `У тебя нет персонажа ${slot || 1}. Доступны слоты: ${have}.`, msg.message_id, msg.message_thread_id);
      return null;
    }
    return character;
  }

  async function handleCheck(msg, slot = null, args = null) {
    const chatId = msg.chat.id;
    const userId = msg.from && msg.from.id;
    const raw = args != null ? args : commandArgs(msg.text);
    if (!String(raw || '').trim()) {
      return reply(chatId, sectionText('checkHelp'), msg.message_id, msg.message_thread_id, menuKeyboard('checkHelp'));
    }
    const parsed = parseStatArgs(raw, { requireDc: true });
    if (parsed.error) return reply(chatId, parsed.error, msg.message_id, msg.message_thread_id);
    const character = await characterFor(chatId, userId, slot || parsed.slot || 1, msg);
    if (!character) return undefined;
    const statValue = character.stats ? character.stats[parsed.statKey] : 0;
    const result = rollCheck({ statValue, dc: parsed.dc, mode: parsed.mode, rng });
    const text = formatStatRoll({
      header: `🎯 Проверка: ${STAT_BY_KEY[parsed.statKey].ru}`,
      character,
      statKey: parsed.statKey,
      mode: parsed.mode,
      result
    });
    return reply(chatId, text, msg.message_id, msg.message_thread_id);
  }

  async function handleSave(msg, slot = null, args = null) {
    const chatId = msg.chat.id;
    const userId = msg.from && msg.from.id;
    const parsed = parseStatArgs(args != null ? args : commandArgs(msg.text), { requireDc: true });
    if (parsed.error) return reply(chatId, parsed.error, msg.message_id, msg.message_thread_id);
    const character = await characterFor(chatId, userId, slot || parsed.slot || 1, msg);
    if (!character) return undefined;
    const statValue = character.stats ? character.stats[parsed.statKey] : 0;
    const result = rollCheck({ statValue, dc: parsed.dc, mode: parsed.mode, rng });
    const text = formatStatRoll({
      header: `🛡️ Спасбросок: ${STAT_BY_KEY[parsed.statKey].ru}`,
      character,
      statKey: parsed.statKey,
      mode: parsed.mode,
      result,
      successText: '✅ Спасбросок удался.',
      failText: '❌ Спасбросок провален.'
    });
    return reply(chatId, text, msg.message_id, msg.message_thread_id);
  }

  async function handleDefence(msg, slot, kind, args = null) {
    const chatId = msg.chat.id;
    const userId = msg.from && msg.from.id;
    const parsed = parseDcArgs(args != null ? args : commandArgs(msg.text));
    if (parsed.error) return reply(chatId, parsed.error, msg.message_id, msg.message_thread_id);
    const character = await characterFor(chatId, userId, slot || parsed.slot || 1, msg);
    if (!character) return undefined;
    const statKey = kind === 'block' ? 'strength' : 'reaction';
    const statValue = character.stats ? character.stats[statKey] : 0;
    const result = rollCheck({ statValue, dc: parsed.dc, mode: 'normal', rng });
    const text = formatStatRoll({
      header: kind === 'block' ? '🛡️ Блок' : '💨 Уклонение',
      character,
      statKey,
      mode: 'normal',
      result,
      successText: kind === 'block' ? '✅ Блок удался.' : '✅ Уклонение удалось.',
      failText: kind === 'block' ? '❌ Блок не удался.' : '❌ Уклонение не удалось.'
    });
    return reply(chatId, text, msg.message_id, msg.message_thread_id);
  }

  function handleBlock(msg, slot = null, args = null) {
    return handleDefence(msg, slot, 'block', args);
  }

  function handleDodge(msg, slot = null, args = null) {
    return handleDefence(msg, slot, 'dodge', args);
  }

  async function handleAttack(msg, slot = null, args = null) {
    const chatId = msg.chat.id;
    const userId = msg.from && msg.from.id;
    const parsed = parseAttackArgs(args != null ? args : commandArgs(msg.text));
    if (parsed.error) return reply(chatId, parsed.error, msg.message_id, msg.message_thread_id);
    const character = await characterFor(chatId, userId, slot || parsed.slot || 1, msg);
    if (!character) return undefined;
    const statValue = character.stats ? character.stats[parsed.statKey] : 0;
    const check = rollCheck({ statValue, dc: parsed.dc, mode: 'normal', rng });
    let damage = null;
    if (parsed.damageExpr && check.dc != null && check.success) {
      const dmg = parseDiceExpr(parsed.damageExpr);
      damage = check.crit
        ? { parsed: dmg, ...rollCritDamage(dmg, rng) }
        : { parsed: dmg, ...rollDiceExpr(dmg, rng) };
    }
    const text = formatAttack({ character, statKey: parsed.statKey, check, damage });
    return reply(chatId, text, msg.message_id, msg.message_thread_id);
  }

  async function handleCrit(msg, args = null) {
    const chatId = msg.chat.id;
    const parsed = parseDiceExpr(args != null ? args : commandArgs(msg.text));
    if (parsed.error) {
      return reply(chatId, `${parsed.error}\nПример: /crit d8+3`, msg.message_id, msg.message_thread_id);
    }
    return reply(chatId, formatCritDamage(parsed, rollCritDamage(parsed, rng)), msg.message_id, msg.message_thread_id);
  }

  async function handleInit(msg, slot = null, args = null) {
    const chatId = msg.chat.id;
    const userId = msg.from && msg.from.id;
    const record = await store.get(userId);
    const chars = charactersOf(record);
    if (!chars.length) {
      return reply(chatId, 'Тебя ещё нет в списке. Напиши мне в ЛС /reg Имя и статы — и я начну кидать.', msg.message_id, msg.message_thread_id);
    }
    const rawArgs = args != null ? args : commandArgs(msg.text);
    const argSlot = /^[12]$/.test(rawArgs) ? Number(rawArgs) : null;
    const useSlot = slot || argSlot;
    const selected = useSlot ? chars.filter((c) => c.slot === useSlot) : chars;
    if (!selected.length) {
      const have = chars.map((c) => c.slot).join(' или ');
      return reply(chatId, `У тебя нет персонажа ${useSlot}. Доступны слоты: ${have}.`, msg.message_id, msg.message_thread_id);
    }
    return reply(chatId, formatInitiative(rollInitiative(selected, rng)), msg.message_id, msg.message_thread_id);
  }

  async function handleDamage(msg) {
    const chatId = msg.chat.id;
    const parsed = parseDiceExpr(commandArgs(msg.text));
    if (parsed.error) {
      return reply(chatId, `${parsed.error}\nПример: /damage d8+3`, msg.message_id, msg.message_thread_id);
    }
    return reply(chatId, formatDiceResult('💥 Урон', parsed, rollDiceExpr(parsed, rng)), msg.message_id, msg.message_thread_id);
  }

  async function handleFree(msg) {
    const chatId = msg.chat.id;
    const parsed = parseDiceExpr(commandArgs(msg.text));
    if (parsed.error) {
      return reply(chatId, `${parsed.error}\nПример: /r 2d6+3`, msg.message_id, msg.message_thread_id);
    }
    return reply(chatId, formatDiceResult('🎲 Свободный бросок', parsed, rollDiceExpr(parsed, rng)), msg.message_id, msg.message_thread_id);
  }

  async function handleDice(msg) {
    return reply(msg.chat.id, diceHomeText(), msg.message_id, msg.message_thread_id, diceKeyboard());
  }

  async function handleDiceCallback(query) {
    const chatId = query.message && query.message.chat && query.message.chat.id;
    const messageId = query.message && query.message.message_id;
    if (answerCallback) await answerCallback(query.id);
    if (editMessage && chatId && messageId) {
      await editMessage(chatId, messageId, diceHomeText(), diceKeyboard());
    }
    return undefined;
  }

  function handleUpdate(update) {
    if (update && update.callback_query) {
      const data = String(update.callback_query.data || '');
      if (data.startsWith('dice:')) return handleDiceCallback(update.callback_query);
      return handleMenuCallback(update.callback_query);
    }
    const msg = update && (update.message || update.edited_message);
    if (!msg || !msg.text) return undefined;

    // The new full-dice commands, with an optional glued slot (/check2).
    const extra = parseExtraCommand(msg.text);
    if (extra) {
      if (extra.base === 'check') return handleCheck(msg, extra.slot, extra.args);
      if (extra.base === 'save') return handleSave(msg, extra.slot, extra.args);
      if (extra.base === 'block') return handleBlock(msg, extra.slot, extra.args);
      if (extra.base === 'dodge') return handleDodge(msg, extra.slot, extra.args);
      if (extra.base === 'init') return handleInit(msg, extra.slot, extra.args);
      if (extra.base === 'attack') return handleAttack(msg, extra.slot, extra.args);
      if (extra.base === 'crit') return handleCrit(msg, extra.args);
    }

    const cmd = commandOf(msg.text);
    if (cmd) {
      if (cmd === 'start' || cmd === 'help') return handleStart(msg);
      if (cmd === 'menu') return handleMenu(msg);
      if (cmd === 'reg' || cmd === 'register') return handleReg(msg);
      if (cmd === 'roll' || cmd === 'rollall') return handleRoll(msg);
      if (cmd === 'del' || cmd === 'delete' || cmd === 'delall') return handleDel(msg);
      if (cmd === 'rules' || cmd === 'hybrid' || cmd === 'гибрид') return handleRules(msg);
      if (cmd === 'classic' || cmd === 'классика') return handleClassicRules(msg);
      if (cmd === 'flow' || cmd === 'бой') return handleClassicFlow(msg);
      if (cmd === 'post') return handlePost(msg);
      if (cmd === 'feats') return handleFeats(msg);
      if (cmd === 'my') return handleMy(msg);
      if (cmd === 'damage' || cmd === 'урон') return handleDamage(msg);
      if (cmd === 'r') return handleFree(msg);
      if (cmd === 'dice' || cmd === 'кубик' || cmd === 'кубики') return handleDice(msg);
      return undefined;
    }
    // A plain post that ends with /roll: roll for the author.
    if (wantsRoll(msg.text)) return handleRoll(msg);
    return undefined;
  }

  return { handleUpdate };
}

function split(text, limit = MAX_MSG) {
  const s = String(text || '');
  if (s.length <= limit) return [s];
  const out = [];
  let rest = s;
  while (rest.length > limit) {
    let cut = rest.lastIndexOf('\n', limit);
    if (cut < limit / 2) cut = limit;
    out.push(rest.slice(0, cut));
    rest = rest.slice(cut).replace(/^\n+/, '');
  }
  if (rest) out.push(rest);
  return out;
}

export { bonus, ROLLS };
