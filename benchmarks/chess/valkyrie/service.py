import json
import shlex
from pathlib import Path

from benchmark_service import (
    BenchmarkService,
    BenchmarkServiceApp,
    ComposeSandbox,
    ComposeSource,
    ImageSource,
    Resources,
)
from benchmark_service.schemas import FinalScoreResult, RetrieveTaskResponse, StreamResultChunk

TASK = Path(__file__).resolve().parents[1] / "task"
COLORS = ["white", "black"]


class Chess(BenchmarkService):
    directory = Path("/tmp/multivac-chess")

    @property
    def source(self):
        return ComposeSource(
            outer=ImageSource(image="docker:28.3.3-dind"),
            compose_command=shlex.join(
                ["docker", "compose", "-f", str(self.directory / "docker-compose.yaml")]
            ),
        )

    async def load_datasets(self):
        return {"default": {"chess": {}}}

    async def retrieve_task(self, task_id, skip_validation=False, dataset=None):
        if not skip_validation:
            await self.validate_task_ids([task_id], dataset)
        return RetrieveTaskResponse(
            source=self.source,
            agent_slots=COLORS,
            problem_path="/task/instruction.md",
            cwd="/task",
            resources=Resources(vcpu=2, memory=4, disk=10),
            agent_timeout=600,
        )

    async def setup_task(self, task_id, sandbox, dataset=None):
        if (await sandbox.exec("docker info", timeout=10)).exit_code:
            ready = await sandbox.exec(
                "dockerd-entrypoint.sh dockerd >/tmp/dockerd.log 2>&1 </dev/null & "
                "until docker info >/dev/null 2>&1; do kill -0 $! || exit 1; sleep 1; done",
                timeout=60,
            )
            if ready.exit_code:
                raise RuntimeError("Docker did not start in the sandbox")
        await sandbox.exec("mkdir -p " + shlex.quote(str(self.directory)))
        for name in (
            "docker-compose.yaml",
            "Dockerfile",
            "package.json",
            "package-lock.json",
            "world.js",
            "chess",
        ):
            await sandbox.upload_file(
                str(self.directory / name), (TASK / "environment" / name).read_bytes()
            )
        started = await sandbox.exec(f"{self.source.compose_command} up -d --build --wait", timeout=180)
        if started.exit_code:
            raise RuntimeError(started.output)
        for color in COLORS:
            player = ComposeSandbox(sandbox, self.source.model_copy(update={"service": color}))
            await player.upload_file("/task/instruction.md", (TASK / "instruction.md").read_bytes())
        yield StreamResultChunk(type="result", data={"status": "ok"})

    async def evaluate_instance(self, task_id, sandbox, dataset=None):
        record = await ComposeSandbox(sandbox, self.source).exec("cat /task/game.json")
        if record.exit_code:
            raise ValueError("No completed game")
        yield StreamResultChunk(type="result", data=json.loads(record.output))

    async def evaluate_response(self, request, dataset=None):
        raise NotImplementedError("Chess requires both players in the same trial")

    async def calculate_final_score(self, evaluation_results, dataset=None):
        game = evaluation_results["chess"]
        return FinalScoreResult(score=float(game["reason"] == "checkmate"), metadata=game)


app = BenchmarkServiceApp(Chess)
