import asyncio
import logging

from backend.application.process_run import ProcessRun
from backend.domain.ports.run_queue import RunQueue

logger = logging.getLogger(__name__)


class Worker:
    """Pulls run ids off the queue and executes ProcessRun. One asyncio task."""

    def __init__(self, queue: RunQueue, process_run: ProcessRun) -> None:
        self._queue = queue
        self._process_run = process_run
        self._task: asyncio.Task | None = None

    def start(self) -> None:
        self._task = asyncio.create_task(self._loop())

    async def stop(self) -> None:
        if self._task is None:
            return
        self._task.cancel()
        try:
            await self._task
        except asyncio.CancelledError:
            pass

    async def _loop(self) -> None:
        while True:
            run_id = await self._queue.consume()
            try:
                await self._process_run.execute(run_id)
            except Exception:
                logger.exception("worker failed on run %s", run_id)
