import finishes from './finishes.json' with { type: 'json' }

export const FINISH_IDS = Object.keys(finishes)
  .map((name, i) => 'const int ' + name + '=' + (i + 1) + ';')
  .join('\n')
