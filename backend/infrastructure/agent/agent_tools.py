"""Tool schema exposed to the model, and execution of a tool call against an AppDriver."""

from dataclasses import dataclass

from backend.domain.model.test_run import Outcome, Verdict
from backend.domain.ports.app_driver import AppDriver, Screen

TOOLS: list[dict] = [
    {
        "type": "function",
        "function": {
            "name": "tap",
            "description": "Tap an element on the current screen by its id.",
            "parameters": {
                "type": "object",
                "properties": {"element_id": {"type": "string"}},
                "required": ["element_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "type_text",
            "description": "Type text into an input element on the current screen.",
            "parameters": {
                "type": "object",
                "properties": {
                    "element_id": {"type": "string"},
                    "text": {"type": "string"},
                },
                "required": ["element_id", "text"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "go_back",
            "description": "Go back to the previous screen.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "finish",
            "description": (
                "Stop driving the app and give your final verdict on whether the "
                "instruction was satisfied by what you actually observed."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "outcome": {"type": "string", "enum": ["pass", "fail"]},
                    "reasoning": {"type": "string"},
                },
                "required": ["outcome", "reasoning"],
            },
        },
    },
]


@dataclass
class ToolResult:
    content: str  # fed back to the model as the tool message
    step: str  # human-readable log entry, goes on Verdict.steps
    verdict: Verdict | None = None  # set only when the model called `finish`


def describe_screen(screen: Screen) -> str:
    if not screen.elements:
        return f"screen {screen.name!r} has no elements"
    parts = ", ".join(
        f"{e.type}:{e.id}" + (f" ({e.label})" if e.label else "") for e in screen.elements
    )
    return f"screen {screen.name!r} -> {parts}"


def execute_tool_call(driver: AppDriver, name: str, arguments: dict) -> ToolResult:
    try:
        return _dispatch(driver, name, arguments)
    except (KeyError, ValueError) as exc:
        return ToolResult(content=f"error: {exc}", step=f"malformed call to {name!r}: {exc}")


def _dispatch(driver: AppDriver, name: str, arguments: dict) -> ToolResult:
    if name == "tap":
        return _tap(driver, arguments["element_id"])
    if name == "type_text":
        return _type_text(driver, arguments["element_id"], arguments["text"])
    if name == "go_back":
        return _go_back(driver)
    if name == "finish":
        return _finish(arguments["outcome"], arguments["reasoning"])
    return ToolResult(
        content=f"error: unknown tool {name!r}", step=f"model called unknown tool {name!r}"
    )


def _tap(driver: AppDriver, element_id: str) -> ToolResult:
    try:
        driver.tap(element_id)
    except ValueError as exc:
        return ToolResult(content=f"error: {exc}", step=f"tried to tap {element_id!r}: {exc}")
    return ToolResult(
        content=f"tapped {element_id!r}. now on {describe_screen(driver.observe())}",
        step=f"tapped {element_id!r}",
    )


def _type_text(driver: AppDriver, element_id: str, text: str) -> ToolResult:
    try:
        driver.type(element_id, text)
    except ValueError as exc:
        return ToolResult(content=f"error: {exc}", step=f"tried to type into {element_id!r}: {exc}")
    return ToolResult(
        content=f"typed {text!r} into {element_id!r}. still on {describe_screen(driver.observe())}",
        step=f"typed {text!r} into {element_id!r}",
    )


def _go_back(driver: AppDriver) -> ToolResult:
    driver.back()
    return ToolResult(
        content=f"went back. now on {describe_screen(driver.observe())}",
        step="went back",
    )


def _finish(outcome_raw: str, reasoning: str) -> ToolResult:
    outcome = Outcome(outcome_raw.strip().lower())
    return ToolResult(
        content="verdict recorded",
        step=f"concluded {outcome.value}: {reasoning}",
        verdict=Verdict(outcome=outcome, reasoning=reasoning),
    )
