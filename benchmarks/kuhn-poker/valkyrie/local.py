"""Local check with the pinned Tracker runner, agent packages and host Docker."""

import asyncio
import io
import os
import sys
import zipfile
from pathlib import Path

from service import GAME, TASK, KuhnPoker
from tests.integration.docker.test_agent_slots import ComposeHost
from tracker.agent.contract import get_contract
from tracker.agent.schemas import AgentConfig
from tracker.generation_plan import GenerationPlan
from tracker.local.storage import FilesystemObjectStore
from tracker.runtime.artifacts import benchmark_agent_bundle_key
from tracker.sandbox import install_agent_dependencies, prepare_agent_slots, run_agent_slots


async def install(target, agent):
    await install_agent_dependencies(target, agent, print, log_line=print)


async def run(directory):
    host = ComposeHost()
    game = await KuhnPoker.create()
    game.directory = directory
    task = await game.retrieve_task(GAME)
    agent = TASK / "solution"
    plan = GenerationPlan.from_task(
        task,
        contract={
            seat: get_contract(agent / "contract.yaml", AgentConfig(kwargs={"policy": policy}))
            for seat, policy in {"a": "value", "b": "tight", "c": "bluff"}.items()
        },
    )
    store = FilesystemObjectStore(directory / "objects", directory / "staging")
    package = io.BytesIO()
    with zipfile.ZipFile(package, "w") as archive:
        for name in ("contract.yaml", "player.py"):
            archive.write(agent / name, "kuhn-scripted/" + name)
    await store.put_bytes(benchmark_agent_bundle_key("local", "kuhn-scripted"), package.getvalue())
    try:
        async for _ in game.setup_task(GAME, host):
            pass
        targets = await prepare_agent_slots(host, game.source, plan, "local", store, install=install)
        await run_agent_slots(targets, task, plan, GAME, "local", store, log_output=print)
        async for result in game.evaluate_instance(GAME, host):
            score = await game.calculate_final_score({GAME: result.data})
            (directory / "score.json").write_text(score.model_dump_json())
    finally:
        stopped = await host.exec(
            f"{game.source.compose_command} down --timeout 1 --volumes --rmi local", timeout=60
        )
        if stopped.exit_code:
            raise RuntimeError(stopped.output)


if __name__ == "__main__":
    # ComposeSandbox forwards shell variables. Only the dealer may see the deal schedule.
    os.environ = {
        k: v for k, v in os.environ.items() if k in {"HOME", "PATH"} or k.startswith("DOCKER_")
    }
    asyncio.run(run(Path(sys.argv[1])))
