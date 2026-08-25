import json

from backend.domain.model.test_run import Outcome, Verdict
from backend.domain.ports.app_driver import AppDriver
from backend.infrastructure.agent.agent_tools import TOOLS, describe_screen, execute_tool_call
from backend.infrastructure.agent.openrouter_client import OpenRouterClient
from backend.infrastructure.settings import settings

MAX_TURNS = 10

SYSTEM_PROMPT = (
    "You are a QA agent driving a mobile app one screen at a time to check a plain-English "
    "instruction. You see one screen at a time: its name and the elements on it (input, "
    "button, or text). Use the tap, type_text and go_back tools to act on the CURRENT screen "
    "only; elements not on it are rejected, so read each screen before acting on it. Explore "
    "as needed, then call finish exactly once with outcome 'pass' or 'fail' and reasoning that "
    "cites what you actually observed. A button that does nothing, or that leaves you on the "
    "same screen instead of advancing, is a real app failure: never report pass just because "
    "you took the actions the instruction implied — the instruction must actually be satisfied "
    "by what happened on screen."
)


class OpenRouterAgent:
    """Drives the app via tool calls and returns the model's verdict.

    You get:
      - `instruction`: the check in plain English.
      - `driver`: the app under test. `observe()` returns the current screen,
        `tap(id)`, `type(id, text)` and `back()` act on it. It raises ValueError
        if you touch an element that is not on the current screen.
      - `settings.openrouter_*`: credentials and model for the OpenAI-compatible
        chat completions endpoint at `{base_url}/chat/completions`.
    """

    def __init__(self) -> None:
        self._client = OpenRouterClient(
            base_url=settings.openrouter_base_url,
            api_key=settings.openrouter_api_key,
            model=settings.openrouter_model,
        )

    async def run(self, instruction: str, driver: AppDriver) -> Verdict:
        screen = driver.observe()
        steps: list[str] = [f"started on {describe_screen(screen)}"]
        messages: list[dict] = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"Instruction: {instruction}\n\nInitial {describe_screen(screen)}",
            },
        ]

        for _ in range(MAX_TURNS):
            message = await self._client.chat(messages, TOOLS)
            tool_calls = message.get("tool_calls") or []

            assistant_msg: dict = {"role": "assistant", "content": message.get("content")}
            if tool_calls:
                assistant_msg["tool_calls"] = tool_calls
            messages.append(assistant_msg)

            if not tool_calls:
                messages.append(
                    {
                        "role": "user",
                        "content": "You must call one of the tools: tap, type_text, go_back, finish.",
                    }
                )
                continue

            for call in tool_calls:
                name = call["function"]["name"]
                try:
                    arguments = json.loads(call["function"]["arguments"] or "{}")
                except json.JSONDecodeError:
                    arguments = {}

                result = execute_tool_call(driver, name, arguments)
                steps.append(result.step)
                messages.append(
                    {"role": "tool", "tool_call_id": call["id"], "content": result.content}
                )

                if result.verdict is not None:
                    return Verdict(
                        outcome=result.verdict.outcome,
                        reasoning=result.verdict.reasoning,
                        steps=steps,
                    )

        steps.append("stopped: exceeded step budget without reaching a verdict")
        return Verdict(
            outcome=Outcome.FAIL,
            reasoning="agent did not reach a conclusion within its step budget",
            steps=steps,
        )
