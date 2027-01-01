# Copyright (c) 2026 Kayode Okosi. Licensed under the MIT License - see LICENSE.
import httpx
from prometheus_client import REGISTRY

from app import metrics
from app.llm import LLMClient


def value(name, **labels):
    return REGISTRY.get_sample_value(name, labels) or 0


def answer(monkeypatch, body, status=200):
    monkeypatch.setattr(httpx, "post", lambda url, **k: httpx.Response(status, json=body, request=httpx.Request("POST", url)))


def body(text, **usage):
    return {"choices": [{"message": {"content": text}}], "usage": usage}


def test_tokens_cost_and_sources_are_counted(monkeypatch):
    answer(monkeypatch, body("Yes [1]", prompt_tokens=100, completion_tokens=20, cost=0.002))
    assert LLMClient("http://x", "", "t1").chat("s", "u") == "Yes [1]"
    assert value("llm_tokens_total", model="t1", kind="input") == 100
    assert value("llm_tokens_total", model="t1", kind="output") == 20
    assert abs(value("llm_cost_usd_total", model="t1") - 0.002) < 1e-9
    assert value("llm_answers_total", model="t1", cited="yes") == 1
    assert value("llm_requests_total", model="t1", outcome="ok") == 1
    assert value("llm_request_seconds_count", model="t1") == 1


def test_cost_from_prices_when_the_service_sends_none(monkeypatch):
    monkeypatch.setenv("LLM_PRICE_IN", "1")
    monkeypatch.setenv("LLM_PRICE_OUT", "2")
    answer(monkeypatch, body("No source", prompt_tokens=1_000_000, completion_tokens=500_000))
    LLMClient("http://x", "", "t2").chat("s", "u")
    assert abs(value("llm_cost_usd_total", model="t2") - 2.0) < 1e-9
    assert value("llm_answers_total", model="t2", cited="no") == 1


def test_a_failed_call_is_counted_and_still_raised(monkeypatch):
    answer(monkeypatch, {}, 500)
    try:
        LLMClient("http://x", "", "t3").chat("s", "u")
        raise AssertionError("the error was hidden")
    except httpx.HTTPStatusError:
        pass
    assert value("llm_requests_total", model="t3", outcome="error") == 1


def test_ready_starts_lines_at_zero():
    metrics.ready("t4")
    assert REGISTRY.get_sample_value("llm_requests_total", {"model": "t4", "outcome": "error"}) == 0
