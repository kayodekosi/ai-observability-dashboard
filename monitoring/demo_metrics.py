# Copyright (c) 2026 Kayode Okosi. Licensed under the MIT License - see LICENSE.
"""Made-up numbers, so the dashboard can be seen working before the project has visitors. Never use them as results.
In Grafana choose Data = demo. The app's own real numbers stay separate under Data = app."""
import math
import random
import time

from prometheus_client import Counter, Histogram, start_http_server

from app import metrics

REQUESTS = Counter("app_requests_total", "Made-up requests", ["endpoint", "outcome"])
LATENCY = Histogram("app_request_seconds", "Made-up times", ["endpoint"])
REFUSALS = Counter("app_refusals_total", "Made-up refusals", ["reason"])
# made-up models: share of traffic, usual seconds, dollars per million tokens in and out, share of answers without a source
MODELS = {"sample-fast": (0.5, 1.1, 0.15, 0.6, 0.06), "sample-balanced": (0.35, 2.2, 0.8, 3.0, 0.03), "sample-large": (0.15, 3.9, 3.0, 12.0, 0.015)}


def one_request():
    if random.random() < 0.05:
        REQUESTS.labels("ask", "refused").inc()
        REFUSALS.labels(random.choices(["ungrounded", "injection", "too_short"], [75, 3, 22])[0]).inc()
        LATENCY.labels("ask").observe(random.uniform(0.01, 0.06))
        return
    name = random.choices(list(MODELS), [m[0] for m in MODELS.values()])[0]
    _, usual, pin, pout, unsourced = MODELS[name]
    seconds = random.lognormvariate(math.log(usual), 0.35)
    metrics.SECONDS.labels(name).observe(seconds)
    LATENCY.labels("ask").observe(seconds + 0.05)
    ok = random.random() > 0.008
    metrics.CALLS.labels(name, "ok" if ok else "error").inc()
    REQUESTS.labels("ask", "ok" if ok else "error").inc()
    if ok:
        tin, tout = random.randint(200, 500), random.randint(30, 120)
        metrics.record(name, {"choices": [{"message": {"content": "made-up answer"}}],
                              "usage": {"prompt_tokens": tin, "completion_tokens": tout, "cost": (tin * pin + tout * pout) / 1e6}})
        metrics.checked(name, random.random() >= unsourced)


if __name__ == "__main__":
    for m in MODELS:
        metrics.ready(m)
    for o in ("ok", "refused", "error"):
        REQUESTS.labels("ask", o)
    for r in ("ungrounded", "injection", "too_short"):
        REFUSALS.labels(r)
    start_http_server(8000)
    print("made-up numbers are ready: in Grafana choose Data = demo", flush=True)
    while True:
        busy = 0.45 + 0.2 * math.sin(time.time() / 240) + 0.08 * math.sin(time.time() / 47)
        for _ in range(int(busy) + (random.random() < busy % 1)):
            one_request()
        time.sleep(1)
