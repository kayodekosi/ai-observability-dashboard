# Copyright (c) 2026 Kayode Okosi. Licensed under the MIT License - see LICENSE.
import pytest
from fastapi.testclient import TestClient
from prometheus_client import REGISTRY

import app.main as main
from app.citations import check

SOURCES = ["Net sales were 3,673 million in the quarter.", "Operating income was 325 million, a margin of 8.8%."]


@pytest.mark.parametrize("answer", [
    "Net sales were 3,673 million [1].",
    "Net sales were 3673 million [1]. Operating income was 325 million [2].",
    "Sales were 3,673 million and operating income was 325 million [1, 2].",
    "1. Net sales were 3,673 million [1]\n2. The margin was 8.8% [2]",
    "Q1 was summarised by GPT-4 [1].",
])
def test_real_sources_pass(answer):
    r = check(answer, SOURCES)
    assert r.ok and r.cited, r.details


@pytest.mark.parametrize("answer,reason", [
    ("Revenue was 999 billion [42]", "bad_citation"),              # the case the old check counted as cited
    ("Net sales were 999 million [1].", "unsupported_figure"),     # a real source that does not say so
    ("Operating income was 325 million [1].", "unsupported_figure"),  # the right figure, the wrong source
    ("Net sales were 3,673 million.", "unsupported_figure"),       # a figure with no source at all
    ("Nothing to add [0].", "bad_citation"),
])
def test_wrong_sources_are_caught(answer, reason):
    r = check(answer, SOURCES)
    assert not r.ok and not r.cited and r.reason == reason


def test_words_without_a_source_are_counted_not_blocked():
    r = check("Sales fell a little.", SOURCES)
    assert r.ok and not r.cited


def ask(monkeypatch, reply, model):
    class Fake:
        def chat(self, system, user):
            return reply

    Fake.model = model
    main.store.rows.clear()
    main.store.add("a", SOURCES[0], "report.md")
    monkeypatch.setattr(main, "get_llm", lambda: Fake())
    return TestClient(main.app).post("/ask", json={"question": "What were net sales in the quarter?"}).json()


def counted(model, cited):
    return REGISTRY.get_sample_value("llm_answers_total", {"model": model, "cited": cited}) or 0


def test_an_invented_figure_is_blocked_and_counted(monkeypatch):
    body = ask(monkeypatch, "Revenue was 999 billion [42]", "c1")
    assert body["refused"] is True and body["reason"] == "bad_citation" and "999" not in body["answer"]
    assert counted("c1", "no") == 1 and counted("c1", "yes") == 0


def test_a_sourced_figure_is_shown_and_counted(monkeypatch):
    body = ask(monkeypatch, "Net sales were 3,673 million [1].", "c2")
    assert body["refused"] is False and "3,673" in body["answer"]
    assert counted("c2", "yes") == 1
