import asyncio


class InMemoryRunQueue:
    """Single process, no durability. Swap the adapter, not the callers."""

    def __init__(self) -> None:
        self._queue: asyncio.Queue[str] = asyncio.Queue()

    async def publish(self, run_id: str) -> None:
        await self._queue.put(run_id)

    async def consume(self) -> str:
        return await self._queue.get()
