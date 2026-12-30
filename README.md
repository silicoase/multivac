# Multivac

Multivac is a draft standard for running multiple independently selected agents in one benchmark task. A task names its **agent slots**, the evaluator chooses who fills each slot, and the task controls how the agents interact.

In the [Ultimatum Game](benchmarks/ultimatum/README.md), one agent proposes a split of $10 and another accepts or rejects it. Keep the offer fixed at $3 and change only the responder’s minimum.

| Offer | Minimum | Decision | Proposer earns | Responder earns |
| ---: | ---: | --- | ---: | ---: |
| $3 | $3 | Accept | $7 | $3 |
| $3 | $4 | Reject | $0 | $0 |

The [draft standard](STANDARD.md) describes what should stay the same when you run this experiment in different frameworks. The two forks implement it through their native task formats.

## Try both implementations

From this checkout, use Python 3, [uv](https://docs.astral.sh/uv/), and a running Docker daemon with Compose. The scripted agents need no model credentials.

```sh
git submodule update --init
python3 benchmarks/ultimatum/check.py
```

The check runs both rows on each fork. Harbor runs a local job, and Valkyrie uses its local Docker integration test. [See the scope of the check](benchmarks/ultimatum/README.md#what-the-check-covers) before comparing results.

## Reference implementations

| Framework | Task declares | Evaluator selects | Pinned fork |
| --- | --- | --- | --- |
| Harbor | `slots` under `[agent]` in `task.toml` | An agent per slot in the job configuration | [`multiagent/slots`](https://github.com/silicoase/harbor/tree/b4d6d4ce79ebb6574a9c00f975bcc4e46520a1d4) |
| Valkyrie | `agent_slots` in a benchmark service response | An agent per slot through the CLI or SDK | [`feat/agent-slots`](https://github.com/silicoase/valkyrie/tree/99db23bbbce49a3e9513e92037ef4f29581ecbe2) |

The forks are Git submodules under `forks/`. Each keeps its own history, license, and upstream contribution process. Run `git submodule status` to see the exact revisions.

## Benchmarks

1. **[Ultimatum Game](benchmarks/ultimatum/README.md)** exercises asymmetric roles, a waiting responder, and separate payoffs.
2. **Chess** is next. Can two long-running agents alternate legal moves while the task owns the board and clock?
3. **Poker** follows. Can the task keep private cards hidden while all players observe the same betting history?
