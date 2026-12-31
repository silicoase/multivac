# Ultimatum Game

Two agents divide $10 in one round. The proposer chooses how many whole dollars to offer the responder. The responder sees that offer and either accepts or rejects it.

| Decision | Proposer payoff | Responder payoff | Agreement |
| --- | ---: | ---: | ---: |
| Accept an offer of `x` dollars | `10 − x` | `x` | 1 |
| Reject | 0 | 0 | 0 |

Any integer offer from 0 through 10 is legal. Accepting $0 and rejecting it both pay the responder $0, but only acceptance pays the proposer $10.

## Run the comparison

Start Docker with Compose available, install [uv](https://docs.astral.sh/uv/), and run these commands from the Multivac root. The first run may download Python dependencies and Docker images.

```sh
git submodule update --init
python3 benchmarks/ultimatum/check.py
```

To run a single implementation, append `harbor` or `valkyrie` to the Python command. The script uses temporary output directories and exits with an error if a check fails.

Both scripted proposers offer $3. Each scripted responder accepts when the offer meets its minimum.

| Minimum | Expected decision | Proposer payoff | Responder payoff | Agreement |
| ---: | --- | ---: | ---: | ---: |
| $3 | Accept | $7 | $3 | 1 |
| $4 | Reject | $0 | $0 | 0 |

## What the check covers

- **Harbor** runs the [scripted job](https://github.com/silicoase/harbor/blob/c8d3a86826f2d0a19d913fc721a96fd3675afe36/examples/configs/features/ultimatum-game.yaml) twice. The check reads the recorded moves and compares the trial and slot rewards to the expected values.
- **Valkyrie** runs the [native Docker integration test](https://github.com/silicoase/valkyrie/blob/99db23bbbce49a3e9513e92037ef4f29581ecbe2/services/tracker/tests/integration/docker/test_ultimatum.py). The test checks both decisions, both payoffs, the agreement score, and invalid inputs. The script verifies that both thresholds ran.

Valkyrie uses the host Docker daemon for this check. A managed run also needs a provider that can start Docker inside its sandbox. The local check does not exercise that provisioning step.

## Change the pairing

The evaluator can change one participant while keeping the rules fixed.

- In [Harbor](https://github.com/silicoase/harbor/tree/c8d3a86826f2d0a19d913fc721a96fd3675afe36/examples/tasks/ultimatum-game), keep each `slot` in the job configuration and change the agent assigned to it. Set `ULTIMATUM_OFFER` or `ULTIMATUM_MINIMUM` to change the scripted agents’ behavior.
- In [Valkyrie](https://github.com/silicoase/valkyrie/tree/99db23bbbce49a3e9513e92037ef4f29581ecbe2/examples/ultimatum), select the published agents with `--slot proposer offer --slot responder threshold`. For example, `--slot-kwarg responder minimum 4` changes the responder’s minimum without changing the task.

The comparison fixes the offer at $3. The standalone Harbor job defaults to $4.

## Limits

The shared cases cover **completed rounds with cooperating scripts**. The implementations make different guarantees about incomplete or invalid play.

- Harbor’s world identifies each player by its socket and records the first valid move. If both agents exit normally with a move missing, its verifier pays both zero.
- Valkyrie’s example shares an offer file with the responder through a read-only mount. The scripts follow the one-offer rule. A missing or inconsistent move at grading time fails verification.

Report a failed run separately from a rejection. A rejection is an observed choice with two valid zero payoffs.
