from typing import Protocol

from backend.domain.model.test_run import TestRun


class RunRepository(Protocol):
    async def save(self, run: TestRun) -> None: ...

    async def get(self, run_id: str) -> TestRun | None: ...

    async def list_all(self) -> list[TestRun]: ...
