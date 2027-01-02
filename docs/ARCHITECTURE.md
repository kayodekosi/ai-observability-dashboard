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
```

- **app** (FastAPI): `/ask`, `/documents`, `/health`, `/metrics` and the web UI. Stateless, so Swarm can run several replicas.
- **Guardrails** (`app/guardrails.py`): input length and prompt-injection checks before the model; grounding and empty-answer checks after it. `app/citations.py` then checks citations and figures.
- **Retriever** (`app/retrieval.py`): stores passages with a 256-dimension embedding in PostgreSQL + pgvector (or in memory for tests). The built-in hashing embedder needs no external service; swap in a real embedding model for production quality.
- **LLM client** (`app/llm.py`): any OpenAI-compatible chat endpoint.
- **Monitoring**: Prometheus scrapes `/metrics`; Grafana ships with a dashboard for request rate, latency and refusals.
- **OpenTelemetry collector**: starts with the local stack, but the app does not send traces to it yet.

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
