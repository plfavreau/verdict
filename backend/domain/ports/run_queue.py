from typing import Protocol


class RunQueue(Protocol):
    """Hands a run id to whatever will process it.

    In-memory today. The application layer must not care.
    """

    async def publish(self, run_id: str) -> None: ...

    async def consume(self) -> str: ...
