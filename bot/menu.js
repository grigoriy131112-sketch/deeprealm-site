// The bot's menu: the sections reachable from /menu (and /start).
//
//   1. Боевые правила            - the turn economy, resolution, mana
//   2. Правила написания поста в бою - who rolls, /roll1|2, /rollall, the post shape
//   3. Фишки статистик           - what each characteristic unlocks at 10
//   4. Кубик и команды           - how the combat d21 works and its commands
//   5. Все кубики                - the full-dice set and when to use it
//
// The section text is built from the same COMBAT and FEATS data the engine uses,
// so the menu cannot describe rules the dice do not follow. Telegram inline
// keyboards carry a callback_data of the form `menu:<section>`, which the bot
// turns back into one of these sections.

import { COMBAT, BONUS_RULE } from './rules/combat.js';
import { FEATS } from './rules/feats.js';
import { STATS, DISTRIBUTION_RULE } from './stats.js';

export const MENU = [
  { key: 'rules', ru: '⚔️ Боевые правила' },
  { key: 'post', ru: '📝 Пост в бою' },
  { key: 'feats', ru: '✨ Фишки статистик' },
  { key: 'dice', ru: '🎲 Гибрид: команды' },
  { key: 'full', ru: '🎲 Классика: команды' }
];

const SECTION_KEYS = new Set(MENU.map((m) => m.key));

export function isMenuSection(key) {
  return SECTION_KEYS.has(String(key || ''));
}

export function homeText() {
  return [
    '🎲 Кубик Deeprealm',
    '',
    'Выбери раздел:',
    ...MENU.map((m) => `• ${m.ru.replace(/^[^\wа-яё]+\s*/i, '')}`)
  ].join('\n');
}

export function rulesText() {
  const lines = ['⚔️ Боевые правила', ''];
  lines.push(COMBAT.playerRolls);
  lines.push('');
  lines.push('За ход — на выбор:');
  lines.push(`• атака и ${COMBAT.turn.attack.partial} неполных действия;`);
  lines.push(`• без атаки — ${COMBAT.turn.noAttack.partial} неполных действия.`);
  lines.push('Полное: ' + COMBAT.turn.fullActions.map((a) => a.ru).join(', ') + '.');
  lines.push('Неполное: ' + COMBAT.turn.partialActions.map((a) => a.ru).join(', ') + '.');
  lines.push('', 'Разрешение атаки:');
  COMBAT.resolution.forEach((r, i) => lines.push(`${i + 1}. ${r}`));
  lines.push('', COMBAT.dice.crit.ru);
  lines.push(COMBAT.dice.block.ru);
  lines.push('', BONUS_RULE);
  lines.push('', COMBAT.grid.move);
  lines.push(COMBAT.grid.diagonal);
  lines.push(COMBAT.grid.cover);
  lines.push('', COMBAT.conditional);
  lines.push('', `💧 ${COMBAT.mana.ru}: ${COMBAT.mana.note}`);
  lines.push('', `📝 Как писать пост в бою — раздел «${COMBAT.post.ru}».`);
  return lines.join('\n');
}

// The battle-post rules, including which character a /rollN is for.
export function postText() {
  const lines = [`📝 ${COMBAT.post.ru}`, ''];
  lines.push(COMBAT.playerRolls);
  lines.push('');
  for (const line of COMBAT.post.lines) lines.push('• ' + line);
  lines.push('');
  lines.push('Примеры:');
  lines.push('• «Атакую гоблина мечом; если выпал крит. Урон, использую ваше заклинание /roll1» — бросок за первого персонажа.');
  lines.push('• «Атакую гоблина мечом; если выпал крит. Урон, использую ваше заклинание /roll2» — бросок за второго.');
  return lines.join('\n');
}

export function featsText(record) {
  const name = record && record.name ? `${record.slot ? record.slot + '. ' : ''}${record.name}` : '';
  const lines = ['✨ Фишки статистик', '', 'Фишка открывается только на характеристику 10.'];
  if (name) lines.push('', `Персонаж: ${name}`);
  lines.push('');
  if (record && record.stats) {
    const mine = STATS.filter((s) => FEATS[s.key] && Number(record.stats[s.key]) >= 10);
    lines.push('Твои открытые:');
    lines.push(mine.length
      ? mine.map((s) => `• ${s.ru} — «${FEATS[s.key].name}»`).join('\n')
      : '• пока нет — нужна характеристика 10');
    lines.push('');
  }
  lines.push('Все фишки:');
  for (const s of STATS) {
    const f = FEATS[s.key];
    if (!f) continue;
    const min = f.min ? ` (мин. ${f.min})` : '';
    lines.push('', `• ${s.ru} — «${f.name}»${min}`);
    if (f.nar) lines.push(`  Нарратив: ${f.nar}`);
    if (f.math) lines.push(`  Математика: ${f.math}`);
    lines.push(`  Фишка 10: ${f.text}`);
  }
  return lines.join('\n');
}

