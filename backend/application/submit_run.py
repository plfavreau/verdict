from backend.domain.model.test_run import TestRun
from backend.domain.ports.run_queue import RunQueue
from backend.domain.ports.run_repository import RunRepository


class SubmitRun:
    """Accepts a check and returns immediately. A run takes minutes."""

    def __init__(self, runs: RunRepository, queue: RunQueue) -> None:
        self._runs = runs
        self._queue = queue

    async def execute(self, instruction: str, flow: str) -> TestRun:
        run = TestRun(instruction=instruction, flow=flow)
        await self._runs.save(run)
        await self._queue.publish(run.id)
        return run
