// The bot's menu: the sections reachable from /menu (and /start).
//
//   1. Гибрид: правила           - the old turn economy, resolution, mana
//   2. Гибрид: команды           - how the combat d21 works and its commands
//   3. Гибрид: пост в бою        - who rolls, /roll1|2, /rollall, the post shape
//   4. Классика: правила         - the full d20 flow, stats and damage
//   5. Классика: команды         - the full-dice commands
//   6. Фишки статистик           - what each characteristic unlocks at 10
//
// The section text is built from the same COMBAT and FEATS data the engine uses,
// so the menu cannot describe rules the dice do not follow. Telegram inline
// keyboards carry a callback_data of the form `menu:<section>`, which the bot
// turns back into one of these sections.

import { COMBAT, BONUS_RULE } from './rules/combat.js';
import { FEATS } from './rules/feats.js';
import { STATS, DISTRIBUTION_RULE } from './stats.js';

export const MENU = [
  { key: 'rules', ru: '⚔️ Гибрид: правила' },
  { key: 'dice', ru: '🎲 Гибрид: команды' },
  { key: 'post', ru: '📝 Гибрид: пост' },
  { key: 'classicRules', ru: '⚔️ Классика: правила' },
  { key: 'full', ru: '🎲 Классика: команды' },
  { key: 'checkHelp', ru: '🎯 /check: проверка' },
  { key: 'feats', ru: '✨ Фишки статистик' }
];

const SECTION_KEYS = new Set(MENU.map((m) => m.key));

export function isMenuSection(key) {
  return SECTION_KEYS.has(String(key || ''));
}

export function homeText() {
  return [
    '🎲 Кубик Deeprealm',
    '',
    'Два формата:',
    '• Гибрид — старый бой, только /roll1, /roll2, /rollall.',
    '• Классика — полный набор: атака, урон, крит, спасбросок, блок, уклонение, инициатива.',
    '',
    'Выбери раздел:',
    ...MENU.map((m) => `• ${m.ru.replace(/^[^\wа-яё]+\s*/i, '')}`)
  ].join('\n');
}

export function rulesText() {
  const lines = ['⚔️ Гибрид: правила', ''];
  lines.push('Это старый формат. Кубик только в бою.');
  lines.push('');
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
  lines.push('', '📝 Как писать пост в бою — раздел «Гибрид: пост».');
  return lines.join('\n');
}

// The battle-post rules, including which character a /rollN is for.
export function postText() {
  const lines = ['📝 Гибрид: пост в бою', ''];
  lines.push('Это для старого формата.');
  lines.push('');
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
    'Сначала прочитай «Гибрид: правила» — там цифры и порядок боя.',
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
    '• крит-урон — Сила (половина);',
    '• блок — Сила (половина);',
    '• уклонение — Реакция (половина).',
    '',
    'Этот набор не менялся.',
    'Подробные цифры боя — в разделе «Гибрид: правила».',
    'Классика — в разделе «Классика: команды» и по команде /dice.'
  ].join('\n');
}

