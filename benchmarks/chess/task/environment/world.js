const { Chess } = require('chess.js');
const { chmodSync, writeFileSync } = require('node:fs');
const { createServer } = require('node:http');

const board = new Chess();
const moves = [];
const waiting = new Map();
const maxMoves = Number(process.env.CHESS_MAX_MOVES || 0);
if (!Number.isSafeInteger(maxMoves) || maxMoves < 0) throw Error('Invalid move limit');
let result;

function turn() {
  return board.turn() === 'w' ? 'white' : 'black';
}

function finishReason() {
  if (board.isCheckmate()) return 'checkmate';
  if (board.isStalemate()) return 'stalemate';
  if (board.isInsufficientMaterial()) return 'insufficient material';
  if (board.isThreefoldRepetition()) return 'threefold repetition';
  if (board.isDrawByFiftyMoves()) return 'fifty-move rule';
  if (maxMoves && moves.length >= 2 * maxMoves) return 'move limit';
}

function legalMoves() {
  return board.moves({ verbose: true }).map(move => move.lan);
}

function notify() {
  for (const [response, color] of waiting) {
    if (!result && color !== turn()) continue;
    waiting.delete(response);
    const state = result || { fen: board.fen(), moves, legal: legalMoves(), maxMoves };
    response.end(JSON.stringify({ color, ...state }) + '\n');
  }
}

// Only the matching service mounts each socket. No request field chooses a color.
for (const color of ['white', 'black']) {
  const socket = '/' + color + '/board';
  createServer((request, response) => {
    function reject(message) {
      response.writeHead(400).end(message + '\n');
    }

    if (request.method === 'POST' && request.url.startsWith('/move/')) {
      if (result) return reject('Game over. Run chess wait for the result.');
      if (color !== turn()) return reject('Out of turn. Run chess wait.');
      const move = request.url.slice(6);
      if (!legalMoves().includes(move)) return reject('Illegal move. Run chess wait.');
      board.move({ from: move.slice(0, 2), to: move.slice(2, 4), promotion: move[4] });
      moves.push(move);
      console.log(moves.length, color, move);
      const reason = finishReason();
      if (reason) {
        const white = reason === 'checkmate' ? Number(turn() === 'black') : 0.5;
        result = { moves, fen: board.fen(), reason, white, black: 1 - white };
        writeFileSync('game.json', JSON.stringify(result) + '\n');
      }
    } else if (request.method !== 'GET' || request.url !== '/wait') {
      return reject('Unknown command.');
    }
    waiting.set(response, color);
    response.on('close', () => waiting.delete(response));
    notify();
  }).listen(socket, () => chmodSync(socket, 0o666));
}
