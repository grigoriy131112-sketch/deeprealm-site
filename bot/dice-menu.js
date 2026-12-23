// The /dice menu: a help screen for the full-dice commands.
//
// The combat menu stays in menu.js and is not touched. This is a second, small
// menu that only explains the new rolls and shows their command examples.

export const DICE_MENU = [
  { key: 'combat', ru: '🎲 Неполные кубики' },
  { key: 'check', ru: '🎯 Проверка' },
  { key: 'attack', ru: '⚔️ Атака' },
  { key: 'crit', ru: '💥 Крит-урон' },
  { key: 'damage', ru: '🔥 Урон' },
  { key: 'init', ru: '🏃 Инициатива' },
  { key: 'block', ru: '🛡️ Блок' },
  { key: 'dodge', ru: '💨 Уклонение' },
  { key: 'free', ru: '🎲 Свободный бросок' }
];

const KEYS = new Set(DICE_MENU.map((m) => m.key));

export function isDiceSection(key) {
  return KEYS.has(String(key || ''));
}

export function diceHomeText() {
  return [
    '🎲 Кубики Deeprealm',
    '',
    'Неполные кубики — /roll1, /roll2, /rollall: 3 d21.',
    'Классика — /attack, /crit, /damage, /save, /block, /dodge, /init.',
    'Вне боя — /check и /r.',
    '',
    'Выбери раздел:'
  ].join('\n');
}

export function diceSectionText(key) {
  if (key === 'combat') {
    return [
      '🎲 Неполные кубики (формат ГМа)',
      '',
      '/roll1 — за первого персонажа.',
      '/roll2 — за второго.',
      '/rollall — за обоих сразу.',
      '',
      'Три d21: крит-урон, блок и уклонение.',
      'Это старый боевой набор. Он не менялся.'
    ].join('\n');
  }
  if (key === 'check') {
    return [
      '🎯 Проверка',
      '',
      '/check Ловкость 15',
      '/check Ловкость 15 adv',
      '/check Ловкость 15 dis',
      '',
      'd20 + половина характеристики против сложности.',
      'Сложность ставит ГМ.'
    ].join('\n');
  }
  if (key === 'attack') {
    return [
      '⚔️ Атака (классика)',
      '',
      '/attack Сила 15 d8+3',
      '/attack Ловкость 15 2d6+1',
      '/attack2 Сила 15 d8+3',
      '',
      'd20 + половина характеристики против защиты.',
      'При попадании бот кинет урон.',
      'Натуральная 20 — крит-урон: кубики ×2.',
      'Защиту ставит ГМ.'
    ].join('\n');
  }
  if (key === 'crit') {
    return [
      '💥 Крит-урон',
      '',
      '/crit d8+3',
      '/crit 2d6+2',
      '',
      'Кубики удваиваются, модификатор добавляется один раз.',
      'Пример: d8+3 → 2d8+3.'
    ].join('\n');
  }
  if (key === 'damage') {
    return [
      '💥 Урон',
      '',
      '/damage d8+3',
      '/damage 2d6+2',
      '',
      'Кубик выбираешь по оружию: d4, d6, d8, d10, d12.'
    ].join('\n');
  }
  if (key === 'init') {
    return [
      '🏃 Инициатива',
      '',
      '/init — за всех твоих персонажей.',
      '/init1 — за первого.',
      '/init2 — за второго.',
      '',
      'd20 + половина Скорости.'
    ].join('\n');
  }
  if (key === 'block') {
    return [
      '🛡️ Блок',
      '',
      '/block 15',
      '',
      'd20 + половина Силы против сложности.',
      'Без числа покажет только итог.'
    ].join('\n');
  }
  if (key === 'dodge') {
    return [
      '💨 Уклонение',
      '',
      '/dodge 15',
      '',
      'd20 + половина Реакции против сложности.',
      'Без числа покажет только итог.'
    ].join('\n');
  }
  if (key === 'free') {
    return [
      '🎲 Свободный бросок',
      '',
      '/r 2d6+3',
      '/r d20+5',
      '/r d100',
      '',
      'Любые кубики и модификаторы.'
    ].join('\n');
  }
  return diceHomeText();
}

export function diceKeyboard(active = null) {
  const rows = [];
  for (let i = 0; i < DICE_MENU.length; i += 2) {
    rows.push(DICE_MENU.slice(i, i + 2).map((m) => ({
      text: (active === m.key ? '• ' : '') + m.ru,
      callback_data: 'dice:' + m.key
    })));
  }
  if (active) rows.push([{ text: '⬅️ Назад', callback_data: 'dice:home' }]);
  return { inline_keyboard: rows };
}
