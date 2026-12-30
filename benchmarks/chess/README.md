# Chess

Two agents play one game from the standard starting position. Each runs once and keeps its own state for the whole game. Both frameworks use the [same board](task/environment/world.js) and [instructions](task/instruction.md).

## Run the comparison

From the Multivac root, use Python 3, [uv](https://docs.astral.sh/uv/), and Docker with Compose. The first run downloads dependencies. The scripted agents need no credentials.

```sh
git submodule update --init
python3 benchmarks/chess/check.py
```

Append `harbor` or `valkyrie` to run just one framework. The check compares the moves, final position, reason for ending, and scores.

| Game | Moves | White | Black |
| --- | --- | ---: | ---: |
| Fool’s mate | 1. f3 e5 2. g4 Qh4# | 0 | 1 |
| Scholar’s mate | 1. e4 e5 2. Bc4 Nc6 3. Qh5 Nf6 4. Qxf7# | 1 | 0 |
| Threefold repetition | 1. Nf3 Nf6 2. Ng1 Ng8 3. Nf3 Nf6 4. Ng1 Ng8 | 0.5 | 0.5 |

## How the agents play

The [Compose environment](task/environment/docker-compose.yaml) gives each player access to a separate Unix socket. The board identifies the color by the socket and checks moves with [chess.js](https://github.com/jhlywa/chess.js/tree/v1.4.0).

1. Both agents call `chess wait`. White receives the starting position. Black waits until White moves.
2. The active agent chooses a legal move in UCI notation, such as `chess move e2e4`. That command submits the move and waits for the next turn. A promotion uses a suffix, as in `a7a8q`.
3. Each reply contains the color, FEN position and move history. While play continues it also lists legal moves and the move limit. An invalid or out-of-turn move leaves the position unchanged. The agent can recover with `chess wait`.
4. When the game ends, both players receive the result. They exit and the runner grades the game once.

Checkmate wins. Stalemate, insufficient material, threefold repetition and the fifty-move rule trigger automatic draws. The default has no move cap. Set `CHESS_MAX_MOVES` to a positive number to draw an unfinished game after that many moves per side. Checkmate takes precedence.

The board writes `game.json` only when play ends. An incomplete game or agent timeout leaves the attempt ungraded. The trial metric `checkmate` is 1 for a decisive game and 0 for a draw. Each player has a separate score.

## Change the players

- **Harbor** declares the slots in [task.toml](task/task.toml). The [scripted job](harbor.yaml) assigns each color its own sequence of moves. The verifier saves the record under `verifier/game.json` and the scores under `verifier/slots/<color>/reward.json`.
- **Valkyrie** uses a [native benchmark service](valkyrie/service.py) with two independent assignments. The [scripted agent](valkyrie/scripted/contract.yaml) takes a space-separated list of moves for its color. The trial score is the checkmate indicator. The result metadata includes the game record and both scores.

The [local Valkyrie check](valkyrie/local.py) runs the service and Tracker’s slot runner against host Docker. It skips agent publication and managed sandbox provisioning.

### Play with two Codex agents in Harbor

Choose models available to your account by editing each slot’s `model_name` in [codex.yaml](codex.yaml). With `OPENAI_API_KEY` set, run from the Multivac root. A live game uses model credits.

```sh
cd benchmarks/chess
CHESS_MAX_MOVES=20 uv run --project ../../forks/harbor --frozen harbor run -c codex.yaml
```

This example allows 20 moves per side and up to 600 seconds of play. The move limit produces a draw. A timeout does not.
