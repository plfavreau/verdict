from typing import Self

from pydantic import BaseModel

from backend.domain.model.test_run import TestRun


class SubmitRunRequest(BaseModel):
    instruction: str
    flow: str = "login"


class RunResponse(BaseModel):
    id: str
    instruction: str
    flow: str
    status: str
    outcome: str | None = None
    reasoning: str | None = None
    steps: list[str] = []
    error: str | None = None

    @classmethod
    def from_domain(cls, run: TestRun) -> Self:
        return cls(
            id=run.id,
            instruction=run.instruction,
            flow=run.flow,
            status=run.status.value,
            outcome=run.verdict.outcome.value if run.verdict else None,
            reasoning=run.verdict.reasoning if run.verdict else None,
            steps=run.verdict.steps if run.verdict else [],
            error=run.error,
        )