// The classic rules: a plain d20 flow, separate from the old d21 combat.
export function classicRulesText() {
  return [
    '⚔️ Классика: правила',
    '',
    'Это полный формат. Кубик можно кидать в бою и вне боя.',
    '',
    'Главное:',
    '• d20 — кубик на 20. Чем больше, тем лучше.',
    '• Сложность или защита — число, которое надо перебить.',
    '  Например, 15. Ставит ГМ.',
    '• Бонус = половина характеристики, округление вниз.',
    '  Сила 8 → +4. Сила 5 → +2.',
    '• Натуральная 20 — крит. Натуральная 1 — провал.',
    '',
    'Порядок боя:',
    '1. /init — очередь хода. Бот сортирует: больше — раньше.',
    '2. В свой ход: /attack <характеристика> <защита> <урон>.',
    '   Пример: /attack Сила 15 d8+3.',
    '3. Если попал — урон уже выпал.',
    '4. Если ГМ разрешает защиту, защищающийся кидает',
    '   /block <итог атаки> или /dodge <итог атаки>.',
    '   Если защита удалась — урон не проходит.',
    '',
    'Какая характеристика какая команда:',
    '• /attack — обычно Сила для ближнего боя, Ловкость для дальнего.',
    '• /block — Сила (половина).',
    '• /dodge — Реакция (половина).',
    '• /init — Скорость (половина).',
    '• /save — та, от чего спасаешься:',
    '    Выносливость — яд, холод, усталость;',
    '    Реакция — взрыв, ловушка;',
    '    Интеллект — магия в голове.',
    '• /check — та, что подходит к действию:',
    '    Ловкость — прыгнуть, прокрасться;',
    '    Скорость — бежать, догонять;',
    '    Изворотливость — выпутаться, убежать;',
    '    Хитрость — обмануть, спрятаться;',
    '    Интеллект — вспомнить, понять;',
    '    Сообразительность — заметить, найти;',
    '    Харизма — убедить, торговаться;',
    '    Агрессивность — запугать;',
    '    Доброта — успокоить;',
    '    Эмпатия — понять.',
    '• /damage, /crit, /r — характеристика не нужна.',
    '',
    'Подробнее про /check — раздел «🎯 /check: проверка».',
    '',
    'Урон:',
    '• /damage d8+3 — обычный урон.',
    '• /crit d8+3 — крит-урон: кубики ×2, модификатор один раз.',
    '• /attack ... d8+3 — сам кидает урон при попадании.',
    '  На 20 — сразу крит-урон.',
    '',
    'Спасбросок:',
    '/save Выносливость 15 — успел ли спастись.',
    '',
    'Вне боя:',
    '/check Ловкость 15 — проверка.',
    '/check Ловкость 15 adv — преимущество: 2 d20, берём лучший.',
    '/check Ловкость 15 dis — помеха: 2 d20, берём худший.',
    '/r 2d6+3 — любой кубик.',
    '',
    'Инициатива — это очередь хода, не скрытность.',
    'Скрытность — /check Ловкость 15 или /check Хитрость 15.',
    '',
    'Подробные команды — в разделе «Классика: команды».'
  ].join('\n');
}

