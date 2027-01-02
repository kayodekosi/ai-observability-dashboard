# Copyright (c) 2026 Kayode Okosi. Licensed under the MIT License - see LICENSE.
"""Numbers about every AI call, read by Prometheus from /metrics/ and shown in Grafana (docs/MONITORING.md).

Cost: services such as OpenRouter return the real cost with each answer. For a service that does not, set
LLM_PRICE_IN and LLM_PRICE_OUT (US dollars per million tokens) in .env and the cost is worked out from the tokens."""
import time
from contextlib import contextmanager

from prometheus_client import Counter, Histogram

from .config import env

CALLS = Counter("llm_requests_total", "Calls to the AI model by result", ["model", "outcome"])
SECONDS = Histogram("llm_request_seconds", "Time the AI model takes to answer", ["model"], buckets=(0.25, 0.5, 1, 1.5, 2, 3, 4, 6, 8, 12, 20, 30, 60))
TOKENS = Counter("llm_tokens_total", "Tokens read (input) and written (output)", ["model", "kind"])
COST = Counter("llm_cost_usd_total", "Cost of the AI calls in US dollars", ["model"])
ANSWERS = Counter("llm_answers_total", "Answers by whether their sources passed the check in app/citations.py", ["model", "cited"])


def ready(model: str) -> None:
    """Starts every line at zero, so the first event is counted and the charts are never empty."""
    for o in ("ok", "error"):
        CALLS.labels(model, o)
    for k in ("input", "output"):
        TOKENS.labels(model, k)
    for c in ("yes", "no"):
        ANSWERS.labels(model, c)
    SECONDS.labels(model)
    COST.labels(model)


def price(name: str) -> float:
    try:
        return max(0.0, float(env(name, "0") or 0))
    except ValueError:
        return 0.0


def record(model: str, data: dict) -> str:
    """Counts the tokens and cost of one answer, and returns its text. Its sources are counted by checked()."""
    text = data["choices"][0]["message"]["content"]
    usage = data.get("usage") or {}
    tin, tout = usage.get("prompt_tokens") or 0, usage.get("completion_tokens") or 0
    TOKENS.labels(model, "input").inc(tin)
    TOKENS.labels(model, "output").inc(tout)
    cost = usage.get("cost")
    if not isinstance(cost, (int, float)):
        cost = (tin * price("LLM_PRICE_IN") + tout * price("LLM_PRICE_OUT")) / 1e6
    COST.labels(model).inc(max(0.0, cost))
    return text


def checked(model: str, cited: bool) -> None:
    """Counts one answer after app/citations.py has compared it with the passages the model was given."""
    ANSWERS.labels(model, "yes" if cited else "no").inc()


@contextmanager
def timed(model: str):
    start, outcome = time.perf_counter(), "error"
    try:
        yield
        outcome = "ok"
    finally:
        CALLS.labels(model, outcome).inc()
        SECONDS.labels(model).observe(time.perf_counter() - start)


if env("LLM_BASE_URL"):
    ready(env("LLM_MODEL", "gpt-4o-mini"))
