from backend.domain.model.test_run import TestRun
from backend.domain.ports.run_repository import RunRepository


class GetRun:
    def __init__(self, runs: RunRepository) -> None:
        self._runs = runs

    async def execute(self, run_id: str) -> TestRun | None:
        return await self._runs.get(run_id)

    async def list_all(self) -> list[TestRun]:
        return await self._runs.list_all()
