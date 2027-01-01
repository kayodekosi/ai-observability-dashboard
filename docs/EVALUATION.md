# Evaluation - AI Observability Dashboard

`eval/questions.jsonl` holds questions with the expected behaviour (`answer` or `refuse`). `make eval` runs them against the API and reports the pass rate and latency.

## Success targets from the proposal

- [ ] Latency variance stays within defined SLOs for 95% of calls.,- [ ] Cost per token is tracked and shows a downward trend after optimisations.,- [ ] Hallucination alerts drop by at least 30% after guard‑rail improvements.

## Adding cases

Add one JSON object per line: `{"question": "...", "expect": "answer"}` or `{"question": "...", "expect": "refuse"}`. Keep at least 20 cases, including ones the assistant must refuse.

---
Copyright (c) 2026 Kayode Okosi.
