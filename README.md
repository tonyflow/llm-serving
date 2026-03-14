# LLM Serving Lifecycle (Starter Scaffold)

This project is a minimal inference gateway for learning how an LLM request flows through a serving system.

It demonstrates:
- request validation with FastAPI + Pydantic
- request/response persistence with SQLAlchemy
- model routing logic based on prompt/use-case
- prompt assembly
- inference against local Ollama models
- post-processing and lifecycle metadata

## Lifecycle in this scaffold

1. `POST /v1/ask` receives a user prompt.
2. Input is validated and normalized.
3. A `llm_requests` record is created with `pending` status.
4. Router picks a model and records the decision.
5. Prompt messages are assembled (system + user).
6. Ollama `/api/chat` is called.
7. Output is post-processed.
8. A `llm_responses` record is saved.
9. Request status is marked `completed` (or `failed`).
10. API returns final response + routing metadata.

## Prerequisites

- Python 3.11+
- Ollama running locally
- At least one pulled model

Example:

```bash
ollama pull phi3:mini
ollama pull llama3.2:3b
ollama pull qwen2.5:7b
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Run

```bash
uvicorn app.main:app --reload
```

Server: `http://127.0.0.1:8000`
Docs: `http://127.0.0.1:8000/docs`

## API quick examples

Create a request:

```bash
curl -X POST http://127.0.0.1:8000/v1/ask \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Explain what an API gateway does in simple terms.",
    "use_case": "general",
    "temperature": 0.2,
    "max_tokens": 300,
    "stream": false
  }'
```

Inspect lifecycle details:

```bash
curl http://127.0.0.1:8000/v1/requests/1
```

Check health:

```bash
curl http://127.0.0.1:8000/v1/health
```

List local models via Ollama:

```bash
curl http://127.0.0.1:8000/v1/models
```

## Next steps

- add Alembic migrations
- add streaming responses (SSE)
- add retry/timeout policy per model
- add request tracing with correlation IDs
- add benchmark script for latency/quality comparison
