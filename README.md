# AI Observability Dashboard

> A clear view of LLM performance and cost in real time

**Status: proposed project - starter code.** This repository is the foundation of a planned project. The service already runs end to end, but it is an early version: it is not a finished product and claims no users or results.

**Start here: [docs/GUIDE.md](docs/GUIDE.md)** - a step-by-step guide with pictures: run it on your PC, change it, put it online, open its links and monitoring.

## What it does

The dashboard collects data from LLM services and shows latency, cost and hallucination rates. It helps engineers and product teams spot problems quickly. The UI displays charts and alerts that anyone can read. The result is a safer, cheaper AI platform that runs smoothly.

**Problem.** LLM services are hard to monitor; latency spikes, high spend and hallucinations go unnoticed until they affect users.

**Solution.** Gather metrics automatically and present them in an easy‑to‑read dashboard with alerts for out‑of‑range values.

**Who it is for.** AI platform engineers, data scientists, product managers, and ops teams who run LLM workloads

## How a request flows

```mermaid
flowchart TD
  S0["1. User configures a model endpoint"]
  S0 --> S1
  S1["2. Agent sends a request"]
  S1 --> S2
  S2["3. Metrics collector intercepts call"]
  S2 --> S3
  S3["4. Data sent to storage"]
  S3 --> S4
  S4["5. Dashboard updates view"]
  S4 --> S5
  S5["6. User receives alert"]
```

1. **User configures a model endpoint** - The engineer adds the LLM URL and authentication to the dashboard settings.
2. **Agent sends a request** - An application calls the LLM endpoint as usual.
3. **Metrics collector intercepts call** - A sidecar or proxy records latency, token usage and response text.
4. **Data sent to storage** - Collected metrics are pushed to Prometheus and a Langfuse‑style store.
5. **Dashboard updates view** - Grafana panels refresh, showing the new data and any triggered alerts.
6. **User receives alert** - If latency or hallucination rate exceeds thresholds, an email or Slack message is sent.

## Architecture

```mermaid
flowchart LR
  U(["User / client"]) --> A["app: FastAPI API + web UI"]
  A --> G["Guardrails"]
  A --> DB[("PostgreSQL + pgvector")]
  A --> L["LLM endpoint (OpenAI-compatible)"]
  P["Prometheus"] -- scrapes /metrics --> A
  GR["Grafana"] --> P
  A -- traces --> O["OpenTelemetry collector"]
```

More detail, including the request sequence: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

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

## Build plan

- [ ] **1. Define metric schema** - Write a Prometheus exporter spec for latency, token cost and hallucination score; test with curl requests.
- [ ] **2. Add tracing middleware** - Implement a Python/TypeScript interceptor that logs request/response pairs to Langfuse; verify logs appear in the UI.
- [ ] **3. Set up Prometheus server** - Deploy Prometheus via Docker Compose; configure it to scrape the exporter endpoint and check the targets are healthy.
- [ ] **4. Create Grafana dashboards** - Import a JSON dashboard showing line charts for latency, cost and a bar chart for hallucination rate; validate data appears.
- [ ] **5. Configure alerts** - Add Prometheus alert rules for thresholds; connect Alertmanager to Slack; test by injecting high latency.
- [ ] **6. Integrate with Agents Hub** - Expose the dashboard URL as a panel in Agents Hub and add an ingest API endpoint for custom metrics; verify the panel loads inside the Hub UI.

## Planned tools

Python · TypeScript · Prometheus · Grafana · Langfuse · Docker Compose · Kubernetes

## Risks and checks

- Metrics may miss rare edge cases – add unit tests that simulate timeout and malformed responses.,- Dashboard overload can hide important signals – set sensible retention and use aggregation; monitor dashboard performance.,- Security of logged data – encrypt storage and restrict access; run a security scan after deployment.

## Success targets

- Latency variance stays within defined SLOs for 95% of calls.,- Cost per token is tracked and shows a downward trend after optimisations.,- Hallucination alerts drop by at least 30% after guard‑rail improvements.

## Try asking

- Explain AI Observability Dashboard in simple words,- How would AI Observability Dashboard work for the organisation, step by step?,- Which tools would you use to build AI Observability Dashboard, and why?,- How would you test that AI Observability Dashboard works well?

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
