# Kuhn Poker

Three independently selected agents play six hands at one table. Each seat stays with the same agent for the match. The cards reset after each hand, so agents can use what they learned about their opponents.

## Run the comparison

From the Multivac root, use Python 3, [uv](https://docs.astral.sh/uv/), and Docker with Compose. The scripted comparison needs no credentials.

```sh
git submodule update --init
python3 benchmarks/kuhn-poker/check.py
```

Append `harbor` or `valkyrie` to check one runner. The default checks both runners against known results and compares the complete hand records.

| Seat | Scripted policy | Net chips | Hands won | Bets | Folds |
| --- | --- | ---: | ---: | ---: | ---: |
| a | Bet or call with K or A | −6 | 1 | 2 | 1 |
| b | Always check when possible, call only with A | +6 | 3 | 0 | 3 |
| c | Bet with J or A, call with K or A | 0 | 2 | 3 | 2 |

Four hands reach showdown. In hand three, seat c bets with a jack and both opponents fold. The bettor wins two chips without showing the card.

These six fixed deals test the implementation. Comparing player strength would require many fresh matches with balanced assignments.

## Rules and observations

The [dealer](task/environment/world.py) runs the [three-player game](task/environment/kuhn.py) in one Compose service. The other services are `a`, `b`, and `c`. The opening seat rotates through a, b, c twice.

- Each player antes one chip and receives one private card. The deck has four ranks, J < Q < K < A. One card stays out of play. The match has no bankroll limit.
- In clockwise order, each player can check or bet one chip. A bet gives both opponents one chance to call for one chip or fold, including anyone who already checked. There are no raises.
- If everyone checks or at least one player calls, the highest remaining card wins. Only players still in the hand show cards. If both opponents fold, the bettor takes the pot without a reveal.

Each player uses a separate Unix socket mounted into its container. The dealer identifies the seat from the socket. A player sees its own card, the public actions, pot and legal actions. It never receives the deal schedule through this interface.

| Command | Response |
| --- | --- |
| `poker wait` | Wait for the first turn of a hand or recover after an invalid command. |
| `poker check` or `poker bet` | Act before a bet and wait for another turn or the result. |
| `poker call` or `poker fold` | Respond to a bet and wait for the result. |

After `hand_end`, call `poker wait` for the next hand. After `match_end`, exit. An illegal or out-of-turn command fails without changing the hand.

## Scoring and records

The primary metric for each seat is `net_chips`, the chips won minus all antes, bets and calls. The net scores sum to zero. Each seat also receives `hands_won`, `bets` and `folds`. The trial metric `showdown_rate` is the fraction of hands that reach showdown.

- [Harbor](harbor.yaml) saves `verifier/match.json` and a separate `verifier/slots/<seat>/reward.json` for each seat.
- The [Valkyrie service](valkyrie/service.py) returns the showdown rate as its final score and the hand records and slot metrics in metadata. The [local check](valkyrie/local.py) uses Tracker’s slot runner with host Docker. It does not exercise managed sandbox provisioning.

The evaluator’s record includes **all dealt cards**, including folded hands. Keep it separate from players during play. An incomplete match or an agent timeout leaves the trial ungraded.

## Select the agents

The [Harbor job](harbor.yaml) and [Valkyrie contract](task/solution/contract.yaml) use the same [scripted agent](task/solution/player.py). Each seat can use a different policy or agent. Standalone runs deal randomly by default. For a reproducible test, `KUHN_DEALS` takes six space-separated triples in a, b, c order, as in [check.py](check.py).

For a live Harbor match, edit the three model names in [codex.yaml](codex.yaml) to match your account and set `OPENAI_API_KEY`. From the Multivac root, run the following commands. A live match uses model credits and allows up to 600 seconds of play.

```sh
cd benchmarks/kuhn-poker
uv run --project ../../forks/harbor --frozen harbor run -c codex.yaml
```

## Test the rules without Docker

```sh
python3 -m unittest discover -s benchmarks/kuhn-poker
```

The [tests](test_kuhn.py) cover 24 ordered deals, three opening seats and 13 complete betting sequences per deal and opener, for 936 cases. They also check private observations, illegal actions and incomplete play.
