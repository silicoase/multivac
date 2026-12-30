"""Exercise Valkyrie's slot runner locally with the pinned fork's host Docker adapter."""

import asyncio
import os
import sys
from pathlib import Path

from benchmark_service import ComposeSandbox
from service import Chess
from tests.integration.docker.test_agent_slots import ComposeHost
from tracker.agent.contract import get_contract
from tracker.agent.schemas import AgentConfig
from tracker.generation_plan import GenerationPlan
from tracker.local.storage import FilesystemObjectStore
from tracker.sandbox import run_agent_slots


async def run(directory, white, black):
    host = ComposeHost()
    game = await Chess.create()
    game.directory = directory
    task = await game.retrieve_task("chess")
    contract = Path(__file__).parent / "scripted/contract.yaml"
    plan = GenerationPlan.from_task(
        task,
        contract={
            color: get_contract(contract, AgentConfig(kwargs={"moves": moves}))
            for color, moves in {"white": white, "black": black}.items()
        },
    )
    try:
        async for _ in game.setup_task("chess", host):
            pass
        await run_agent_slots(
            {
                color: ComposeSandbox(host, game.source.model_copy(update={"service": color}))
                for color in plan.agents
            },
            task,
            plan,
            "chess",
            "local",
            FilesystemObjectStore(directory / "objects", directory / "staging"),
            log_output=lambda slot, content: None,
        )
        async for result in game.evaluate_instance("chess", host):
            score = await game.calculate_final_score({"chess": result.data})
            (directory / "score.json").write_text(score.model_dump_json())
    finally:
        stopped = await host.exec(
            f"{game.source.compose_command} down --timeout 1 --volumes --rmi local", timeout=60
        )
        if stopped.exit_code:
            raise RuntimeError(stopped.output)


if __name__ == "__main__":
    os.environ = {
        k: v
        for k, v in os.environ.items()
        if k in {"HOME", "PATH", "CHESS_MAX_MOVES"} or k.startswith("DOCKER_")
    }
    asyncio.run(run(Path(sys.argv[1]), sys.argv[2], sys.argv[3]))
