from backend.domain.model.test_run import TestRun


class InMemoryRunRepository:
    def __init__(self) -> None:
        self._runs: dict[str, TestRun] = {}

    async def save(self, run: TestRun) -> None:
        self._runs[run.id] = run

    async def get(self, run_id: str) -> TestRun | None:
        return self._runs.get(run_id)

    async def list_all(self) -> list[TestRun]:
        return sorted(self._runs.values(), key=lambda r: r.created_at, reverse=True)
