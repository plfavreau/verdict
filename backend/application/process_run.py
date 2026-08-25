from collections.abc import Callable

from backend.domain.ports.agent import Agent
from backend.domain.ports.app_driver import AppDriver
from backend.domain.ports.run_repository import RunRepository


class ProcessRun:
    """What the worker executes. Not reachable from any route."""

    def __init__(
        self,
        runs: RunRepository,
        agent: Agent,
        driver_factory: Callable[[str], AppDriver],
    ) -> None:
        self._runs = runs
        self._agent = agent
        self._driver_factory = driver_factory

    async def execute(self, run_id: str) -> None:
        run = await self._runs.get(run_id)
        if run is None:
            return

        run.mark_running()
        await self._runs.save(run)

        try:
            driver = self._driver_factory(run.flow)
            verdict = await self._agent.run(run.instruction, driver)
            run.complete(verdict)
        # Anything the agent throws is a result, not a crash: the worker has to
        # survive it and the failure has to reach the user.
        except Exception as exc:  # noqa: BLE001
            run.fail(f"{type(exc).__name__}: {exc}")

        await self._runs.save(run)
