from backend.application.get_run import GetRun
from backend.application.process_run import ProcessRun
from backend.application.submit_run import SubmitRun
from backend.infrastructure.agent.openrouter_agent import OpenRouterAgent
from backend.infrastructure.driver.screens import FLOWS
from backend.infrastructure.driver.simulated_app_driver import SimulatedAppDriver
from backend.infrastructure.persistence.in_memory_run_repository import (
    InMemoryRunRepository,
)
from backend.infrastructure.queue.in_memory_run_queue import InMemoryRunQueue
from backend.infrastructure.worker.worker import Worker


class AppContext:
    """The only place adapters are chosen and wired. Build it once."""

    def __init__(self) -> None:
        runs = InMemoryRunRepository()
        queue = InMemoryRunQueue()
        agent = OpenRouterAgent()

        self.submit_run = SubmitRun(runs, queue)
        self.get_run = GetRun(runs)
        self.process_run = ProcessRun(runs, agent, SimulatedAppDriver)
        self.worker = Worker(queue, self.process_run)
        self.flows = FLOWS
