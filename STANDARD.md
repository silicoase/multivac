# Agent slots

**Working draft.** A task should be able to ask for a proposer and a responder without choosing either agent. A runner should be able to start both agents without knowing the rules of bargaining.

The standard describes behavior. Each framework keeps its native task format, agent interface, and result files.

## What a task specifies

An **agent slot** is a name for one participant in a task. The name stays fixed when the evaluator changes the agent, model, or settings. Two slots may use the same agent package with independent state.

For example, a bargaining task declares `proposer` and `responder`. A market could instead declare `buyer_1`, `buyer_2`, and `seller`. The task decides what those names mean.

| Decision | Who makes it |
| --- | --- |
| Which slots exist, what each sees, and which tools it can use | Task author |
| Which agent and settings fill each slot | Evaluator |
| How to provision the environment, start agents, and collect results | Runner |
| Which actions are legal, when they take effect, and when play ends | Task |
| What each agent does with its observations | Agent |

## Declaring the same task in two formats

In Harbor, the task author declares the slots in `task.toml`.

```toml
[agent]
slots = ["proposer", "responder"]
```

In a Valkyrie benchmark service, the task author sets the corresponding field on `RetrieveTaskResponse`.

```python
agent_slots=["proposer", "responder"]
```

An evaluator can assign the same program to both slots or select two different programs. The assignment belongs to the run. A task without slots keeps its existing behavior.

## Running one trial

1. **Bind the slots.** The evaluator supplies exactly one assignment for every declared slot. Reject unknown, missing, or duplicate assignments before play. The order of assignments has no effect on turn order.
2. **Prepare one environment.** The runner connects each agent to the execution target for its slot. The task can provide shared instructions, private instructions, or both. Each agent gets only the instructions intended for it.
3. **Start together.** After setup succeeds for every slot, the runner starts the agents concurrently. Each agent runs once and can keep its context across many actions. The task can make an operation wait for another agent or for a change in the world.
4. **Finish independently.** A normal exit ends that agent’s participation. The remaining agents can continue. A task that needs a participant later must keep its invocation alive, for example by letting it wait for its next observation.
5. **Grade once.** After every agent finishes, the task evaluates the shared outcome. The runner preserves the association between the result and the selected agent in each slot.

Concurrent execution still permits sequential play. In the Ultimatum Game, the responder can start first and wait for an offer. In chess, the board could accept a move only from the side whose turn it is.

## Results and failures

The task maps a record of the interaction to one or more named metrics per slot. It can also define metrics for the trial as a whole. For example, agreement tells us whether a bargain happened, while the two payoffs tell us who benefited.

For an accepted $3 offer, the same outcome has two native representations.

| Meaning | Harbor `verifier_result` | Valkyrie example’s final score response |
| --- | --- | --- |
| Proposer earns $7 | `slot_rewards.proposer.payoff = 7` | `metadata.proposer = 7` |
| Responder earns $3 | `slot_rewards.responder.payoff = 3` | `metadata.responder = 3` |
| Agreement | `rewards.agreement = 1` | `final_score = 1` |

The metric names in this table belong to the example. Harbor has a slot reward interface. The Valkyrie example stores individual results in task-defined metadata.

In the initial implementations, a setup failure, execution error, or timeout stops the remaining agents and leaves the attempt ungraded. A retry starts a fresh interaction. A valid rejection earns two zero payoffs and counts as a completed trial.

Tasks must specify how to treat incomplete play after a normal exit. The [two examples](benchmarks/ultimatum/README.md#limits) differ here, so the shared check covers completed rounds.

## Implementation choices

Both forks currently use a single-step task with one running Docker Compose service per slot, named after that slot. The task author controls mounts, networks, tool access, and which actions the environment accepts. Service names alone provide no guarantee of isolation.

Harbor reads the task directory and job configuration. Valkyrie uses a native benchmark service, with one outer sandbox and a shared network policy. Its existing `Episode` protocol remains available for other tasks.

## Open questions

- Which guarantees should a runner provide if it uses an execution target other than Compose?
- Should a failed participant ever invalidate only part of a trial? What evidence would show that the other agents’ outcomes remain usable?
- Which per-slot metrics, if any, need a common representation across runners?
