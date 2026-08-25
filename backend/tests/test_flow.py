import pytest

from backend.application.get_run import GetRun
from backend.application.submit_run import SubmitRun
from backend.domain.model.test_run import RunStatus
from backend.infrastructure.driver.simulated_app_driver import SimulatedAppDriver
from backend.infrastructure.persistence.in_memory_run_repository import (
    InMemoryRunRepository,
)
from backend.infrastructure.queue.in_memory_run_queue import InMemoryRunQueue


async def test_submit_stores_pending_run_and_queues_it():
    runs = InMemoryRunRepository()
    queue = InMemoryRunQueue()

    run = await SubmitRun(runs, queue).execute("log in", "login")

    assert run.status is RunStatus.PENDING
    assert await queue.consume() == run.id
    assert (await GetRun(runs).execute(run.id)) is run


def test_login_flow_reaches_home():
    driver = SimulatedAppDriver("login")

    assert driver.observe().name == "login"
    driver.type("email", "a@b.com")
    driver.tap("submit")

    assert driver.observe().name == "home"


def test_driver_rejects_element_not_on_screen():
    driver = SimulatedAppDriver("login")

    with pytest.raises(ValueError):
        driver.tap("greeting")
