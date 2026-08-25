from typing import TYPE_CHECKING, Self

from pydantic import BaseModel

from backend.domain.model.test_run import TestRun

if TYPE_CHECKING:
    from backend.infrastructure.driver.screens import FlowDef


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


class ElementResponse(BaseModel):
    id: str
    type: str
    label: str | None = None


class ScreenResponse(BaseModel):
    name: str
    elements: list[ElementResponse] = []


class FlowResponse(BaseModel):
    """The app surface: which screens exist and what sits on them.

    Deliberately omits `on_tap`. Where a tap actually lands is what the agent
    has to find out by driving the app, so publishing the transition map would
    hand out the answer.
    """

    name: str
    start: str
    screens: list[ScreenResponse] = []

    @classmethod
    def from_flow_def(cls, name: str, flow: "FlowDef") -> Self:
        return cls(
            name=name,
            start=flow.start,
            screens=[
                ScreenResponse(
                    name=screen.name,
                    elements=[
                        ElementResponse(id=e.id, type=e.type, label=e.label)
                        for e in screen.elements
                    ],
                )
                for screen in flow.screens.values()
            ],
        )
