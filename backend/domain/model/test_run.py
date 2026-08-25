from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4


class RunStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"


class Outcome(str, Enum):
    PASS = "pass"
    FAIL = "fail"


@dataclass(frozen=True)
class Verdict:
    """What the agent concluded about the app."""

    outcome: Outcome
    reasoning: str
    steps: list[str] = field(default_factory=list)


@dataclass
class TestRun:
    """One plain-English QA check submitted against one app flow."""

    instruction: str
    flow: str
    id: str = field(default_factory=lambda: uuid4().hex[:12])
    status: RunStatus = RunStatus.PENDING
    verdict: Verdict | None = None
    error: str | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def mark_running(self) -> None:
        self.status = RunStatus.RUNNING

    def complete(self, verdict: Verdict) -> None:
        self.status = RunStatus.DONE
        self.verdict = verdict

    def fail(self, error: str) -> None:
        self.status = RunStatus.FAILED
        self.error = error
