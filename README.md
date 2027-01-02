# AI Observability Dashboard

> See what an AI app costs, how fast it is, and whether its answers match their sources.

## The problem, and how this project solves it

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="web/story.png">
  <img src="web/story.gif" alt="Animation. The problem: an AI service can cost too much, be too slow or make things up without anyone seeing it. The solution: a dashboard that counts every call, checks each answer against its source and raises alerts." width="100%">
</picture>

<details>
<summary><b>Read it instead</b></summary>

- **The problem:** Many companies let AI answer questions, but it is hard to see how well it is doing. It can cost too much, be too slow, or make things up. People often find out late, from a big bill or an unhappy customer.
- **The idea:** This project works like a car's dashboard, but for AI. It counts every AI call and shows the cost, the speed, and the answers that have no proof.
- **The check:** Each answer is compared with the source the AI says it used. If the source does not exist, or does not contain the number, the answer is blocked.
- **The alert:** When something crosses a limit, such as the cost, an alert appears.
- **The result:** Problems show up on one screen, so the team can act sooner.

</details>

**Status: working prototype.** The metrics, dashboard and alerts work. It has no users yet, and the preview picture uses sample data.

**More help: [docs/GUIDE.md](docs/GUIDE.md)** - a step-by-step guide to run the project, put it online and open its monitoring.

## What it does

- **Counts every AI call**: tokens, cost, time and errors, by model (`app/metrics.py`).
- **Checks every source** (`app/citations.py`): a citation such as `[2]` must exist, and every figure must be in the passage cited next to it. An answer that fails is blocked and counted.
- **Shows it in Grafana**, with six alerts, including "High AI cost" and "Answers without a source".
- **Watches other apps** that publish the same numbers, such as the [Quarterly Earnings Summarizer](https://github.com/kayodekosi/quarterly-earnings-summarizer), a separate project.

**Why the check matters.** The first version looked only for a number in brackets, so "Revenue was 999 billion [42]" counted as an answer with a source, although source 42 did not exist. That answer is now blocked, and is a test in `tests/test_citations.py`.

```mermaid
flowchart LR
  Q["Question"] --> A["App: finds passages, asks the AI model"]
  A --> C{"Sources real, figures in them?"}
  C -- "yes" --> U["Answer shown"]
  C -- "no" --> X["Blocked"]
  A -- "tokens, cost, time" --> P["Prometheus"]
  C -- "result" --> P
  E["Other apps, e.g. Earnings Summarizer"] -- "/metrics/" --> P
  P --> G["Grafana: dashboard and alerts"]
```

## Limits and next steps

- The check covers citations and figures written in digits. It cannot tell whether the words around them are true.
- The alerts show in Grafana. Sending them by e-mail or Slack needs a contact point, which you add.
- Not built yet: tracing of single requests (for example with Langfuse or OpenTelemetry; the collector in `docker-compose.yml` receives nothing yet), and a test set that scores whether answers are right.

## Quick start (local, Docker Compose)

```bash
cp .env.example .env        # set LLM_BASE_URL, LLM_API_KEY and LLM_MODEL
make up                     # or: docker compose up -d --build
make seed                   # load the sample documents
curl -s localhost:8000/health
curl -s -X POST localhost:8000/ask -H 'content-type: application/json' -d '{"question": "Explain AI Observability Dashboard in simple words"}'
```

- Web UI: http://localhost:8000  ·  API docs: http://localhost:8000/docs
- Prometheus: http://localhost:9090  ·  Grafana: http://localhost:3000 (admin / the GRAFANA_PASSWORD in .env)

With no LLM configured the API still runs: `/ask` returns the retrieved passages and says the model is not set up.

## Production (Docker Swarm)

```bash
docker swarm init                       # once, on the manager node
export LLM_API_KEY=... POSTGRES_PASSWORD=... GRAFANA_PASSWORD=...
./scripts/deploy-swarm.sh              # creates the secrets and runs: docker stack deploy -c docker-stack.yml ai-observability-dashboard
```

The stack runs 2 API replicas with rolling, start-first updates, keeps passwords in Swarm secrets, and pins the database to a node labelled `db=true`. See [docs/OPERATIONS.md](docs/OPERATIONS.md).

## Free deployment (Docker Swarm + Cloudflare Tunnel)

Run the stack on a free server (Azure free services with Azure PostgreSQL, Oracle Cloud Always Free, or your own laptop) and publish it through a free Cloudflare Tunnel: create the Azure resources with `scripts/azure-create.sh` (or set up any Ubuntu server with `scripts/setup-free-vm.sh`), add the secrets, then run **Actions > deploy**. Step by step: [docs/DEPLOY_FREE.md](docs/DEPLOY_FREE.md).

## Repository layout

```
app/citations.py    checks that sources exist and contain the figures
app/                FastAPI service (API, guardrails, retrieval, search, events, LLM client, metrics)
worker/             event consumer (Valkey stream, consumer group)
app/prompt.txt      system prompt of the assistant
web/index.html      small chat UI served at /
db/init.sql         pgvector schema
ingest/             loads documents into the store
data/               sample documents
eval/               evaluation questions and runner
tests/              unit tests (pytest)
monitoring/         Prometheus config, Grafana datasource and dashboard
docker-compose.yml  local stack
docker-stack.yml    Docker Swarm stack
deploy/             Cloudflare Tunnel stack files (named or quick link)
scripts/            deploy-swarm.sh, azure-create.sh, setup-free-vm.sh, tunnel-url.sh, report-link.sh
.github/workflows/  ci (tests, image for Intel + ARM) and deploy (to your swarm over SSH)
docs/               architecture, build plan, operations, security, evaluation
```

## Configuration

| Variable | Purpose | Default |
|---|---|---|
| `LLM_BASE_URL` | OpenAI-compatible endpoint (vLLM, OpenRouter, OpenAI, Azure OpenAI...) | empty = no LLM |
| `LLM_MODEL` | model name | `gpt-4o-mini` |
| `LLM_API_KEY` | API key (in Swarm: the `llm_api_key` secret) | empty |
| `DATABASE_URL` | PostgreSQL with pgvector | in-memory store if empty |
| `STRICT_GROUNDING` | refuse when nothing relevant is retrieved | `true` |
| `DOCS_TOKEN` | token for `POST /documents` | empty = endpoint off |
| `SEARCH_URL` | OpenSearch / Elasticsearch URI (e.g. Aiven for OpenSearch) for `/search` | empty = vector store |
| `STREAM_URL` | Valkey / Redis URI (e.g. Aiven for Valkey) for events, read by `worker/` | empty = events off |

## Copyright

Copyright (c) 2026 Kayode Okosi. Released under the MIT License (see LICENSE).

## Monitoring

Prometheus and Grafana come ready to use: a dashboard for speed, cost, answer quality and health, and six alerts inside Grafana. See [docs/MONITORING.md](docs/MONITORING.md).

![The monitoring dashboard, drawn from sample data](docs/dashboard.png)

*Preview drawn from sample data, not real results.*

The animation (web/story.gif and web/story.png) is not covered by the MIT License: copyright (c) 2026 Kayode Okosi, all rights reserved.
