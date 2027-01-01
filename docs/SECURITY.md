# Security - AI Observability Dashboard

- Secrets never live in the repository: `.env` is git-ignored locally and Swarm secrets are used in production.
- `POST /documents` is off unless `DOCS_TOKEN` is set, and then needs that token.
- Prompt-injection patterns and over-long inputs are refused before the model is called; refusals are counted and logged without the raw text.
- With `STRICT_GROUNDING=true` the assistant refuses when nothing relevant was retrieved, instead of guessing.
- The container runs as a non-root user; the database is reachable only on the internal overlay network.

## Risks named in the proposal

- Metrics may miss rare edge cases – add unit tests that simulate timeout and malformed responses.,- Dashboard overload can hide important signals – set sensible retention and use aggregation; monitor dashboard performance.,- Security of logged data – encrypt storage and restrict access; run a security scan after deployment.

---
Copyright (c) 2027 Kayode Okosi.
