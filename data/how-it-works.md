# How it works

Step 1: User configures a model endpoint. The engineer adds the LLM URL and authentication to the dashboard settings.
Step 2: Agent sends a request. An application calls the LLM endpoint as usual.
Step 3: Metrics collector intercepts call. A sidecar or proxy records latency, token usage and response text.
Step 4: Data sent to storage. Collected metrics are pushed to Prometheus and a Langfuse‑style store.
Step 5: Dashboard updates view. Grafana panels refresh, showing the new data and any triggered alerts.
Step 6: User receives alert. If latency or hallucination rate exceeds thresholds, an email or Slack message is sent.

Tools: Python, TypeScript, Prometheus, Grafana, Langfuse, Docker Compose, Kubernetes.
