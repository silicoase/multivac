# Multivac

**Multivac** is a draft standard for running benchmark tasks with multiple *independently selected* agents. We designed it to assess agent performance and behavior in multi-agent and multi-principal settings, where agents may represent parties with different objectives.

Multivac adds **agent slots** to existing benchmarking frameworks. An evaluator selects one agent for each slot, and the task governs how the agents interact.

The [draft standard](STANDARD.md) describes how tasks should behave across frameworks. Our reference implementations live in forks of [Harbor](https://harborframework.com/docs) and [Valkyrie](https://docs.valkyrie.vals.ai/introduction/what-is-valkyrie).

| Upstream project | Task declares | Evaluator selects | Pinned fork |
| --- | --- | --- | --- |
| [Harbor](https://github.com/harbor-framework/harbor) | `slots` under `[agent]` in `task.toml` | An agent per slot in the job configuration | [`multiagent/slots`](https://github.com/silicoase/harbor/tree/1ae56916dafd5f8edcfc1d901a1aaa279dc6ff1e) |
| [Valkyrie](https://github.com/vals-ai/valkyrie) | `agent_slots` in a benchmark service response | An agent per slot through the CLI or SDK | [`feat/agent-slots`](https://github.com/silicoase/valkyrie/tree/640a22b7eff562442a56458baa48e6d30fef8c9d) |

Multivac supports independently selected agents from different providers. However, our Valkyrie implementation requires agents using its [shared model gateway](https://github.com/silicoase/valkyrie/blob/640a22b7eff562442a56458baa48e6d30fef8c9d/docs/runs/start.mdx#assign-agents-to-slots) to use the same model and compatible inference settings.

The forks are Git submodules under `forks/`. Each fork retains its own history, license, and upstream contribution process. Run `git submodule status` to see the exact revisions.

## The Ultimatum Game

In our [Ultimatum Game benchmark](benchmarks/ultimatum/README.md), based on a [classic experiment in economics](https://en.wikipedia.org/wiki/Ultimatum_game), one agent proposes a split of $10 and another accepts or rejects it.

From this checkout, use Python 3, [uv](https://docs.astral.sh/uv/), and a running Docker daemon with Compose. The scripted agents need no model credentials.

```sh
git submodule update --init
python3 benchmarks/ultimatum/check.py
```

The check holds the offer at $3 and changes only the responder’s minimum. The responder accepts at a $3 minimum and rejects at a $4 minimum.

Harbor runs local jobs, and Valkyrie uses its local Docker integration test. [See the scope of the check](benchmarks/ultimatum/README.md#what-the-check-covers) before comparing results.

## Benchmarks

1. **[Ultimatum Game](benchmarks/ultimatum/README.md)** demonstrates asymmetric roles, waiting for another agent, and separate payoffs.
2. **[Chess](benchmarks/chess/README.md)** tests persistent agents, alternating turns, and a shared board that enforces legal moves.
3. **[Kuhn Poker](benchmarks/kuhn-poker/README.md)** tests private cards, rotating turns, and net chip rewards across six hands with three agents.

## License

The [Apache License 2.0](LICENSE) covers the Multivac standard, documentation, original benchmarks, and tooling.

The pinned forks retain their own licenses. Harbor uses [Apache 2.0](https://github.com/silicoase/harbor/blob/1ae56916dafd5f8edcfc1d901a1aaa279dc6ff1e/LICENSE), and Valkyrie uses [AGPL-3.0-only](https://github.com/silicoase/valkyrie/blob/640a22b7eff562442a56458baa48e6d30fef8c9d/LICENSE).
