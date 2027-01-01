# Architecture - AI Observability Dashboard

## Components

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

- **app** (FastAPI): `/ask`, `/documents`, `/health`, `/metrics` and the web UI. Stateless, so Swarm can run several replicas.
- **Guardrails** (`app/guardrails.py`): input length and prompt-injection checks before the model; grounding and empty-answer checks after it.
- **Retriever** (`app/retrieval.py`): stores passages with a 256-dimension embedding in PostgreSQL + pgvector (or in memory for tests). The built-in hashing embedder needs no external service; swap in a real embedding model for production quality.
- **LLM client** (`app/llm.py`): any OpenAI-compatible chat endpoint.
- **Monitoring**: Prometheus scrapes `/metrics`; Grafana ships with a dashboard for request rate, latency and refusals.
- **OpenTelemetry collector**: receives traces from the app.

## Request flow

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

## Request sequence

```mermaid
sequenceDiagram
  participant U as User
  participant A as API
  participant G as Guardrails
  participant R as Retriever (pgvector)
  participant L as LLM
  U->>A: POST /ask {question}
  A->>G: check_input()
  alt unsafe or out of scope
    G-->>A: refuse
    A-->>U: refusal (logged)
  else allowed
    A->>R: search(question, k)
    R-->>A: top-k passages
    A->>L: system prompt + passages + question
    L-->>A: draft answer
    A->>G: check_output()
    A-->>U: answer + sources
  end
```

## Kubernetes

The proposal mentions Kubernetes. The Swarm stack maps directly: each service becomes a Deployment (app with 2 replicas and a readiness probe on /health), the database a StatefulSet with a PersistentVolumeClaim, Swarm secrets become Kubernetes Secrets, and Prometheus scrapes the app Service. Start with Swarm, then convert with Helm when the cluster is ready.

---
Copyright (c) 2026 Kayode Okosi.