// A dedicated plain-language page for /check, reachable from /menu and /check.
export function checkHelpText() {
  return [
    '🎯 /check: проверка',
    '',
    '/check — это проверка действия: «получилось ли у меня?»',
    '',
    'Формула:',
    'd20 + половина характеристики против сложности, которую ставит ГМ.',
    '',
    'Характеристика не одна. Ты сам называешь ту, что подходит к действию.',
    'ГМ говорит, можно ли так.',
    '',
    'Примеры:',
    '• Ловкость — прокрасться, прыгнуть, удержаться на краю.',
    '• Скорость — догнать, быстро добежать.',
    '• Хитрость — обмануть, спрятаться, схитрить.',
    '• Интеллект — вспомнить, понять магию, разобраться в механизме.',
    '• Сообразительность — заметить, найти, быстро понять.',
    '• Изворотливость — выпутаться, убежать.',
    '• Харизма — убедить, торговаться, командовать.',
    '• Агрессивность — запугать.',
    '• Доброта — успокоить, расположить к себе.',
    '• Эмпатия — понять чувства и мотивы.',
    '• Сила — поднять, сдвинуть, удержать.',
    '• Выносливость — вытерпеть, не устать.',
    '• Реакция — быстро среагировать.',
    '',
    'Здоровье для проверок не используется — это запас жизней.',
    '',
    'Чем /check отличается:',
    '• /check — активное действие: «я пытаюсь прокрасться». Урона нет.',
    '• /attack — атака в бою: проверка попадания и урон.',
    '• /save — спастись от опасности: яд, огонь, ловушка.',
    '• /block — защита Силой.',
    '• /dodge — защита Реакцией.',
    '',
    'Примеры:',
    '/check Ловкость 15 — прокрасться мимо стражи.',
    '/check Харизма 15 — убедить стражника.',
    '/check Сообразительность 15 — заметить ловушку.',
    '/check Ловкость 15 adv — с преимуществом: 2 d20, берём лучший.',
    '/check Ловкость 15 dis — с помехой: 2 d20, берём худший.',
    '/check2 Ловкость 15 — за второго персонажа.',
    '',
    'Если не знаешь, какая характеристика подходит,',
    'спроси ГМа: «какой характеристикой?» — он скажет.',
    '',
    'В гибриде /check не нужен: там только боевые',
    '/roll1, /roll2, /rollall. /check — для классики.'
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
    'Сначала прочитай «Классика: правила» — там порядок боя и характеристики.',
    '',
    'В бою:',
    '/attack Сила 15 d8+3',
    '  Обычно Сила — ближний бой, Ловкость — дальний.',
    '  Сначала проверяет, попал ли ты.',
    '  Если попал — сразу кидает урон.',
    '  Если выпало 20 — крит: кубики урона кидаются два раза.',
    '',
    '/damage d8+3',
    '  Просто урон. Без проверки, попал ли ты.',
    '  Характеристика не нужна.',
    '  Когда уже понятно, что попал.',
    '',
    '/crit d8+3',
    '  Урон при крите. Кубики кидаются два раза.',
    '  Модификатор добавляется один раз.',
    '  Характеристика не нужна.',
    '',
    '/save Выносливость 15',
    '  Спасбросок: успел ли ты спастись.',
    '  Выносливость — яд, холод, усталость.',
    '  Реакция — взрыв, ловушка.',
    '  Интеллект — магия в голове.',
    '',
    '/block 15 — блок: Сила (половина).',
    '/dodge 15 — уклонение: Реакция (половина).',
    '',
    '/init',
    '  Инициатива: очередь хода в бою. Кто первый, кто второй.',
    '  Считается от Скорости (половина).',
    '  Это НЕ скрытность.',
    '  Скрытность — /check Ловкость 15.',
    '',
    'Вне боя:',
    '/check Ловкость 15',
    '  Проверка: получилось ли прыгнуть, прокрасться, убедить.',
    '  Ловкость — прыжок, скрытность.',
    '  Хитрость — обмануть, спрятаться.',
    '  Харизма — убедить, торговаться.',
    '  Полный список — в «Классика: правила».',
    '  Подробнее — в разделе «🎯 /check: проверка».',
    '',
    '/r 2d6+3 — любой кубик. Характеристика не нужна.',
    '',
    'Запомни:',
    '/attack — «попал ли я и сколько снял».',
    '/damage — «сколько снял, если уже попал».',
    '/crit — «сколько снял, если попал критически».',
    '',
    'Сложность и защиту ставит ГМ. Бот только кидает.',
    '',
    'Подробные правила — в разделе «Классика: правила».'
  ].join('\n');
}

// The text for a section, or the home screen for anything else.
export function sectionText(key, record) {
  if (key === 'rules') return rulesText();
  if (key === 'classicRules') return classicRulesText();
  if (key === 'post') return postText();
  if (key === 'feats') return featsText(record);
  if (key === 'dice') return diceText();
  if (key === 'full') return fullText();
  if (key === 'checkHelp') return checkHelpText();
  return homeText();
}

// The inline keyboard. `active` marks the open section and adds a "back" row.
export function menuKeyboard(active = null) {
  const rows = MENU.map((m) => [{
    text: (active === m.key ? '• ' : '') + m.ru,
    callback_data: 'menu:' + m.key
  }]);
  if (active === 'dice' || active === 'full' || active === 'classicRules') {
    rows.push([{ text: '🎲 Открыть меню кубиков', callback_data: 'dice:home' }]);
  }
  if (active) rows.push([{ text: '⬅️ Назад', callback_data: 'menu:home' }]);
  return { inline_keyboard: rows };
}
