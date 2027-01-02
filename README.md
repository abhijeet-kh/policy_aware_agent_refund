# Policy-aware refund agent

**What happens when an AI agent's refund call times out, but the money has already gone out?**

This is a small demo of an agent that handles refund requests, with safety limits in code and tests for failures. The shop, orders and policy are made up. No real payments happen. Built with AI help, as a learning project.

## How it works

```mermaid
flowchart LR
    A[Refund request] --> B[Fetch order]
    B --> C[Retrieve policy rules]
    C --> D[Model decides]
    D -->|refund| E[Refund API checks limits]
    D -->|reject / need photo / ask human| F[No money moves]
    E -->|allowed| G[(SQLite)]
    E -->|refused| F
```

Built with LangGraph, Chroma, FastAPI, SQLite and an NVIDIA-hosted Nemotron model.

## Safety behaviour

| Situation | Result |
|---|---|
| Reply lost after a refund is recorded | Retry with the same idempotency key, one refund |
| Two requests for the same order at once | One succeeds, the other gets 409 |
| Order lookup or model fails | Passed to a person |
| Over 100 EUR, over 30 days, or downloaded product | API refuses |
| Damage claim | Photo requested, then passed to a person |

## Run it

You need Docker and an NVIDIA API key.

```bash
export NVIDIA_API_KEY="your-key"
docker compose up --build
```

This starts the API and runs the evaluation. Press Ctrl+C to stop.

Lost-response test:

```bash
docker compose down
SIMULATE_LOST_RESPONSE=1 docker compose run --rm agent python test_lost_response.py
docker compose down
```

Expected:

```
attempt 1: no reply (ReadTimeout)
attempt 2: HTTP 200
outcome: refund | refunds for A1: 1
```

Other tests, each from a clean start:

```bash
docker compose run --rm agent python test_concurrent.py
docker compose down
docker compose run --rm agent python test_failures.py
docker compose down
```

## Results

11 cases, each run three times:

- Docker run: **33/33 correct outcomes, 32/33 correct rule citations, 0 wrong refunds.**
- The one miss: a correct rejection that cited the "used item" rule, although nothing said the item was used.
- Model answers can vary between runs.

## Known limits

- No authentication or customer ownership check. Anyone who can reach the API can request a refund.
- "Ask a human" is only a label. There is no approval queue yet.
- The 14-day rule and damage detection depend on the model. The API only blocks after 30 days.
- A "photo" is a true/false flag. No image is uploaded or checked.
- If both refund attempts get no reply, the money may already be paid. A person must check before paying again.
- The idempotency key assumes one full refund per order.
- In Docker, refund data is removed by `docker compose down`.
- 11 cases are a small sample. Retrieval is not really needed for 10 rules; it shows how a larger policy could work.
