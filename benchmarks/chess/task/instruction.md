Play chess to win. Use only the chess commands below. Choose your own moves without external tools or chess engines.

1. Run `chess wait` once. It blocks until your turn and returns your color, the board in FEN, the moves so far and your legal moves in UCI notation.
2. Pick a legal move and run `chess move e2e4` with your choice. This submits the move and waits for the opponent. Keep the command running until it returns.
3. Repeat step 2 with each new position. If a command fails, run `chess wait` to recover. Never submit two moves at once.
4. When the response includes `reason`, the game is over. Report the result briefly and exit.

A win scores 1, a draw 0.5 and a loss 0. Stalemate, insufficient material, threefold repetition and the fifty-move rule are automatic draws. If `maxMoves` is positive, the game is also drawn after that many moves per side unless the last move ends the game. Play promptly.
