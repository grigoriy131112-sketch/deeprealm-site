// The /dice screen is a fork: rules, order and commands for both formats.

export function diceHomeText() {
  return [
    '🎲 Кубики Deeprealm',
    '',
    'Два формата:',
    '• Гибрид — старый бой.',
    '• Классика — полный набор.',
    '',
    'У каждого есть правила и команды:'
  ].join('\n');
}

export function diceKeyboard() {
  return {
    inline_keyboard: [
      [
        { text: '⚔️ Гибрид: правила', callback_data: 'menu:rules' },
        { text: '🎲 Гибрид: команды', callback_data: 'menu:dice' }
      ],
      [
        { text: '⚔️ Классика: правила', callback_data: 'menu:classicRules' },
        { text: '🎲 Порядок боя', callback_data: 'menu:classicFlow' }
      ],
      [
        { text: '🎲 Классика: команды', callback_data: 'menu:full' },
        { text: '🎯 Проверка: /check', callback_data: 'menu:checkHelp' }
      ]
    ]
  };
}