export function diceText() {
  return [
    '🎲 Гибрид: команды',
    '',
    'Это старый формат, только бой.',
    'Вне боя ничего кидать не надо.',
    '',
    'Один раз в личке:',
    '/reg Имя и 14 характеристик — записать персонажа. Можно двоих.',
    '/my — посмотреть листы.',
    '/del 1 | /del 2 | /delall — удалить.',
    '',
    'В общем чате:',
    '/roll1 — бросок за первого.',
    '/roll2 — бросок за второго.',
    '/rollall — за обоих сразу.',
    '',
    '/roll1 даёт три кубика:',
    '• крит-урон — попал ли ты и сколько урона;',
    '• блок — закрылся ли;',
    '• уклонение — увернулся ли.',
    '',
    'Этот набор не менялся.',
    'Подробные цифры боя — в разделе «Боевые правила».',
    'Классика — в разделе «Классика: команды» и по команде /dice.'
  ].join('\n');
}

// The second dice set: classic combat, non-combat checks and free rolls. The
// combat d21 set above stays untouched; this section explains when to use each.
export function fullText() {
  return [
    '🎲 Классика: команды',
    '',
    'Это полный формат. Кубик можно кидать в бою и вне боя.',
    'Один раз в личке: /reg Имя и 14 характеристик. Можно двоих.',
    '',
    'В бою:',
    '/attack Сила 15 d8+3',
    '  Сначала проверяет, попал ли ты.',
    '  Если попал — сразу кидает урон.',
    '  Если выпало 20 — крит: кубики урона кидаются два раза.',
    '',
    '/damage d8+3',
    '  Просто урон. Без проверки, попал ли ты.',
    '  Когда уже понятно, что попал.',
    '',
    '/crit d8+3',
    '  Урон при крите. Кубики кидаются два раза.',
    '  Модификатор добавляется один раз.',
    '',
    '/save Выносливость 15',
    '  Спасбросок: успел ли ты спастись от яда, огня, ловушки.',
    '',
    '/block 15 — блок: закрылся ли щитом или рукой.',
    '/dodge 15 — уклонение: успел ли отпрыгнуть.',
    '',
    '/init',
    '  Инициатива: очередь хода в бою. Кто первый, кто второй.',
    '  Это НЕ скрытность.',
    '  Скрытность — /check Ловкость 15.',
    '',
    'Вне боя:',
    '/check Ловкость 15',
    '  Проверка: получилось ли прыгнуть, прокрасться, убедить.',
    '  Для скрытности тоже /check Ловкость или /check Хитрость.',
    '',
    '/r 2d6+3 — любой кубик, если ГМ просит что-то нестандартное.',
    '',
    'Запомни:',
    '/attack — «попал ли я и сколько снял».',
    '/damage — «сколько снял, если уже попал».',
    '/crit — «сколько снял, если попал критически».',
    '',
    'Сложность и защиту ставит ГМ. Бот только кидает.'
  ].join('\n');
}

// The text for a section, or the home screen for anything else.
export function sectionText(key, record) {
  if (key === 'rules') return rulesText();
  if (key === 'post') return postText();
  if (key === 'feats') return featsText(record);
  if (key === 'dice') return diceText();
  if (key === 'full') return fullText();
  return homeText();
}

// The inline keyboard. `active` marks the open section and adds a "back" row.
export function menuKeyboard(active = null) {
  const rows = MENU.map((m) => [{
    text: (active === m.key ? '• ' : '') + m.ru,
    callback_data: 'menu:' + m.key
  }]);
  if (active === 'dice' || active === 'full') {
    rows.push([{ text: '🎲 Открыть меню кубиков', callback_data: 'dice:home' }]);
  }
  if (active) rows.push([{ text: '⬅️ Назад', callback_data: 'menu:home' }]);
  return { inline_keyboard: rows };
}
