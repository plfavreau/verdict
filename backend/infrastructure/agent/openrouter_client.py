"""Thin async wrapper around the OpenRouter (OpenAI-compatible) chat completions endpoint."""

import httpx

TIMEOUT_SECONDS = 60.0


class OpenRouterClient:
    def __init__(self, base_url: str, api_key: str, model: str) -> None:
        self._base_url = base_url
        self._api_key = api_key
        self._model = model

    async def chat(self, messages: list[dict], tools: list[dict]) -> dict:
        """Send one chat-completions request, tool use required. Returns the assistant message."""
        async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS) as client:
            response = await client.post(
                f"{self._base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self._api_key}"},
                json={
                    "model": self._model,
                    "messages": messages,
                    "tools": tools,
                    "tool_choice": "required",
                },
            )
        response.raise_for_status()
        body = response.json()
        return body["choices"][0]["message"]
