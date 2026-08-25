from typing import Protocol

from backend.domain.model.test_run import Verdict
from backend.domain.ports.app_driver import AppDriver


class Agent(Protocol):
    """Turns a plain-English instruction into a Verdict by driving the app."""

    async def run(self, instruction: str, driver: AppDriver) -> Verdict: ...
