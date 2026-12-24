// The /dice screen is a fork: the two long summaries live in the main menu.

export function diceHomeText() {
  return [
    '🎲 Кубики Deeprealm',
    '',
    'Выбери формат:',
    '• Гибрид — старый бой на трёх кубиках.',
    '• Классика — полный набор команд.',
    '',
    'Эти же сводки есть в /menu.'
  ].join('\n');
}

export function diceKeyboard() {
  return {
    inline_keyboard: [
      [{ text: '🎲 Гибрид: команды', callback_data: 'menu:dice' }],
      [{ text: '🎲 Классика: команды', callback_data: 'menu:full' }]
    ]
  };
}
