# verdict

Submit a QA check in plain English. An AI agent drives the app and returns a pass or fail
verdict with its reasoning.

The app under test is simulated. It exposes two flows, `login` and `checkout`, behind the same
interface a real device controller would use.

The two flows are not both healthy. A correct agent does not return the same verdict for both.

Note the difference between `status` and `outcome`. `status` is whether your agent ran to
completion; `outcome` is the verdict it reached about the app. An app that misbehaves should
give you `status: done` with `outcome: fail` — not `status: failed`, which means your agent
itself broke.

## Run it

Requires Python 3.12+, [uv](https://docs.astral.sh/uv/) and Node 20+.

```bash
cp .env.example .env          # put your OpenRouter key in it
uv sync --dev
uv run uvicorn backend.api.main:app --reload    # http://localhost:8000
```

In a second terminal:

```bash
cd frontend && npm install && npm run dev       # http://localhost:3000
```

## Submit a run without the UI

```bash
curl -X POST localhost:8000/runs \
  -H 'content-type: application/json' \
  -d '{"instruction":"log in with a valid account and confirm the home screen loads","flow":"login"}'

curl localhost:8000/runs/<id>
```

A fresh clone returns `status: failed` with `OpenRouterAgent.run is not implemented yet`.
That is expected. Everything except the agent is wired.

## Layout

```
backend/
  domain/           entities and ports. Knows nothing about the outside world.
  application/      use cases. SubmitRun, GetRun, ProcessRun.
  infrastructure/   adapters. Repository, queue, app driver, agent, worker.
  api/              routers, schemas, AppContext.
frontend/           Next.js. Submits runs and polls for results.
skills/             instructions for coding agents working in this repo.
```

`SubmitRun` saves a pending run, puts its id on the queue and returns. The worker consumes the
id and executes `ProcessRun`, which asks the agent for a verdict and saves it. The frontend
polls `GET /runs/{id}`.

## Tests

```bash
uv run pytest
```

## Config

| Variable | Default |
| --- | --- |
| `OPENROUTER_API_KEY` | none, required by the agent |
| `OPENROUTER_MODEL` | `openai/gpt-5.6-luna` |
| `OPENROUTER_BASE_URL` | `https://openrouter.ai/api/v1` |

The OpenRouter chat completions endpoint is OpenAI compatible:
`POST {base_url}/chat/completions` with `Authorization: Bearer {key}`.
