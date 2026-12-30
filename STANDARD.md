# Multivac draft standard for agent slots
Under the **Multivac** standard, a benchmarking task declares its required agent slots. An evaluator then selects an agent for each slot. The runner starts all agents within a single trial. Each agent may have its own execution environment. The task governs how agents interact with one another and their environments.

Frameworks that use the standard can keep their own task format, agent interface, and result files.

## Agent slots

An **agent slot** is a named position in a task. The name stays fixed across runs, even when an evaluator changes the agent, model, or settings. Multiple slots can be assigned the same agent, with each instance maintaining its own execution state.

The task defines a slot through instructions, observations, tools, permissions, and scoring rules. In a multi-principal task, agents can represent parties with different interests. The task can express those interests through private instructions and separate metrics.

| Who | Responsibility |
| --- | --- |
| Task author | Declare the slots, define the environment and rules, and specify how to grade a run. |
| Evaluator | Choose the agent and settings for each slot independently. |
| Runner | Validate assignments, prepare the environment, run the agents, and collect the results. |
| Agent | Choose actions using the instructions, observations, and tools available to its slot. |

## Running a task

A **trial** is one execution of a task with a specific set of assignments. The following rules apply to tasks that declare slots. Tasks without slots keep their existing behavior.

1. **Bind the slots.** The evaluator supplies exactly one assignment per declared slot. The runner rejects missing, duplicate, or unknown assignments before any agent acts.
2. **Prepare the trial.** The runner connects each agent to the execution environment for its slot. The task can supply shared instructions, slot-specific instructions, or both.
3. **Start the agents concurrently.** Once every agent has completed setup, the runner starts one persistent invocation per slot. Each agent can retain context across multiple actions.
4. **Let agents finish independently.** A normal exit ends that agent’s participation. The remaining agents can continue. If an agent needs to act again, its invocation must stay alive while it waits.
5. **Grade once.** After all agents finish normally, the task grades the shared interaction. The runner preserves the association between each slot, its assigned agent, and its results.

### Who controls timing?

The task governs which agents can act, which actions are available, and when actions take effect. It also controls what each agent observes, when it receives that information, and when the interaction ends. For example, a task can accept actions from several agents at once, or allow only one agent to act while the others wait. Both use the same execution model.

The order of assignments does not convey any priority, as the task determines which agents may act and when.

## Results and failures

The task maps the record of a trial to one or more named metrics for each slot. It can also define metrics for the trial as a whole.

A task must define how it treats an incomplete interaction when agents exit normally. A valid outcome can earn zero. An ungraded attempt has no valid score.

In the initial implementations, an agent setup failure, execution error, or timeout stops the remaining agents and leaves the attempt ungraded. Retrying the interaction starts a fresh attempt for all slots.

## Current implementations

Both forks support single-step tasks with one running Docker Compose service per slot. The service name must match the slot name. The task author controls networks, mounts, and tools, which determine what the agents can access.

- **Harbor** reads slot names from `task.toml` and assignments from the job configuration. Its verifier writes a reward file for each slot and can also write trial-level metrics.
- **Valkyrie** reads slot names from a benchmark service response and assignments from the CLI or SDK. The agents share an outer sandbox, secret references, and a network policy. A shared model gateway requires matching models and gateway settings. The existing `Episode` protocol is unchanged.

## Open questions

- Which guarantees should a runner provide if it uses an execution target other than Compose?
- Should a failed participant ever invalidate only part of a trial? What evidence would show that the other agents’ outcomes remain usable?
- Which per-slot metrics, if any, need a common representation across runners?

## The Ultimatum Game as a worked example

The [Ultimatum Game](benchmarks/ultimatum/README.md) illustrates the rules above. The two roles, order of moves, and payoff formula belong to this particular task.

### Declare the slots

In Harbor, the task author adds the following to `task.toml`.

```toml
[agent]
slots = ["proposer", "responder"]
```

In Valkyrie, the task author sets the `agent_slots` field on `RetrieveTaskResponse`.

```python
agent_slots = ["proposer", "responder"]
```

### Run and score a round

The evaluator selects a proposer and a responder. Both agents start concurrently, but the responder must wait for an offer. The proposer can exit after making the offer, and the responder can still accept or reject it.

Suppose the responder accepts $3 from a $10 pot. The same outcome appears in two native formats.

| Meaning | Harbor `verifier_result` | Valkyrie final score response |
| --- | --- | --- |
| Proposer earns $7 | `slot_rewards.proposer.payoff = 7` | `metadata.proposer = 7` |
| Responder earns $3 | `slot_rewards.responder.payoff = 3` | `metadata.responder = 3` |
| Agreement | `rewards.agreement = 1` | `final_score = 1` |

A rejection earns both agents zero and counts as a completed round. If a move is missing after a normal exit, the Harbor example awards zero while the Valkyrie example fails grading. The [comparison](benchmarks/ultimatum/README.md#limits) therefore covers completed rounds.
