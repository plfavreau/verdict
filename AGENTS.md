# Working in this repo

Read `README.md` first for how to boot the stack.

## Architecture

Four layers, dependencies point inward.

- `domain` holds entities and ports (Protocols). It imports nothing from the other layers.
  **`domain` never imports `infrastructure`.**
- `application` holds use cases. It depends on `domain` ports only, never on a concrete adapter.
- `infrastructure` holds adapters that satisfy the ports: repository, queue, app driver, agent,
  worker.
- `api` holds routers, schemas and `AppContext`.

`backend/api/context.py` is the composition root. It is the only place an adapter is chosen and
wired. Do not instantiate adapters anywhere else.

To swap an implementation, write a new adapter and change one line in `AppContext`. Nothing in
`application` or `domain` should need to change.

## Conventions

- Python 3.12+, `uv` only. `uv run <cmd>`, `uv add <pkg>`. Never bare `pip` or `pytest`.
- Absolute imports (`from backend.domain...`). No relative imports.
- Type everything. No `# type: ignore`.
- Small files. If one passes about 150 lines, split it.
- Tests live in `backend/tests` and exercise real behaviour, not mocks of our own code.
- Frontend: Next.js App Router, TypeScript, Tailwind. Components stay in `frontend/app`.

## Commands

```bash
uv run pytest                                   # tests
uv run ruff check . && uv run ruff format .     # lint and format
uv run uvicorn backend.api.main:app --reload    # backend
cd frontend && npm run dev                      # frontend
```

## Skills

`skills/` holds task-specific instructions. Read the relevant `SKILL.md` before doing that task.

- `skills/add-screen` add a screen or a flow to the simulated app.
