#!/bin/sh
set -eu
node <<'JS'
const fs = require('node:fs');
const game = require('/task/game.json');
const logs = '/logs/verifier';
fs.copyFileSync('/task/game.json', logs + '/game.json');
for (const color of ['white', 'black']) {
  const folder = logs + '/slots/' + color;
  fs.mkdirSync(folder, { recursive: true });
  fs.writeFileSync(folder + '/reward.json', JSON.stringify({ score: game[color] }));
}
fs.writeFileSync(logs + '/reward.json', JSON.stringify({ checkmate: Number(game.reason === 'checkmate') }));
JS
